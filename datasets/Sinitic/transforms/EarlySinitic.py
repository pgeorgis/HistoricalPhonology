from functools import lru_cache
from histphon.reconstruction import Lect, Reflex
from histphon.constants import vowels, tonemes

@lru_cache(maxsize=None)
def Old2MiddleChinese(word, pos='', regions=[], **kwargs):
    word.set_stage('Middle Chinese', add_regions=regions)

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
    word.sub(r'(?<=[^ptk̚ʔs˩˨˧˦˥])$', '˦', description='Non-checked syllables acquire level tone')
    # Final /ʔ/ > rising tone, loss of glottalized consonant
    word.sub('ʔ$', '˧˥', description='Syllables ending in /ʔ/ acquire rising tone')
    # Final /s/ > falling tone (via what? /h/?)
    word.sub('s$', '˥˩', description='Syllables ending in /s/ acquire departing (falling) tone')

    return word

@lru_cache(maxsize=None)
def Early2LateMiddleChinese(word, pos='', **kwargs):
    word.set_stage('Late Middle Chinese')

    # /ɲ~ȵ/ > /ɻ/
    word.sub('[ɲȵ]', 'ɻ', description='/ɲ~ȵ/ > /ɻ/')

    # EMC palatals become retroflex
    word.multisub(
        patterns=['ʧ', 'ʤ'],
        repls=['ʈ͡ʂ', 'ɖ͡ʐ'],
        description='EMC palatals become retroflex'
    )

    # Voiced stops and affricates become voiced aspirated
    word.sub(r'([bdɡʣ]|ɖ͡ʐ)', r'\1ʰ', description='Voiced stops and affricates become voiced aspirated')

    # Postvocalic /ɨ/ > /j/
    word.sub(rf'(?<=[{vowels}])ɨ(?!$)', 'j', uncertain=True)

    # Loss of velarization
    word.sub('ˠ', '', description='Loss of velarization', uncertain=True)

    # /pj/ + back vowel > /f~v/
    word.sub('pj(?=[aɑɐʌou])', 'f', description='/pj/ + back vowel > /f~v/')
    # /mj/ + back vowel > /ɱ/
    word.sub('mj(?=[aɑɐʌou])', 'ɱ', description='/mj/ + back vowel > /ɱ/')

    return word

# Define lects
MiddleChinese = Lect(
    name = "Middle Chinese",
    innovations = [Old2MiddleChinese]
)

LateMiddleChinese = Lect(
    name = "Late Middle Chinese",
    ancestor=MiddleChinese,
    innovations = [Early2LateMiddleChinese],
)