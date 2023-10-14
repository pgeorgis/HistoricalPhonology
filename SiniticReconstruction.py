from collections import defaultdict
import argparse, os, re
from reconstruction import Word, Lect, Region, load_reconstruction_file, test_forms
from phonUtils.phonTransforms import finalDevoicing, degeminate

def Old2MiddleChinese(word, pos='', **kwargs):
    word = Word(word)
    word.set_stage('Middle Chinese')

    #/Cr/ initial sequence becomes velarized /Cˠ/
    word.sub_syl(r'^(.)r', r'\1ˠ', syl_type='ALL', description='/Cr/ initial sequence becomes velarized /Cˠ/')

    #Stops devoice
    word.multisub(
        patterns=['b', 'd', 'ɡ'],
        repls=['p', 't', 'k'],
        description='Stops devoice: /b, d, ɡ/ > /p, t, k/'
    )

    #Syllable-final stops are unreleased
    word.sub_syl(r'([ptk])$', r'\1̚', syl_type='CLOSED', description='Syllable-final stops are unreleased')

    word.sub('ɯː', 'ə')

    # Tonogenesis
    # Syllables ending in /ʔ/ acquire rising tone, loss of glottalized consonant
    word.sub_syl('ʔ$', '³⁵', syl_type='CLOSED', description='Syllables ending in /ʔ/ acquire rising tone')

    return word

def MC2Mandarin(word, **kwargs):
    word.set_stage('Mandarin')

    return word

def MC2Jin(word, **kwargs):
    word.set_stage('Jin')

    return word

def MC2Xiang(word, **kwargs):
    word.set_stage('Xiang')

    return word

def MC2Gan(word, **kwargs):
    word.set_stage('Gan')

    return word

def MC2Yue(word, **kwargs):
    word.set_stage('Yue')

    return word

def MC2Hakka(word, **kwargs):
    word.set_stage('Hakka')

    return word

def MC2Wu(word, **kwargs):
    word.set_stage('Wu')

    return word

def Wu2Shanghainese(word, **kwargs):
    word.set_stage('Shanghainese')

    return word

def OldChinese2Min(word, **kwargs):
    word = Word(word)
    word.set_stage('Min')

    return word

def Min2MinBei(word, **kwargs):
    word.set_stage('Min Bei')

    return word

def Min2MinDong(word, **kwargs):
    word.set_stage('Min Dong')

    return word

def MinDong2Fuzhounese(word, **kwargs):
    word.set_stage('Fuzhounese')

    return word

def Min2MinNan(word, **kwargs):
    word.set_stage('Min Nan')

    return word

def MinNan2Taiwanese(word, **kwargs):
    word.set_stage('Taiwanese Hokkien')

    return word

def MinNan2Teochew(word, **kwargs):
    word.set_stage('Teochew')

    return word

def MC2Korean(word, **kwargs):
    word.set_stage('Sino-Korean')

    # Loss of tones
    word.sub('[¹²³⁴⁵]', '', description='Loss of tones')

    # Syllable-initial /ŋ/ deleted
    word.sub_syl('^ŋ', '', syl_type='ALL', description='Syllable-initial /ŋ/ deleted')

    return word

def MC2Japanese(word, **kwargs):
    word.set_stage('Sino-Japanese')

    # Loss of tones
    word.sub('[¹²³⁴⁵]', '', description='Loss of tones')

    # Syllable-final nasals neutralized to /ɴ/
    word.sub_syl('[mnŋɲ]$', 'ɴ', syl_type='CLOSED', description='Syllable-final nasals neutralized to /ɴ/')

    # Syllable-initial /ŋ/ > /ɡ/
    word.sub_syl('^ŋ', 'ɡ', syl_type='ALL', description='Syllable-initial /ŋ/ > /ɡ/')

    return word

def MC2Vietnamese(word, **kwargs):
    word.set_stage('Sino-Vietnamese')

    #/p, pʰ, t~d/ > /ɓ, f, ɗ/
    #/tʰ/ remains the same
    word.multisub(
        patterns=['pʰ', 'p(?!̚)', '[td](?![ʰ̚])'],
        repls=['f', 'ɓ', 'ɗ'],
        description='Vietnamese sound changes: /p, pʰ, t~d/ > /ɓ, f, ɗ/'
    )

    # Syllable-final nasals neutralized to /ɴ/
    #word.sub_syl('[mnŋɲ](?=[˩˨˧˦˥ˀ]*$)$', 'ŋ͡m', syl_type='CLOSED', description='Syllable-final nasals neutralized to /ɴ/')

    return word

#Define regions
SouthChina = Region(name='Southern China')

