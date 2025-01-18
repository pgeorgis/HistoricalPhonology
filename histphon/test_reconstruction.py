import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
import editdistance
import logging
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.constants import ALT_FORM_SEP_CH, IRREGULAR_CH, LOANWORD_CH, TRANSCRIPTION_SEP_CH
from histphon.reconstruction import Lect
from histphon.utils import match_dicts_from_list, strip_ch
from phonUtils.ipaTools import normalize_ipa_ch
from phonUtils.segment import _is_vowel, segment_ipa

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def length_norm_LD(s1, s2):
    return editdistance.eval(s1, s2) / max([len(s1), len(s2)])

def split_variants(string):
    return re.split(re.escape(ALT_FORM_SEP_CH), string)

class ReconstructionFile:
    def __init__(self, infile, ancestors, sep='\t', exclude_irregular=True):
        self.file = os.path.realpath(os.path.abspath(infile))
        self.ancestors = ancestors
        self.exclude_irregular = exclude_irregular
        self.content = self.load(self.file, self.ancestors, sep=sep)

    def load(self, input_file, ancestors, sep='\t'):
        # Load into list of lines
        contents = []
        with open(input_file, 'r') as f:
            contents.extend([strip_ch(l.strip(), ['\ufeff']) for l in f.readlines()])

        # Designate header and identify indices of concept, part of speech, and ancestral variety columns
        header = contents[0]
        try:
            concept_i = header.index('CONCEPT')
        except ValueError:
            raise ValueError(f'Error: <CONCEPT> column not found in {input_file}')
        columns = header.split(sep)
        pos_regex = re.compile(r'^\s*P(art)? *Of? *S(peech)?\s*$', re.IGNORECASE)
        pos = any(pos_regex.match(c.strip()) for c in columns)
        if pos:
            pos_i = 0
            for c in columns:
                if pos_regex.match(c):
                    pos_i += columns.index(c)
                    break
        else:
            pos_i = None
        ancestor_i = []
        for ancestor in ancestors:
            if ancestor in columns:
                ancestor_i.append(columns.index(ancestor))
            else:
                ancestor_i.append(None)
        if not any(ancestor_i):
            raise ValueError(f'No ancestral forms (ancestors = {", ".join(ancestors)}) found in {input_file}')

        doculects = {
            i: header.split(sep)[i]
            for i in range(len(header.split(sep)))
            if i not in [concept_i, pos_i]
        }
        test_data = defaultdict(lambda:defaultdict(lambda:[]))
        for line in contents[1:]:  # from 1 onwards = starting from line after header
            line = line.split(sep)
            concept = line[concept_i]
            if pos:
                pos_tag = line[pos_i].strip()
            else:
                pos_tag = ''
            for ancestor, ancestor_idx in zip(ancestors, ancestor_i):
                if ancestor_idx is None:
                    continue
                etymonForm = line[ancestor_idx].strip()
                reflexes = {
                    doculects[i]: line[i].strip()
                    for i in range(len(line))
                    if i not in [ancestor_idx, concept_i, pos_i]
                    if doculects[i] in ancestors[ancestor]
                }
                transcription_split_regex = re.compile(rf'\s+{re.escape(TRANSCRIPTION_SEP_CH)}\s+')
                if transcription_split_regex.search(etymonForm):
                    etymonOrth, etymonPhon = re.split(transcription_split_regex, etymonForm)
                else:
                    etymonOrth, etymonPhon = None, etymonForm
                
                if etymonPhon != '':
                    etymonOrthForms = split_variants(etymonOrth)
                    etymonPhonForms = split_variants(etymonPhon)
                    for etymonOrth, etymonPhon in zip(etymonOrthForms, etymonPhonForms):
                        for lang, reflex in reflexes.items():
                            if reflex != '':
                                if not self.exclude_irregular and not reflex.startswith(IRREGULAR_CH) and not reflex.startswith(LOANWORD_CH):
                                    phonForms = split_variants(re.split(transcription_split_regex, reflex)[-1])
                                    phonForms = map(normalize_ipa_ch, phonForms)
                                    orthForms = split_variants(re.split(transcription_split_regex, reflex)[0])
                                    test_data[(concept, ancestor, etymonOrth, etymonPhon, pos_tag)][lang].extend(zip(orthForms, phonForms))
        return test_data

    def test(self, tips, log_outdir=None, **kwargs):
        if log_outdir is None:
            log_outdir = os.path.join(os.path.dirname(self.file), 'test')
        for lect_name, lect in tips.items():
            lect_label = re.sub(' ', '', lect_name)
            test_forms(
                lect_name,
                lect,
                test_data=self.content,
                ancestors=self.ancestors,
                log=os.path.join(log_outdir, f'{lect_label}.txt'),
                **kwargs
            )


