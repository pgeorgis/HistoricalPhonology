import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
import editdistance
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.constants import ALT_FORM_SEP_CH, TRANSCRIPTION_SEP_CH
from histphon.utils import strip_ch
from phonUtils.ipaTools import normalize_ipa_ch
from phonUtils.segment import _is_vowel, segment_ipa

IRREGULAR_CH = "**"
LOANWORD_CH = "*>"

def length_norm_LD(s1, s2):
    return editdistance.eval(s1, s2) / max([len(s1), len(s2)])

class ReconstructionFile:
    def __init__(self, infile, ancestor, sep='\t', exclude_irregular=True):
        self.file = os.path.realpath(os.path.abspath(infile))
        self.ancestor = ancestor
        self.exclude_irregular = exclude_irregular
        self.content = self.load(self.file, self.ancestor, sep=sep)

    def load(self, input_file, ancestor, sep='\t'):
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
        try:
            ancestor_i = columns.index(ancestor)
        except ValueError:
            raise ValueError(f'Error: ancestor "{ancestor}" not found in {input_file}')

        doculects = [header.split(sep)[i] for i in range(len(header.split(sep))) if i not in [ancestor_i, concept_i, pos_i]]
        test_data = defaultdict(lambda:defaultdict(lambda:[]))
        for line in contents[1:]:  # from 1 onwards = starting from line after header
            line = line.split(sep)
            concept = line[concept_i]
            if pos:
                pos_tag = line[pos_i].strip()
            else:
                pos_tag = ''
            reflexes = [line[i].strip() for i in range(len(line)) if i not in [ancestor_i, concept_i, pos_i]]
            etymonForm = line[ancestor_i].strip()
            transcription_split_regex = re.compile(rf'\s+{re.escape(TRANSCRIPTION_SEP_CH)}\s+')
            if transcription_split_regex.search(etymonForm):
                etymonOrth, etymonPhon = re.split(transcription_split_regex, etymonForm)
            else:
                etymonOrth, etymonPhon = None, etymonForm
            if etymonPhon != '':
                for lang, reflex in zip(doculects, reflexes):
                    if reflex != '':
                        if not self.exclude_irregular and not reflex.startswith(IRREGULAR_CH) and not reflex.startswith(LOANWORD_CH):
                            phonForms = re.split(re.escape(ALT_FORM_SEP_CH), re.split(transcription_split_regex, reflex)[-1])
                            phonForms = map(normalize_ipa_ch, phonForms)
                            orthForms = re.split(re.escape(ALT_FORM_SEP_CH), re.split(transcription_split_regex, reflex)[0])
                            test_data[(concept, etymonOrth, etymonPhon, pos_tag)][lang].extend(zip(orthForms, phonForms))
        return test_data
    
    def test(self, langs, lang_functions, **kwargs):
        for lang in langs:
            try:
                func = lang_functions[lang].reflex
                if isinstance(func, tuple):
                    func, kwargs = func
                else:
                    kwargs = {}
                lang_name = re.sub(' ', '', lang)
                test_forms([lang], func, test_data=self.content, log=f'test/{lang_name}.txt', **kwargs)
            except KeyError:
                raise KeyError(f'Variety "{lang}" not found in {self.file}')


