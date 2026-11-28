import argparse
import dataclasses
import logging
import os
import re
import sys
from collections import defaultdict
from enum import Enum
from typing import Iterable

import editdistance

from histphon.constants import (ALT_FORM_SEP_CH, CONCEPT_LABEL, IRREGULAR_CH,
                                LOANWORD_CH, MORPH_LABEL, PART_OF_SPEECH_LABEL,
                                TRANSCRIPTION_SEP_CH)
from histphon.reconstruction import Lect, Reflex
from histphon.utils import match_dicts_from_list, strip_ch
from phonUtils.phonUtils.ipaTools import normalize_ipa_ch
from phonUtils.phonUtils.segment import segment_ipa, segment_is_vowel

sys.stdout.reconfigure(encoding='utf-8')
logger = logging.getLogger(__name__)


def levenshtein_distance(s1, s2):
    return editdistance.eval(s1, s2)


def split_variants(string):
    return re.split(re.escape(ALT_FORM_SEP_CH), string)


def preprocess_reflex(reflex):
    # Default preprocessing: remove "-" for morphological segmentation
    reflex = re.sub(r'\-', '', reflex)
    return reflex


def preprocess_orthography(orthographic_form):
    # Remove irregular and loanword markers
    orthographic_form = re.sub(re.escape(LOANWORD_CH), "", orthographic_form)
    orthographic_form = re.sub(re.escape(IRREGULAR_CH), "", orthographic_form)
    return orthographic_form


