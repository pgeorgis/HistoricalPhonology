from collections import defaultdict
import argparse, os, re
from reconstruction import Word, load_reconstruction_file, test_forms
from phonTransforms import finalDevoicing, degeminate

#%%

def MiddleChinese(word):
    word = Word(word)
    word.set_stage('Middle Chinese')

    #Stops devoice
    word.multisub(
        patterns=['b', 'd', 'ɡ'],
        repls=['p', 't', 'k'],
        description='Stops devoice: /b, d, ɡ/ -> /p, t, k/'
    )

    #Syllable-final stops are unreleased
    word.sub_syl(r'([ptk])$', r'\1̚', syl_type='CLOSED', description='Syllable-final stops are unreleased')

    word.sub('ɯː', 'ə')

    return word

def Mandarin(word):
    word.set_stage('Mandarin')

    return word

def Cantonese(word):
    word.set_stage('Cantonese')

    return word

def Wu(word):
    word.set_stage('Wu')

    return word

def Shanghainese(word):
    word.set_stage('Wu')

    return word

def Min(word):
    word = Word(word)
    word.set_stage('Min')

    return word

def Korean(word):
    word.set_stage('Korean')

    return word

def Japanese(word):
    word.set_stage('Japanese')

    return word

def Vietnamese(word):
    word.set_stage('Vietnamese')

    return word

#Full paths from Latin to daughter languages
def Sinitic2Korean(word):
    return Korean(
        MiddleChinese(word))

def Sinitic2Japanese(word):
    return Japanese(
        MiddleChinese(word))

def Sinitic2Vietnamese(word):
    return Vietnamese(
        MiddleChinese(word))

def Sinitic2Mandarin(word):
    return Mandarin(
        MiddleChinese(word))

def Sinitic2Cantonese(word):
    return Cantonese(
        MiddleChinese(word))

def Sinitic2Shanghainese(word):
    return Shanghainese(
        Wu(
            MiddleChinese(word)))

def Sinitic2Min(word):
    return Min(word)

def parse_bool(val, default=True):
    if val != default:
        if val.lower() in ['0', 'false', 'no', 'n']:
            val = False
        elif val.lower() in ['1', 'true', 'yes', 'y']:
            val = True
        else:
            val = default
    return val


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='Sinitic/SiniticReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='OLD CHINESE', help='Ancestral variety')
    parser.add_argument('-t','--trace_correct', default=True, help='Bool: whether to trace correctly reconstructed forms')
    parser.add_argument('-u','--warn_unused', default=False, help='Bool: whether to print warning about unused transforms that do not affect any reflexes')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    args = vars(parser.parse_args())

    trace_correct = parse_bool(args['trace_correct'], default=True)
    warn_unused = parse_bool(args['warn_unused'], default=False)

    lang_functions = {
        'MIDDLE CHINESE':MiddleChinese,
        'MANDARIN':Sinitic2Mandarin,
        'CANTONESE':Sinitic2Cantonese,
        'SHANGHAINESE':Sinitic2Shanghainese,
        'MIN':Sinitic2Min,
        'VIETNAMESE':Sinitic2Vietnamese,
        'KOREAN':Sinitic2Korean,
        'JAPANESE':Sinitic2Japanese 
    }

    #Test all available languages by default
    if args['langs'] == None:
        args['langs'] = list(lang_functions.keys())

    if args['words'] != None:
        for word in args['words']:
            for lang in args['langs']:
                s = ''
                func = lang_functions[lang.upper()]
                reflex = func(word)
                l1 = f'{args["ancestor"]} /{word}/' 
                l2 = f'\t>{lang}: /{reflex.form}/ ({reflex.n_changes} changes)'
                s += '\n\n' + l1 + '\n' + l2
                changes = reflex.trace_changes()
                s += '\n' + changes
                print(s)
            print('\n')
        exit()

    test_data = load_reconstruction_file(args['file'], args['ancestor'], sep=',')


    for lang in args['langs']:
        lang = lang.upper()
        try:
            func = lang_functions[lang]
            test_forms([lang], func, test_data, trace_correct=trace_correct, warn_unused=warn_unused, log=f'Sinitic/{lang[0]+lang[1:].lower()}Evolution.txt')
            print('\n')
        except KeyError:
            raise KeyError(f'Variety "{lang}" not found in {args["file"]}')