def test_forms(langs, 
               func, 
               test_data, 
               trace_incorrect=True, 
               trace_correct=True, 
               warn_unused=False, 
               log=None, 
               verbose=False, 
               dist_func=length_norm_LD,
               **kwargs):
    ref_langs = set(l for entry in test_data for l in test_data[entry])
    for lang in langs:
        if lang not in ref_langs:
            print(f'No references found for {lang}! Skipping.')
            continue
        correct = []
        incorrect = []
        changes = []
        sims = []
        all_reflexes = []
        consonants = set()
        vowels = set()
        for entry in test_data:
            concept, etymonOrth, etymonPhon, pos_tag = entry
            if lang in test_data[entry]:         
                if pos_tag != '':
                    reflex = func(etymonPhon, pos=pos_tag, **kwargs)
                else:
                    reflex = func(etymonPhon, **kwargs)
                hyp = reflex.form
                refs = test_data[entry][lang]
                phonRefs = [pair[-1] for pair in refs]
                phones = set(phone for ref in phonRefs for phone in segment_ipa(ref))
                for phone in phones:
                    if _is_vowel(phone):
                        vowels.add(phone)
                    else:
                        consonants.add(phone)
                if hyp in phonRefs:
                    correct.append((concept, etymonOrth, etymonPhon, reflex, refs))
                    changes.append(reflex.getNchanges())
                else:
                    dist = min([dist_func(hyp, ref) for ref in phonRefs])
                    incorrect.append((concept, etymonOrth, etymonPhon, reflex, refs, dist))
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
        summary = f'{lang}: {round(accuracy, 1)}% [{n_correct}/{total}]'
        print(f'{summary} | {avg_sim_percent}%')
        avg_changes = f'Average {round(avg_changes, 1)} innovations'
        avg_sim = f'Average similarity of predicted forms to etyma: {avg_sim_percent}%'
        s = '\n'.join([summary, avg_changes, avg_sim])
        s += f'\n\n{lang} phones: {len(consonants)} consonants, {len(vowels)} vowels'
        s += f'\nConsonants: {", ".join(sorted(list(consonants)))}'
        s += f'\nVowels: {", ".join(sorted(list(vowels)))}'
        if trace_incorrect:
            for concept, etymonOrth, etymonPhon, reflex, refs, dist in incorrect:
                hyp = reflex.form
                orthRefs = [pair[0] for pair in refs]
                phonRefs = [pair[-1] for pair in refs]
                l1 = f'"{concept}": /{etymonPhon}/ <{etymonOrth}>' 
                l2 = f'\t>{lang}: */{hyp}/ - /{"~".join(phonRefs)}/ <{"~".join(orthRefs)}> [-{round(dist, 2)}]'
                if verbose:
                    print(l1)
                    print(l2)
                changes = reflex.trace_changes()
                if verbose:
                    print(f'{changes}\n')
                s += '\n\n' + l1 + '\n' + l2 + '\n' + changes

        if trace_correct:
            for concept, etymonOrth, etymonPhon, reflex, refs in correct:
                hyp = reflex.form
                orthRefs = [pair[0] for pair in refs]
                phonRefs = [pair[-1] for pair in refs]
                ref_i = phonRefs.index(hyp)
                orthRef = orthRefs[ref_i]
                l1 = f'"{concept}": /{etymonPhon}/ <{etymonOrth}>'
                l2 = f'\t>{lang}: /{hyp}/ <{orthRef}> ({reflex.n_changes} changes)'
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

def parse_args(default_file, default_ancestor):
    parser = argparse.ArgumentParser()
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default=default_file, help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default=default_ancestor, help='Ancestral variety')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--exclude_irregular', action='store_true', dest='warn_unused', help='Exclude irregular forms from tests')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False, exclude_irregular=False)
    args = parser.parse_args()
    return args

def get_langs(args, lang_functions):
    if args.langs is None:
        return list(lang_functions.keys())
    else:
        return args.langs

def derive_forms(args, lang_functions):
    langs = get_langs(args, lang_functions)
    for word in args.words:
        for lang in langs:
            s = ''
            func = lang_functions[lang].reflex
            if type(func) == tuple:
                func, kwargs = func
            else:
                kwargs = {}
            reflex = func(word, **kwargs)
            l1 = f'{args.ancestor} /{word}/' 
            l2 = f'\t>{lang}: /{reflex.form}/ ({reflex.n_changes} changes)'
            s += '\n\n' + l1 + '\n' + l2
            changes = reflex.trace_changes()
            s += '\n' + changes
            print(s)
        print('\n')
    exit()

def run_test(args, lang_functions):
    if args.words is not None:
        derive_forms(args, lang_functions)

    if 'test' in args.do:
        langs = get_langs(args, lang_functions)
        reconstruction_file = ReconstructionFile(
            args.file,
            args.ancestor,
            sep=args.sep,
            exclude_irregular=args.exclude_irregular
        )
        reconstruction_file.test(langs, 
                                 lang_functions, 
                                 trace_incorrect=True, 
                                 trace_correct=True, 
                                 warn_unused=args.warn_unused,
                                 )
    
    else:
        raise NotImplementedError

def test_reconstruction(default_file, default_ancestor, lang_functions):
    args = parse_args(default_file, default_ancestor)
    run_test(args, lang_functions)