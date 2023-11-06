from collections import defaultdict
import argparse, os, re
from reconstruction import Reflex, Lect, Region
from test_reconstruction import ReconstructionFile, test_forms
from phonUtils.initPhoneData import vowels
from phonUtils.phonTransforms import finalDevoicing, degeminate

def Old2MiddleChinese(word, pos='', **kwargs):
    word = Reflex(word)
    word.set_stage('Middle Chinese')

    # /Cr/ initial sequence becomes velarized /Cˠ/
    word.sub_syl(r'^(.+)r(?=.+)', r'\1ˠ', syl_type='ALL', description='/Cr/ initial sequence becomes velarized /Cˠ/')

    # /sˠ/ > /ʃˠ/
    word.sub('sˠ', 'ʃˠ')

    # /rl/ sequence > /ɖˠ/
    word.sub('rl', 'ɖˠ', description='/rl/ sequence > /ɖˠ/')

    # Uvular and velar stops undergo lenition and/or glottalization
    # /q/ > /ʔ~h/
    word.multisub(
        patterns=['qʰ', 'q'],
        repls=['h', 'ʔ'],
        description='/q/ > /ʔ~h/'
    )
    # /ɢ, ɢʷ/ > /ɦ/
    word.sub(r'ɢʷ?', 'ɦ', description='/ɢ, ɢʷ/ > /ɦ/')
    # Initial /ɡ/ > /ɦ/
    word.sub('^ɡ(?!l)', 'ɦ', description='Initial /ɡ/ > /ɦ/')
    
    word.sub(r'ʷ(ˠ)?', r'\1w', description='Labialization becomes labial glide')
    
    # /r/ > /l/
    word.sub('r', 'l')

    # Syllable-final stops are devoiced and unreleased
    #word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ'], description='Final obstruent devoicing')
    word.set_rule(
        patterns=[r'b(?=$|[˩˨˧˦˥])', r'd(?=$|[˩˨˧˦˥])', r'ɡ(?=$|[˩˨˧˦˥])'], 
        repls=['p', 't', 'k'], 
        description='Final obstruent devoicing')
    word.set_rule(
        patterns=[r'([ptk])(?=$|[˩˨˧˦˥])'],
        repls=[r'\1̚'], 
        syl_type='CLOSED', 
        description='Stops in syllable coda are unreleased')

    # Short vowels break
    word.multisub(
        patterns=[rf'(?<![ː{vowels}])[ɯu](?![ː{vowels}m])', rf'(?<![ː{vowels}])[ɯu](?=m)'], 
        repls=['ɨu', 'iɪ'], 
        description='Short /ɯ, u/ > /ɨu~iɪ/')
    word.sub(r'o(?!ː)', 'ɨo')
    word.multisub(
        patterns=[r'(?<![ij])a(?=ʔ)', r'(?<![ij])a(?!ː)', r'ʉɐ(?=[sʔ]?$)', r'(?<=[lntdʈɖʨʥ])ʉɐ(?=ŋ)'], 
        repls=['ɨo', 'ʉɐ', 'ɨʌ', 'ɨɐ'], 
        description='Short /a/ > /ʉɐ~ɨo~ɨɐ~ɨʌ/')
    word.sub(r'(?<=[ij])i', 'ɪ', description='/ii~ji/ > /iɪ~jɪ/')
    word.sub(r'(?<![ij])[ei](?![ːeɪ])', 'iɪ', description='/e, i/ > /iɪ/')

    # Long vowels shorten and shift
    word.sub('ɯːl', 'ʌi')
    word.sub('(?<=[kɡŋˠ])aː(?=[kɡŋ])', 'æ', description='/aː/ > /æ/ between velar(ized) consonants')
    word.sub('aː(?=ʔ?$)', 'a')
    word.sub('aː', 'ɑ')
    word.sub('uː(?=[ʔs]?$)', 'ɑu')
    word.sub('uː(?=[kɡŋ])', 'ʌ')
    word.sub('ɯː', 'ə')
    word.sub('[ɯu]ː(?=m)', 'ʌ', description='/ɯː, uː/ > /ʌ/ before /m/')
    word.sub('oː(?=[ʔs]?$)', 'əu')
    word.sub('oː(?=ŋ)', 'u')
    word.sub('oː', 'uɑ')
    word.sub(r'[ie]ː(?=[ʔs]?$)', 'ei')
    word.sub(r'[ie]ː(?=n)', 'e')
    word.sub(r'i?eː', 'e')

    # Cluster reduction
    word.multisub(
        patterns=[r'ds$', r'h[mn]l?', 'sɡ', rf'^([^{vowels}]+)l(?![ʼɨ])i?ɪ?', rf'^([^{vowels}]+)l(?![ʼi])ɨ?', rf'^([^{vowels}]+)ʔ'],
        repls=['is', 'h', 'ʣ', r'\1i', r'\1ɨ', r'\1'],
        description='Cluster reduction'
    )

    # Palatalization
    # /n~ŋ, d, k~t, h/ > /ȵ, ʥ, ʨ, ɕ/ before /i/
    word.sub(r'[nŋ](?=[ij])', 'ȵ', description='/n, ŋ/ > /ȵ/ before /i/')
    word.sub(r'd(?=[ij])', 'ʥ', description='/d/ > /ʥ/ before /i/')
    word.sub(r'[kt](ʰ)?(?=[ij])', r'ʨ\1', description='/k, t/ > /ʨ/ before /i/')
    word.sub(r'h(?=[ij])', r'ɕ', description='/h/ > /ɕ/ before /i/')

    # /lʼ, l̥/ > /d, t/
    word.sub('lʼ', 'd') 
    word.sub('l̥', 't') 
    
    # /ʔd, hd/ > /t, tʰ/
    word.sub('ʔd', 't')
    word.sub('hd', 'tʰ')
    
    # /sʰ/ > /ʦʰ/
    word.sub('sʰ', 'ʦʰ')
    # /ʔs/ > /ʦ/
    word.sub('ʔs', 'ʦ')
    
    # /t, d/ > /ʈ, ɖ/ before /ɨ/
    word.multisub(
        patterns=['t(?=ɨ)', 'd(?=ɨ)'],
        repls=['ʈ', 'ɖ'],
        description='/t, d/ > /ʈ, ɖ/ before /ɨ/'
    )
    
    # /e/ > /ɛ/ after velarized consonants
    word.sub('(?<=ˠ)e', 'ɛ', description='/e/ > /ɛ/ after velarized consonants')
    
    # Loss of /l/ in syllable coda
    word.sub(rf'([{vowels}].*)l', r'\1', description='Loss of /l/ in syllable coda')
    
    # /ə/ raises to /ʌ/ before /i/ (= glide /j/) and /m/ (why /m/?)
    word.sub('ə(?=[ij])', 'ʌ', description='/ə/ raises to /ʌ/ before /i~j/')
    word.sub('ə(?=[m])', 'ʌ', description='/ə/ raises to /ʌ/ before /m/')
    
    # Tonogenesis
    # Non-checked syllables acquire level tone
    word.sub(r'(?<=[^ptk̚ʔs])$', '˦', description='Non-checked syllables acquire level tone')
    # Final /ʔ/ > rising tone, loss of glottalized consonant
    word.sub('ʔ$', '˧˥', description='Syllables ending in /ʔ/ acquire rising tone')
    # Final /s/ > falling tone (via what? /h/?)
    word.sub('s$', '˥˩', description='Syllables ending in /s/ acquire departing (falling) tone')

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
    word = Reflex(word)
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
    word.sub('[¹²³⁴⁵˩˨˧˦˥]', '', description='Loss of tones')

    # Syllable-initial /ŋ/ deleted
    word.sub_syl('^ŋ', '', syl_type='ALL', description='Syllable-initial /ŋ/ deleted')

    return word

def MC2Japanese(word, **kwargs):
    word.set_stage('Sino-Japanese')

    # Loss of tones
    word.sub('[¹²³⁴⁵˩˨˧˦˥]', '', description='Loss of tones')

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
        'Sino-Vietnamese (Hanoi)':SinoVietnamese,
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
        reconstruction_file = ReconstructionFile(args.file, args.ancestor, sep=args.sep)
        test_data = reconstruction_file.content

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