def test_forms(lect_name,
               lect,
               test_data,
               ancestors,
               trace_incorrect=True,
               trace_correct=True,
               warn_unused=False,
               log=None,
               verbose=False,
               dist_func=length_norm_LD,
               **kwargs):
    n_ancestors = len(ancestors)               
    ref_langs = set(l for entry in test_data for l in test_data[entry])
    if lect_name not in ref_langs:
        logger.warning(f'No references found for {lect_name}! Skipping.')
        return
    correct = []
    incorrect = []
    changes = []
    sims = []
    all_reflexes = []
    consonants = set()
    vowels = set()
    for entry in test_data:
        concept, ancestor, etymonOrth, etymonPhon, pos_tag = entry
        if lect_name in test_data[entry]:
            reflex = lect.reflex(etymonPhon, start_from=ancestor, pos=pos_tag, **kwargs)
            hyp = reflex.form
            refs = test_data[entry][lect_name]
            phonRefs = [pair[-1] for pair in refs]
            phones = set(phone for ref in phonRefs for phone in segment_ipa(ref))
            for phone in phones:
                if _is_vowel(phone):
                    vowels.add(phone)
                else:
                    consonants.add(phone)
            if hyp in phonRefs:
                correct.append(
                    {
                        "concept": concept,
                        "ancestor": ancestor,
                        "etymonOrth": etymonOrth,
                        "etymonPhon": etymonPhon,
                        "reflex": reflex,
                        "refs": refs,
                    }
                )
                changes.append(reflex.getNchanges())
            else:
                dist = min([dist_func(hyp, ref) for ref in phonRefs])
                incorrect.append(
                    {
                        "concept": concept,
                        "ancestor": ancestor,
                        "etymonOrth": etymonOrth,
                        "etymonPhon": etymonPhon,
                        "reflex": reflex,
                        "refs": refs,
                        "dist": dist,
                    }
                )
                sims.append(1-dist)
            all_reflexes.append(reflex)
    n_correct = len(correct)
    total = n_correct + len(incorrect)
    accuracy = (n_correct / total)*100
    avg_sim = (n_correct + sum(sims)) / (n_correct + len(sims))
    avg_sim_percent = round(100 * avg_sim, 2)
    try:
        avg_changes = sum(changes) / len(changes)
    except  ZeroDivisionError:
        avg_changes = 0
    summary = f'{lect_name}: {round(accuracy, 1)}% [{n_correct}/{total}]'
    print(f'{summary} | {avg_sim_percent}%')
    avg_changes = f'Average {round(avg_changes, 1)} innovations'
    avg_sim = f'Average similarity of predicted forms to etyma: {avg_sim_percent}%'
    s = '\n'.join([summary, avg_changes, avg_sim])
    s += f'\n\n{lect_name} phones: {len(consonants)} consonants, {len(vowels)} vowels'
    s += f'\nConsonants: {", ".join(sorted(list(consonants)))}'
    s += f'\nVowels: {", ".join(sorted(list(vowels)))}'
    if trace_incorrect:
        for entry in incorrect:
            concept = entry["concept"]
            ancestor = entry["ancestor"]
            etymonOrth = entry["etymonOrth"]
            etymonPhon = entry["etymonPhon"]
            reflex = entry["reflex"]
            refs = entry["refs"]
            dist = entry["dist"]
            hyp = reflex.form
            orthRefs = [pair[0] for pair in refs]
            phonRefs = [pair[-1] for pair in refs]
            l1 = f'<{ancestor} "{concept}": /{etymonPhon}/ <{etymonOrth}>'
            l2 = f'\t>{lect_name}: */{hyp}/ - /{ALT_FORM_SEP_CH.join(phonRefs)}/ <{ALT_FORM_SEP_CH.join(orthRefs)}> [-{round(dist, 2)}]'
            if verbose:
                print(l1)
                print(l2)
            changes = reflex.trace_changes()
            if verbose:
                print(f'{changes}\n')
            s += '\n\n' + l1 + '\n' + l2 + '\n' + changes

    if trace_correct:
        for entry in correct:
            concept = entry["concept"]
            ancestor = entry["ancestor"]
            etymonOrth = entry["etymonOrth"]
            etymonPhon = entry["etymonPhon"]
            reflex = entry["reflex"]
            refs = entry["refs"]
            
            # If a form can be correctly derived from multiple ancestral starting points,
            # skip from later starting points and include only the earliest starting point
            if n_ancestors > 1:
                skip_outer = False
                for ancestor_x in ancestors:
                    if ancestor in ancestors[ancestor_x]:
                        duplicate_from_ancestor = match_dicts_from_list(
                            correct,
                            filter_dict = {
                                "concept": concept,
                                "ancestor": ancestor_x,
                                "refs": refs,
                            }
                        )
                        if len(duplicate_from_ancestor) > 0:
                            skip_outer = True
                            break
                if skip_outer:
                    continue

            hyp = reflex.form
            orthRefs = [pair[0] for pair in refs]
            phonRefs = [pair[-1] for pair in refs]
            ref_i = phonRefs.index(hyp)
            orthRef = orthRefs[ref_i]
            l1 = f'<{ancestor} "{concept}": /{etymonPhon}/ <{etymonOrth}>'
            l2 = f'\t>{lect_name}: /{hyp}/ <{orthRef}> ({reflex.n_changes} changes)'
            if verbose:
                print(l1)
                print(l2)
            s += '\n\n' + l1 + '\n' + l2
            if trace_correct:
                changes = reflex.trace_changes()
                s += '\n' + changes
            if verbose:
                print('\n')

    #Print warning about rules/transformations that are unused and do not affect the development of any reflex
    if warn_unused:
        used_count = defaultdict(lambda:0)
        for reflex in all_reflexes:
            used_i = reflex.used_transforms()
            for rule in used_i:
                used_count[rule] += 1
        for i in reflex.transforms:
            rule = reflex.transforms[i][0]
            if used_count[rule] == 0:
                print(f'Warning: transform "{rule}" is not used by any word form.')


    if log != None:
        if not os.path.exists(os.path.dirname(log)):
            os.makedirs(os.path.dirname(log))
        with open(log, 'w') as f:
            f.write(s)