# Define lects
MiddleChinese = Lect(
    name = "Middle Chinese",
    innovations = [Old2MiddleChinese]
)

Mandarin = Lect(
    name = "Mandarin",
    ancestor = MiddleChinese,
    innovations = [MC2Mandarin]
)

Sichuanese = Lect(
    name = "Sichuanese Mandarin",
    ancestor = MiddleChinese,
    innovations = [MC2Mandarin]
)

Jin = Lect(
    name = "Jin",
    ancestor = MiddleChinese,
    innovations = [MC2Jin]
)

NewXiang = Lect(
    name = "New Xiang",
    ancestor = MiddleChinese,
    innovations = [MC2Xiang]
)

Wu = Lect(
    name = "Wu",
    ancestor = MiddleChinese,
    innovations = [MC2Wu]
)

Shanghainese = Lect(
    name = "Shanghainese",
    ancestor = Wu,
    innovations = [Wu2Shanghainese]
)

Meixian = Lect(
    name = "Meixian Hakka",
    ancestor = MiddleChinese,
    innovations = [MC2Hakka]
)

Sixian = Lect(
    name = "Sixian Hakka",
    ancestor = MiddleChinese,
    innovations = [MC2Hakka]
)

Gan = Lect(
    name = "Gan",
    ancestor = MiddleChinese,
    innovations = [MC2Gan]
)

Cantonese = Lect(
    name = "Cantonese",
    ancestor = MiddleChinese,
    innovations = [MC2Yue]
)

Hoisanese = Lect(
    name = "Hoisanese",
    ancestor = MiddleChinese,
    innovations = [MC2Yue]
)

Min = Lect(
    name = "Min",
    innovations = [OldChinese2Min]
)

Teochew = Lect(
    name = "Teochew",
    ancestor = Min,
    innovations = [Min2MinNan, MinNan2Teochew]
)

Hokkien = Lect(
    name = "Taiwanese Hokkien",
    ancestor = Min,
    innovations = [Min2MinNan, MinNan2Taiwanese]
)

Fuzhounese = Lect(
    name = "Fuzhounese Min Dong",
    ancestor = Min,
    innovations = [Min2MinDong, MinDong2Fuzhounese]
)

MinBei = Lect(
    name = "Min Bei",
    ancestor = Min,
    innovations = [Min2MinBei]
)

SinoKorean = Lect(
    name = "Sino-Korean",
    ancestor = MiddleChinese,
    innovations = [MC2Korean]
)

SinoJapanese = Lect(
    name = "Sino-Japanese",
    ancestor = MiddleChinese,
    innovations = [MC2Japanese]
)

SinoVietnamese = Lect(
    name = "Sino-Vietnamese",
    ancestor = MiddleChinese,
    innovations = [MC2Vietnamese]
)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='Sinitic/SiniticReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='Old Chinese', help='Ancestral variety')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False)
    args = parser.parse_args()

    lang_functions = {
        'Middle Chinese':MiddleChinese,
        'Mandarin (Beijing)':Mandarin,
        'Sichuanese (Chengdu)':Sichuanese,
        'Jin (Taiyuan)':Jin,
        'Xiang (Changsha)':NewXiang,
        'Wu (Shanghai)':Shanghainese,
        'Gan (Nanchang)':Gan,
        'Cantonese (Hong Kong)':Cantonese,
        'Hoisanese (Taishan)':Hoisanese,
        'Sixian Hakka (Miaoli)':Sixian,
        'Meixian Hakka (Guangdong)':Meixian,
        'Min Bei (Jian’ou)':MinBei,
        'Min Dong (Fuzhou)':Fuzhounese, #Fuzhounese Min Dong
        'Min Nan (Teochew)':Teochew,
        'Min Nan (Taipei)':Hokkien, #Taiwanese Hokkien 
        'Sino-Vietnamese':SinoVietnamese,
        'Sino-Korean':SinoKorean,
        'Sino-Japanese':SinoJapanese 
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
        test_data = load_reconstruction_file(args.file, args.ancestor, sep=args.sep)


        for lang in langs:
            try:
                func = lang_functions[lang].reflex
                if isinstance(func, tuple):
                    func, kwargs = func
                else:
                    kwargs = {}
                #lang_name = ''.join([w[0].upper() + w[1:].lower() for w in lang.split()])
                lang_name = re.sub(r' ', '', lang)
                lang_name = re.sub(r'\(.+', '', lang_name)
                test_forms([lang], func, test_data, trace_incorrect=True, trace_correct=True, warn_unused=args.warn_unused, log=f'Sinitic/{lang_name}Evolution.txt', **kwargs)
            except KeyError:
                raise KeyError(f'Variety "{lang}" not found in {args.file}')

