import argparse
import re
from collections import defaultdict

from histphon.utils import strip_ch

from histphon.constants import (ALT_FORM_SEP_CH, CONCEPT_LABEL, IRREGULAR_CH,
                                LOANWORD_CH, MORPH_LABEL, PART_OF_SPEECH_LABEL,
                                TRANSCRIPTION_SEP_CH)
from phonUtils.phonUtils.ipaTools import normalize_ipa_ch
from phonUtils.phonUtils.segment import segment_ipa


def clean(string, normalize_ipa=True):
    if normalize_ipa:
        return strip_ch(normalize_ipa_ch(string), [r'\*', r'\ufeff'])
    else:
        return strip_ch(string, [r'\*', r'\ufeff'])


def write_data(data_dict, output_file, features=None, sep='\t'):
    if features is None:
        features = set(feature for i in data_dict for feature in data_dict[i])
    with open(output_file, 'w') as f:
        header = sep.join(features)
        f.write(f'{header}\n')
        for i in data_dict:
            values = sep.join([str(data_dict[i][feature]) for feature in features])
            f.write(f'{values}\n')


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-f','--file', required=True, help='Reconstruction input file')
    parser.add_argument('-o','--outfile', required=True, help='Output CLDF file to write')
    parser.add_argument('-s','--sep', default=',', help='Deliminator character for parsing input file')
    parser.add_argument('-i','--ignore', nargs='+', default=[], help='Columns to ignore')
    parser.add_argument('--combine_diphthongs', dest='combine_diphthongs', action='store_true', default=False, help='Combine diphthongs into single segments')
    args = parser.parse_args()

    # Read input reconstruction file to dictionary compatible with CLDF format
    cldf_dict = {}
    with open(args.file, 'r') as f:
        lines = [line.strip() for line in f.readlines()]
        header = [clean(s, normalize_ipa=False) for s in lines[0].split(args.sep)]
        concept_i = header.index(CONCEPT_LABEL)
        pos_i = header.index(PART_OF_SPEECH_LABEL) if PART_OF_SPEECH_LABEL in header else None
        morph_i = header.index(MORPH_LABEL) if MORPH_LABEL in header else None
        ignore_i = [concept_i, pos_i, morph_i]
        for col in args.ignore:
            if col in header:
                ignore_i.append(header.index(col))
        doculects = [header[j] for j in range(len(header)) if j not in ignore_i]
        entries = lines[1:]
        n = 0
        concept_counts = defaultdict(lambda:0)
        for entry in entries:
            entry = entry.split(args.sep)
            concept = entry[concept_i]
            pos = entry[pos_i] if pos_i else ''
            morph = entry[morph_i] if morph_i else ''
            concept_counts['_'.join([concept, pos, morph])] += 1
            forms = [entry[j] for j in range(len(header)) if j not in ignore_i]
            for lect, form in zip(doculects, forms):
                if form.strip() != '':
                    try:
                        orth, form = form.split(TRANSCRIPTION_SEP_CH)
                        orth = orth.strip()
                        form = form.strip()
                    except ValueError:
                        #raise ValueError(f"Error: Couldn't parse reconstruction entry <{form}>")
                        orth, form = '', form.strip()
                else:
                    orth, form = '', ''
                    continue
                form_vars = form.split(ALT_FORM_SEP_CH)
                orth_vars = orth.split(ALT_FORM_SEP_CH)
                for form, orth in zip(form_vars, orth_vars):
                    if orth.startswith(IRREGULAR_CH):
                        irregular = True
                        orth = orth.replace(IRREGULAR_CH, "")
                    else:
                        irregular = False
                    if orth.startswith(LOANWORD_CH):
                        orth = orth.replace(LOANWORD_CH, "")
                        loan = True
                    else:
                        loan = False
                    cldf_entry = defaultdict(lambda:'')
                    cldf_entry['ID'] = lect
                    cldf_entry['Language_ID'] = lect
                    cldf_entry['Parameter_ID'] = '_'.join([x for x in (concept, pos, morph) if x])
                    cldf_entry['Value'] = clean(orth, normalize_ipa=False)
                    cldf_entry['Form'] = clean(form, normalize_ipa=True)
                    cldf_entry['Segments'] = ' '.join(segment_ipa(cldf_entry['Form'], combine_diphthongs=args.combine_diphthongs))
                    cldf_entry['Cognate_ID'] = '_'.join([concept, pos, morph, str(concept_counts['_'.join([concept, pos, morph])])])
                    cldf_entry['Cognate_ID'] = re.sub(r'__+', '_', cldf_entry['Cognate_ID'])
                    if loan:
                        cldf_entry['Loan'] = 'TRUE'
                    if irregular:
                        cldf_entry['Comment'] = 'IRREGULAR'
                    cldf_dict[n] = cldf_entry
                    n += 1

    # Write the output CLDF file
    write_data(
        cldf_dict,
        args.outfile,
        features=[
            'ID',
            'Language_ID',
            'Glottocode',
            'ISO 639-3',
            'Parameter_ID',
            'Value',
            'Form',
            'Segments',
            'Source_Form',
            'Cognate_ID',
            'Loan',
            'Comment',
            'Source',
        ],
    )