def parse_args(default_file):
    parser = argparse.ArgumentParser()
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default=default_file, help='Reconstruction input file')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-a', '--ancestor', default=None, help='Ancestral variety to use as starting point of derivation')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--exclude_irregular', action='store_true', dest='warn_unused', help='Exclude irregular forms from tests')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False, exclude_irregular=False)
    args = parser.parse_args()
    return args

def get_lects(args, ancestral_tree):
    if args.langs is None:
        return parse_ancestral_tree(ancestral_tree)
    else:
        ancestors, tips = parse_ancestral_tree(ancestral_tree)
        filtered_tips = {label:lect for label, lect in tips.items() if label in args.langs}
        filtered_ancestors = {
            ancestor: descendants
            for ancestor, descendants in ancestors.items()
            if any(tip in ancestors[ancestor] for tip in filtered_tips)
        }
        return filtered_ancestors, filtered_tips


def parse_ancestral_tree(data):
    """
    Recursively iterate through an ancestral tree dictionary and collect string keys
    whose values are Lect objects.

    :param data: The dictionary to search.
    :return: A list of string keys where the values are functions.
    """
    tips = {}
    ancestor_keys = defaultdict(lambda: set())

    def recurse(d):
        if isinstance(d, dict):
            for key, value in d.items():
                if key == "name":
                    if "lect" in d and isinstance(d["lect"], Lect):
                        tips[value] = d["lect"]
                    if isinstance(d["descendants"], dict):
                        ancestor_keys[value] = set(d["descendants"].keys())
                    elif isinstance(d["descendants"], list):
                        for subtree in d["descendants"]:
                            ancestor_keys[value].update(subtree["descendants"].keys())
                            if "lect" in subtree:
                                ancestor_keys[value].add(subtree["name"])
                    _, dtips = parse_ancestral_tree(d["descendants"])
                    ancestor_keys[value].update(dtips.keys())
                elif isinstance(key, str) and isinstance(value, Lect):
                    if key != "lect":
                        tips[key] = value
                elif isinstance(value, dict):
                    recurse(value)
                elif isinstance(value, list):
                    for item in value:
                        recurse(item)

    recurse(data)
    return ancestor_keys, tips


def derive_forms(args, ancestral_tree):
    ancestors, tips = get_lects(args, ancestral_tree)
    for word in args.words:
        for lect_label, lect in tips.items():
            s = ''
            reflex = lect.reflex(word, start_from=args.ancestor)
            if args.ancestor is None:
                ancestor_label = list(ancestors.keys())[0]
            else:
                ancestor_label = args.ancestor
            l1 = f'{ancestor_label} /{word}/'
            l2 = f'\t>{lect_label}: /{reflex.form}/ ({reflex.n_changes} changes)'
            s += '\n\n' + l1 + '\n' + l2
            changes = reflex.trace_changes()
            s += '\n' + changes
            print(s)
        print('\n')
    exit()

def run_test(args, ancestral_tree, outdir=""):
    if args.words is not None:
        derive_forms(args, ancestral_tree)

    if 'test' in args.do:
        ancestors, tips = get_lects(args, ancestral_tree)
        reconstruction_file = ReconstructionFile(
            infile=args.file,
            ancestors=ancestors,
            sep=args.sep,
            exclude_irregular=args.exclude_irregular
        )
        reconstruction_file.test(tips,
                                 trace_incorrect=True,
                                 trace_correct=True,
                                 warn_unused=args.warn_unused,
                                 log_outdir=outdir,
                                 )

    else:
        raise NotImplementedError

def test_reconstruction(data_file, ancestral_tree, outdir=""):
    args = parse_args(data_file)
    run_test(args, ancestral_tree, outdir)