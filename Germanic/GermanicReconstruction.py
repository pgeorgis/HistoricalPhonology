import argparse
import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from HistoricalPhonology.test_reconstruction import ReconstructionFile, test_forms
from transforms.NorthGermanic import OldWestNorse, Icelandic, Faroese, Nynorsk, Bokmal, Danish, Swedish
from transforms.NorthSeaGermanic import OldEnglish, BritishEnglish, AmericanEnglish, Scots, WestFrisian, LowSaxon 
from transforms.LowFranconian import Dutch, Afrikaans, WestFlemish, Limburgish 
from transforms.HighGerman import StandardGerman, Yiddish, Bavarian, SwissGerman, Luxembourgish, Ripuarian 

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='data/GermanicReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='Proto-Germanic', help='Ancestral variety')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False)
    args = parser.parse_args()

    lang_functions = {
        'Old Norse':OldWestNorse,
        'Icelandic':Icelandic,
        'Faroese':Faroese,
        'Nynorsk Norwegian':Nynorsk,
        'Bokmål Norwegian':Bokmal,
        'Danish':Danish,
        'Swedish':Swedish,
        'Old English':OldEnglish,
        'English':BritishEnglish,
        'American English':AmericanEnglish,
        'Scots':Scots,
        'West Frisian':WestFrisian,
        'Low Saxon':LowSaxon,
        'Dutch':Dutch,
        'Afrikaans':Afrikaans,
        'West Flemish':WestFlemish,
        'Limburgish':Limburgish,
        'Ripuarian':Ripuarian,
        'Luxembourgish':Luxembourgish,
        'German':StandardGerman,
        'Yiddish':Yiddish,
        'Bavarian':Bavarian,
        'Swiss German':SwissGerman,
    }

    # Reconstruct all available languages by default
    if args.langs is None:
        langs = list(lang_functions.keys())
    else:
        langs = args.langs

    if args.words is not None:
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


    if 'test' in args.do:
        reconstruction_file = ReconstructionFile(args.file, args.ancestor, sep=args.sep)
        test_data = reconstruction_file.content

        for lang in langs:
            try:
                func = lang_functions[lang].reflex
                if isinstance(func, tuple):
                    func, kwargs = func
                else:
                    kwargs = {}
                if re.search('Norwegian', lang):
                    lang_name = re.sub(r'(\S+) ?Norwegian', r'Norwegian\1', lang)
                else:
                    lang_name = re.sub(' ', '', lang)
                test_forms([lang], func, test_data, trace_incorrect=True, trace_correct=True, warn_unused=args.warn_unused, log=f'test/{lang_name}Evolution.txt', **kwargs)
            except KeyError:
                raise KeyError(f'Variety "{lang}" not found in {args.file}')