class ReconstructionFile:
    def __init__(self,
                 infile,
                 ancestors,
                 sep='\t',
                 exclude_irregular=False,
                 exclude_loanwords=False,
                 properties: Iterable = None,
                 concepts: Iterable[str] | None = None,
                 ):
        self.file = os.path.realpath(os.path.abspath(infile))
        self.ancestors = ancestors
        self.exclude_irregular = exclude_irregular
        self.exclude_loanwords = exclude_loanwords
        # Only test entries of these concepts (case-insensitive); all concepts if None
        self.concepts = {concept.casefold() for concept in concepts} if concepts is not None else None
        self.properties = self.compile_properties(properties)
        self.content = self.load(self.file, self.ancestors, sep=sep)

    @staticmethod
    def compile_properties(properties: Iterable = None) -> set:
        """
        Compile column labels indicating properties of reflexes and/or etyma.
        Concept, part of speech, and morphology are always included, together with any additionally specified columns.
        """
        default_properties = {CONCEPT_LABEL, PART_OF_SPEECH_LABEL, MORPH_LABEL}
        if properties is None:
            return default_properties
        properties = set(properties).union(default_properties)
        return properties

    def index_property_columns(self, columns: list, required_properties = [CONCEPT_LABEL]) -> dict:
        """Return a dictionary of property columns with their column indices."""
        property_column_indices = {}
        for property  in self.properties:
            if property in columns:
                index = columns.index(property)
                property_column_indices[property] = index
            elif property in required_properties:
                raise ValueError(f'Error: <{property}> column not found in {self.file}')
        return property_column_indices

    def load(self, input_file, ancestors, sep='\t'):
        # Load into list of lines
        contents = []
        with open(input_file, 'r', encoding='utf-8') as f:
            contents.extend([strip_ch(l.strip(), ['\ufeff']) for l in f.readlines()])

        # Designate header and identify indices of concept, part of speech, morphology, and ancestral variety columns
        # together with any other designated columns set as inherent properties of reflexes and/or etyma
        header = contents[0]
        columns = header.split(sep)
        property_columns = self.index_property_columns(columns)
        property_column_indices = list(property_columns.values())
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
            if i not in property_column_indices
        }
        test_data = defaultdict(lambda:defaultdict(lambda:[]))
        for line in contents[1:]:  # from 1 onwards = starting from line after header
            line = line.split(sep)
            if self.concepts is not None and line[property_columns[CONCEPT_LABEL]].casefold() not in self.concepts:
                continue
            property_tags = tuple([(property, line[property_idx]) for property, property_idx in property_columns.items()])
            etyma = {}
            for ancestor, ancestor_idx in zip(ancestors, ancestor_i):
                if ancestor_idx is None:
                    continue
                etymonForm = line[ancestor_idx].strip()
                reflexes = {
                    doculects[i]: line[i].strip()
                    for i in range(len(line))
                    if i not in [ancestor_idx] + property_column_indices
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
                        etymonPhon = preprocess_reflex(etymonPhon)
                        etyma[ancestor] = etymonPhon
                        oldestAncestor = max(etyma, key=lambda x: len(ancestors[x]))
                        oldestEtymon = etyma[oldestAncestor]
                        for lang, reflex in reflexes.items():
                            if reflex != '':
                                if self.exclude_irregular and reflex.startswith(IRREGULAR_CH):
                                    continue
                                if self.exclude_loanwords and reflex.startswith(LOANWORD_CH):
                                    continue
                                phonForms = split_variants(re.split(transcription_split_regex, reflex)[-1])
                                phonForms = map(preprocess_reflex, phonForms)
                                phonForms = map(normalize_ipa_ch, phonForms)
                                orthForms = split_variants(re.split(transcription_split_regex, reflex)[0])
                                key = (ancestor, etymonOrth, etymonPhon, oldestEtymon, property_tags)
                                test_data[key][lang].extend(zip(orthForms, phonForms))
        return test_data

    def test(self, tips, log_outdir=None, **kwargs):
        if log_outdir is None:
            log_outdir = os.path.join(os.path.dirname(self.file), 'test')
        results = {}
        for lect_name, lect in tips.items():
            lect_results = test_forms(
                lect_name,
                lect,
                test_data=self.content,
                ancestors=self.ancestors,
                log_outdir=log_outdir,
                **kwargs
            )
            results[lect_name] = lect_results
        return results


def test_forms(lect_name,
               lect,
               test_data,
               ancestors,
               log_outdir,
               trace_correct_from_oldest_only=False,
               trace_only_simplest_alternative=False,
               warn_unused=False,
               list_incorrect=True,
               dist_func=levenshtein_distance,
               log_to_file=True,
               ):
    lect_label = re.sub(' ', '', lect_name)
    if log_to_file:
        lect_log_outdir = os.path.join(log_outdir, lect_label)
        os.makedirs(lect_log_outdir, exist_ok=True)
    n_ancestors = len(ancestors)               
    ref_langs = set(l for entry in test_data for l in test_data[entry])
    if lect_name not in ref_langs:
        logger.warning(f'No references found for {lect_name}! Skipping.')
        return {}

    incorrect_list = []
    test_results = {}
    for ancestor in ancestors:
        correct = []
        correct_from_ancestor = defaultdict(lambda: defaultdict(lambda: []))
        incorrect = []
        changes = []
        sims = []
        all_reflexes = []
        consonants = set()
        vowels = set()
        ancestor_data = {
            (ancestor_i, etymonOrth, etymonPhon, oldestEtymon, properties): value for
            (ancestor_i, etymonOrth, etymonPhon, oldestEtymon, properties), value in test_data.items() if ancestor_i == ancestor
        }
        for key, data in ancestor_data.items():
            _, etymonOrth, etymonPhon, oldestEtymon, properties = key
            properties = {label: value for label, value in properties}
            concept = properties.get(CONCEPT_LABEL, "")
            if lect_name in data:
                reflex = lect.reflex(
                    etymonPhon,
                    etymon=oldestEtymon,
                    start_from=ancestor,
                    pos=properties.get(PART_OF_SPEECH_LABEL, ""),
                    morph=properties.get(MORPH_LABEL, ""),
                    concept=concept,
                    properties=properties,
                )
                hyp = reflex.form
                refs = data[lect_name]
                orthRefs, phonRefs = zip(*refs)
                phones = set(phone for ref in phonRefs for phone in segment_ipa(ref))
                for phone in phones:
                    if segment_is_vowel(phone):
                        vowels.add(phone)
                    else:
                        consonants.add(phone)
                if hyp in phonRefs:
                    orthRef = orthRefs[phonRefs.index(hyp)]
                    nChanges = reflex.n_changes
                    correct_entry = {
                        "concept": concept,
                        "morphology": properties.get(MORPH_LABEL, ""),
                        "ancestor": ancestor,
                        "etymonOrth": etymonOrth,
                        "etymonPhon": etymonPhon,
                        "oldestEtymon": oldestEtymon,
                        "reflex": reflex,
                        "refs": refs,
                        "nChanges": nChanges,
                        "loanword": orthRef.startswith(LOANWORD_CH),
                    }
                    correct.append(correct_entry)
                    correct_from_ancestor[ancestor][reflex.form].append((correct_entry, len(correct)-1))
                    changes.append(nChanges)
                else:
                    dist = min([dist_func(hyp, ref) for ref in phonRefs])
                    incorrect.append(
                        {
                            "concept": concept,
                            "morphology": properties.get(MORPH_LABEL, ""),
                            "ancestor": ancestor,
                            "etymonOrth": etymonOrth,
                            "etymonPhon": etymonPhon,
                            "oldestEtymon": oldestEtymon,
                            "reflex": reflex,
                            "refs": refs,
                            "dist": dist,
                            "loanword": any(ref.startswith(LOANWORD_CH) for ref in orthRefs),
                        }
                    )
                    sims.append(1-dist)
                all_reflexes.append(reflex)

        # Loop back through correct entries and check if the same form 
        # can be correctly derived from >1 ancestral alternate form (e.g. two alternates from the same ancestor)
        # Take the alternate etymon which requires fewer changes to derive
        if trace_only_simplest_alternative:
            correct_entries_to_prune = []
            for ancestor in correct_from_ancestor:
                for reflex_form, correct_entries in correct_from_ancestor[ancestor].items():
                    if len(correct_entries) < 2:
                        continue
                    entries_per_concept = defaultdict(lambda: [])
                    for entry, idx in correct_entries:
                        entries_per_concept[entry["concept"]].append((entry, idx))
                    n_concepts = len(entries_per_concept)
                    if n_concepts == len(correct_entries):
                        continue
                    for concept, entries in entries_per_concept.items():
                        entry_with_fewest_changes = min(entries, key=lambda x: x[0]["nChanges"])[0]
                        correct_entries_to_prune.extend(
                            [idx for entry, idx in entries if entry != entry_with_fewest_changes]
                        )
            correct_entries_to_prune.sort(reverse=True)
            for idx_to_delete in correct_entries_to_prune:
                correct.pop(idx_to_delete)
    
        n_correct = len(correct)
        total = n_correct + len(incorrect)
        if total == 0:
            continue
        accuracy = (n_correct / total)*100 if total > 0 else 0
        #avg_sim = (n_correct + sum(sims)) / (n_correct + len(sims)) if (n_correct + len(sims)) > 0 else 0
        #avg_sim_percent = round(100 * avg_sim, 2)
        try:
            avg_changes = sum(changes) / len(changes)
        except  ZeroDivisionError:
            avg_changes = 0
        test_results[ancestor] = {
            'summary': {
                'accuracy': accuracy,
                'n_correct': n_correct,
                'total': total,
                'avg_changes': avg_changes,
            },
            'incorrect': [],
            'correct': [],
        }
        summary = f'{ancestor} > {lect_name}: {round(accuracy, 1)}% [{n_correct}/{total}]'
        logger.info(summary)
        avg_changes = f'Average {round(avg_changes, 1)} innovations'
        #avg_sim = f'Average similarity of predicted forms to etyma: {avg_sim_percent}%'
        #header = '\n'.join([summary, avg_changes, avg_sim])
        header = '\n'.join([summary, avg_changes])
        header += f'\n\n{lect_name} phones: {len(consonants)} consonants, {len(vowels)} vowels'
        header += f'\nConsonants: {", ".join(sorted(list(consonants)))}'
        header += f'\nVowels: {", ".join(sorted(list(vowels)))}'

        # Assemble traces
        traces = defaultdict(lambda: {})
        for entry in incorrect:
            concept = entry["concept"]
            ancestor = entry["ancestor"]
            etymonOrth = preprocess_orthography(entry["etymonOrth"])
            etymonPhon = entry["etymonPhon"]
            reflex = entry["reflex"]
            refs = entry["refs"]
            dist = entry["dist"]
            hyp = reflex.form
            orthRefs, phonRefs = zip(*refs)
            orthRefs = list(map(preprocess_orthography, orthRefs))
            line1 = f'<{ancestor} "{concept}": /{etymonPhon}/ <{etymonOrth}>'
            loanword_annotation = " [LOANWORD] " if entry.get("loanword") else " "
            line2 = f'\t>{lect_name}: */{hyp}/ - /{ALT_FORM_SEP_CH.join(phonRefs)}/ <{ALT_FORM_SEP_CH.join(orthRefs)}>{loanword_annotation}[-{dist}]'
            trace, changes_by_stage = reflex.trace_changes()
            test_results[ancestor]['incorrect'].append({
                'concept': concept,
                'morphology': entry["morphology"],
                'etymonPhon': etymonPhon,
                'etymonOrth': etymonOrth,
                'oldestEtymon': entry["oldestEtymon"],
                'hyp': hyp,
                'phonRefs': list(phonRefs),
                'orthRefs': orthRefs,
                'distance': dist,
                'loanword': entry.get("loanword", False),
                'stages': changes_by_stage,
                'changes': reflex.n_changes,
            })
            trace_str = line1 + '\n' + line2 + '\n' + trace
            traces[ancestor][(etymonPhon, concept.lower(), hyp)] = trace_str
            list_form = "\t".join([
                concept,
                ancestor,
                etymonOrth,
                etymonPhon,
                ALT_FORM_SEP_CH.join(orthRefs),
                ALT_FORM_SEP_CH.join(phonRefs),
                hyp,
                str(dist),
            ])
            incorrect_list.append(list_form.strip())

        for entry in correct:
            concept = entry["concept"]
            ancestor = entry["ancestor"]
            etymonOrth = preprocess_orthography(entry["etymonOrth"])
            etymonPhon = entry["etymonPhon"]
            reflex = entry["reflex"]
            refs = entry["refs"]
            
            # If a form can be correctly derived from multiple ancestral starting points,
            # skip from later starting points and include only the earliest starting point
            if n_ancestors > 1 and trace_correct_from_oldest_only:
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
            orthRefs, phonRefs = zip(*refs)
            orthRefs = list(map(preprocess_orthography, orthRefs))
            ref_i = phonRefs.index(hyp)
            orthRef = orthRefs[ref_i]
            line1 = f'<{ancestor} "{concept}": /{etymonPhon}/ <{etymonOrth}>'
            loanword_annotation = " [LOANWORD] " if entry.get("loanword") else " "
            line2 = f'\t>{lect_name}: /{hyp}/ <{orthRef}>{loanword_annotation}({reflex.n_changes} changes)'
            trace, changes_by_stage = reflex.trace_changes()
            test_results[ancestor]['correct'].append({
                'concept': concept,
                'morphology': entry["morphology"],
                'etymonPhon': etymonPhon,
                'etymonOrth': etymonOrth,
                'oldestEtymon': entry["oldestEtymon"],
                'hyp': hyp,
                'orthRefs': [orthRef],
                'phonRefs': list(phonRefs),
                'stages': changes_by_stage,
                'changes': reflex.n_changes,
                'loanword': entry.get("loanword", False),
            })
            trace_str = line1 + '\n' + line2 + '\n' + trace
            traces[ancestor][(etymonPhon, concept.lower(), hyp)] = trace_str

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
                    logger.warning(f'Transform "{rule}" is not used by any word form.')

        # Write traces to log files
        if not log_to_file:
            continue
        for ancestor in traces:
            if len(traces[ancestor]) == 0:
                continue
            ancestor_label = re.sub(' ', '', ancestor)
            traces_from_ancestor = traces[ancestor]
            sorted_trace_keys = sorted(list(traces_from_ancestor.keys()))
            trace_str = "\n\n".join([traces_from_ancestor[key] for key in sorted_trace_keys])
            log_content = "\n\n".join([header, trace_str])
            log_file = os.path.join(lect_log_outdir, f'{lect_label}_from_{ancestor_label}.log')
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(log_content)

    if not log_to_file:
        return test_results
    if list_incorrect:
        # Assemble a file containing a list of incorrectly derived forms
        incorrect_list_file = os.path.join(lect_log_outdir, "incorrect_forms.tsv")
        incorrect_list_content = "\n".join(incorrect_list)
        with open(incorrect_list_file, "w", encoding='utf-8') as f:
            f.write("\t".join([
                "concept",
                "ancestor",
                "etymonOrth",
                "etymonPhon",
                "expectedOrth",
                "expectedPhon",
                "actualPhon",
                "distance",
            ]))
            f.write(f"\n{incorrect_list_content}")
    return test_results


class Do(Enum):
    TEST = 'test'
    GENERATE = 'generate'


@dataclasses.dataclass
class Args:
    langs: list[str] | None = None
    group: str | None = None
    file: str = ''
    ancestor: str | None = None
    words: list[str] | None = None
    concepts: list[str] | None = None
    do: Do = 'test'
    exclude_irregular: bool = False
    exclude_loanwords: bool = False
    warn_unused: bool = False
    sep: str = ','
    log_to_file: bool = True


def parse_args(default_file) -> Args:
    parser = argparse.ArgumentParser()
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-g','--group', default=None, nargs='+', help='Subgroup of daughter languages to reconstruct')
    parser.add_argument('-f','--file', default=default_file, help='Reconstruction input file')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-c','--concepts', default=None, nargs='+', help='Concepts to test (case-insensitive); all if not specified')
    parser.add_argument('-a', '--ancestor', default=None, help='Ancestral variety to use as starting point of derivation')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--exclude_irregular', action='store_true', dest='exclude_irregular', help='Exclude irregular forms from tests')
    parser.add_argument('--exclude_loanwords', action='store_true', dest='exclude_loanwords', help='Exclude known loanwords from tests')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.add_argument('--log_to_file', default=True, action='store_true', dest='log_to_file', help='Log to file')
    parser.set_defaults(warn_unused=False, exclude_irregular=False, exclude_loanwords=False)
    args = parser.parse_args()
    return args

def get_lects(args: Args, ancestral_tree):
    ancestors, tips, groups = parse_ancestral_tree(ancestral_tree)
    if args.group is not None:
        filtered_groups = {
            group: groups[group]
            for group in args.group
        }
        filtered_tips = {}
        for group in filtered_groups:
            filtered_tips.update(filtered_groups[group])
        filtered_ancestors = {
            ancestor: descendants
            for ancestor, descendants in ancestors.items()
            if any(tip in ancestors[ancestor] for tip in filtered_tips)
        }
        return filtered_ancestors, filtered_tips
    elif args.langs is not None:
        filtered_tips = {label:lect for label, lect in tips.items() if label in args.langs}
        filtered_ancestors = {
            ancestor: descendants
            for ancestor, descendants in ancestors.items()
            if any(tip in ancestors[ancestor] for tip in filtered_tips)
        }
        return filtered_ancestors, filtered_tips
    return ancestors, tips


def parse_ancestral_tree(data):
    """
    Recursively iterate through an ancestral tree dictionary and collect string keys
    whose values are Lect objects.

    :param data: The dictionary to search.
    :return: A list of string keys where the values are functions.
    """
    tips = {}
    ancestor_keys = defaultdict(lambda: set())
    groups = defaultdict(lambda: [])

    def recurse(d, groups):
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
                    _, dtips, lower_groups = parse_ancestral_tree(d["descendants"])
                    groups.update(lower_groups)
                    ancestor_keys[value].update(dtips.keys())
                elif isinstance(key, str) and isinstance(value, Lect):
                    if key != "lect":
                        tips[key] = value
                elif isinstance(key, str) and isinstance(value, dict) and key != "descendants":
                    groups[key] = value
                    recurse(value, groups)
                elif isinstance(value, dict):
                    recurse(value, groups)
                elif isinstance(value, list):
                    for item in value:
                        recurse(item, groups)
    
    def parse_groups(groups):
        parsed_groups = {}
        for group in groups:
            _, dtips, _ = parse_ancestral_tree(groups[group])
            parsed_groups[group] = dtips
        return parsed_groups

    recurse(data, groups)
    groups = parse_groups(groups)
    return ancestor_keys, tips, groups


def derive_forms(args, ancestral_tree):
    ancestors, tips = get_lects(args, ancestral_tree)
    for word in args.words:
        for lect_label, lect in tips.items():
            s = ''
            reflex: Reflex = lect.reflex(word, start_from=args.ancestor)
            if args.ancestor is None:
                ancestor_label = list(ancestors.keys())[0]
            else:
                ancestor_label = args.ancestor
            l1 = f'{ancestor_label} /{word}/'
            l2 = f'\t>{lect_label}: /{reflex.form}/ ({reflex.n_changes} changes)'
            s += '\n\n' + l1 + '\n' + l2
            changes, _ = reflex.trace_changes()
            s += '\n' + changes
            print(s)
        print('\n')
    exit()

def run_test(args: Args, ancestral_tree, outdir="", properties: Iterable = None):
    if args.words is not None:
        derive_forms(args, ancestral_tree)

    if 'test' in args.do:
        ancestors, tips = get_lects(args, ancestral_tree)
        reconstruction_file = ReconstructionFile(
            infile=args.file,
            ancestors=ancestors,
            sep=args.sep,
            exclude_irregular=args.exclude_irregular,
            exclude_loanwords=args.exclude_loanwords,
            properties=properties,
            concepts=args.concepts,
        )
        return reconstruction_file.test(
            tips,
            warn_unused=args.warn_unused,
            log_outdir=outdir,
            log_to_file=args.log_to_file,
        )

    else:
        raise NotImplementedError


def test_reconstruction(data_file, ancestral_tree, outdir="", properties: Iterable = None):
    args = parse_args(data_file)
    run_test(
        args=args,
        ancestral_tree=ancestral_tree,
        outdir=outdir,
        properties=properties
    )
