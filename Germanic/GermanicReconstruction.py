import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.absolute().as_posix())
from histphon.test_reconstruction import ReconstructionFile, test_forms, parse_args, get_langs, derive_forms
from transforms.NorthGermanic import OldWestNorse, Icelandic, Faroese, Nynorsk, Bokmal, Danish, Swedish
from transforms.NorthSeaGermanic import OldEnglish, BritishEnglish, AmericanEnglish, Scots, WestFrisian, LowSaxon 
from transforms.LowFranconian import Dutch, Afrikaans, WestFlemish, Limburgish 
from transforms.HighGerman import StandardGerman, Yiddish, Bavarian, SwissGerman, Luxembourgish, Ripuarian 

if __name__ == "__main__":
    args = parse_args(default_file='data/GermanicReconstruction.csv', default_ancestor='Proto-Germanic')
    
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

    if args.words is not None:
        derive_forms(args, lang_functions)

    if 'test' in args.do:
        langs = get_langs(args, lang_functions)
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