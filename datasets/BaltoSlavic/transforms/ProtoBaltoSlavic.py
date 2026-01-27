import re

from histphon.constants import ADJECTIVE_TAG, CONSONANTS, NOUN_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import shiftAccent
from phonUtils.phonUtils.segment import segment_ipa


def HavliksLaw(word):
    """Havlík's law describes the pattern in which weak and strong yers occur. 
    Counting from the last yer in a word, the final yer is weak, 
    the previous yer is strong, the previous yer is weak, etc., 
    until a full vowel is reached, and then the pattern is started 
    again with alternating weak then strong yers."""

    segments = segment_ipa(word)
    yers_i = {i:None for i, seg in enumerate(segments) if re.search('̆', seg)} # short diacritic, only found with yers
    yer_type = ['WEAK', 'STRONG']
    for i in range(len(segments)-1, -1, -1):
        seg = segments[i]
        if i in yers_i:
            yers_i[i] = yer_type[0]
            yer_type.reverse()
        elif re.search(rf'[{VOWELS}]', seg):
            yer_type = ['WEAK', 'STRONG']
    weak = [i for i in yers_i if yers_i[i] == 'WEAK']
    strong = [i for i in yers_i if yers_i[i] == 'STRONG']

    return segments, weak, strong


def IvsicsLaw(word):
    """Ivšić's Law: pitch accent shifted one syllable leftward when it falls on a weak yer"""
    segments, weak, _ = HavliksLaw(word)
    
    for weak_idx in weak:
        # Search for pitch accent on weak yer
        pitch_accent = re.search('[́̂̌]', segments[weak_idx])
        if pitch_accent:
            # Extract the pitch accent
            pitch_accent = pitch_accent.group()
            prev_vowel_idx = weak_idx - 1
            # Find the previous vowel segment
            while not re.search(rf'[{VOWELS}]', segments[prev_vowel_idx]):
                prev_vowel_idx -= 1
            
            # Remove the pitch accent from the current weak yer
            segments[weak_idx] = re.sub('[́̂̌]', '', segments[weak_idx])
            # Add the pitch accent to the previous vowel segment
            segments[prev_vowel_idx] = re.sub(rf'^([{VOWELS}][̆̃]*)', rf'\1{pitch_accent}', segments[prev_vowel_idx])
            break
    
    return ''.join(segments)



def toProtoSlavic(word, regions=[], **kwargs):
    word.set_stage('Proto-Slavic', add_regions=regions)
    
    # /tl/ > /dl/
    word.sub('tl', 'dl')
    
    # /ai̯/ > /ɛː/
    word.sub(r'a(́)?i̯', r'ɛ\1ː', description='/ai̯/ > /ɛː/')

    # Short /a/ > /o/
    word.sub(r'a(́?)(?![ː́]|.̯)', r'o\1', description='Short /a/ > /o/')
    
    # Long /aː/ shortened
    word.sub(r'a(́)?ː', r'a\1', description='Long /aː/ shortened')
    
    # Long /oː/ > /a/
    word.sub(r'o(́)?ː', r'a\1', description='Long /oː/ > /a/')

    # Epenthesis of /w/ before accented word-initial high back vowels
    # most likely occurs before /uː/ > /ɯː/
    word.sub('(?<!.)(?=[uɯ]ː?[̀́̂̌ˀ])', 'w', description='Epenthesis of /w/ before word-initial /u/') 
    
    # Long /uː/ unrounded to *y /ɯː/
    word.sub(r'u(́)?ː', r'ɯ\1ː', description='Long /uː/ unrounded to *y /ɯː/')

    # /au̯/ > /aw/
    word.sub(r'a(́)?u̯', r'u\1ː', description='/au̯/ > /uː/')

    # Long /eː/ lowered to /ɛː/
    word.sub(r'e(́)?ː', r'ɛ\1ː', description='Long /eː/ lowered to /ɛː/')
    
    # /jos/ > /is/ (uncertain?)
    word.sub(r'jo(́)?s', r'i\1s', description='/jos/ > /is/', uncertain=True)
    
    # Liquid diphthongs' shift glottalization to vocalic component: /VLˀ/ > /VˀL/
    word.sub(r'([lrmn]́?)ˀ', r'ˀ\1', description="'Sonorant diphthongs' shift glottalization to vocalic component")

    # Dybo's Law: accent shifted one syllable to the right from non-acute and onto acute syllables
    word.sub(rf'([{VOWELS}])́([ː̃]*)([^ˀ{VOWELS}]*[{VOWELS}])(?=ː?̃?ˀ)', r'\1\2\3́',
             description="Dybo's Law: accent shifted one syllable to the right from non-acute and onto acute syllables")    

    # Word-final syllables with the Balto-Slavic acute shortened
    word.sub(rf'(([{VOWELS}]̃?)ː?)ˀ$', r'\2ˀ', description='Word-final syllables with Balto-Slavic acute shortened')

    # Acute (glottalization) lost in unaccented syllables
    word.sub(rf'([{VOWELS}][ː̃]*)ˀ', r'\1', description='Acute lost in unaccented syllables')

    # Non-acuted accented syllables acquire falling pitch
    word.sub('́(?!̃?ː?ˀ)', '̂', description='Non-acuted accented syllables acquire falling pitch')
    # Acute replaces earlier (high) pitch accent on acute syllables (later becomes rising pitch in Common Slavic)
    word.sub('́(?=̃?ː?ˀ)', '', description='Acute glottalization replaces pitch accent on acute syllables')

    # Velar palatalization before front vowels: /k/ > /c/, /g/ > /ɟ/
    word.multisub(
        patterns=['k(?=ˈ?[ieɛj])', 'ɡ(?=ˈ?[ieɛj])', 'cj', 'ɟj'],
        repls=['c', 'ɟ', 'c', 'ɟ'],
        description='Velar palatalization before front vowels: /k/ > /c/, /g/ > /ɟ/'
    )
    
    # Palatal spirantization: /c/ > /ʦ/, /ɟ/ > /ʣ/
    # in the case of /c/, unless preceded by a nasal
    word.multisub(
        patterns=['(?<![mnŋ])c', 'ɟ'],
        repls=['ʦ', 'ʒ'],
        description='Palatal spirantization: /c/ > /ʦ/, /ɟ/ > /ʣ/ > /ʒ/'
    )
    
    # /-os/ suffix reduced to /-us/
    word.sub('o([́̂̌]?)s(?=$)', r'u\1s', description='/-os/ suffix reduced to /-us/', uncertain=True)

    # Loss of nominal/adjectival /-s/ suffix
    if NOUN_TAG in word.pos or ADJECTIVE_TAG in word.pos:
        word.sub('s$', '', description='Loss of nominal/adjectival /-s/ suffix')

    # Short /i/ and /u/ reduce to *ь /ĭ/ and *ъ /ŭ/
    word.multisub(
        patterns=['i(?![̯ː̃])', 'u(?![̯ː̃])'],
        repls=['ĭ', 'ŭ'],
        description='Short /i/ and /u/ reduce to *ь /ĭ/ and *ъ /ŭ/'
    )

    # /ei̯/ > /i/
    word.sub(r'e(́)?i̯', r'i\1', description='/ei̯/ > /i/')

    # Ruki Law: /ʃ/ > /x/ after /r/, /u/, /k/, /i/
    word.sub(rf'([ruki][́̂̌̃ːˀ]*)ʃ(?![{CONSONANTS}])', r'\1x', description='Ruki Law: /ʃ/ > /x/ after /r/, /u/, /k/, /i/')

    # Ivšić's Law
    # Pitch accent shifted one syllable leftward when it falls on a weak yer
    # Acquires rising neoacute pitch accent
    word.transform(IvsicsLaw, description="Ivšić's Law: pitch accent shifted one syllable leftward when it falls on a weak yer")

    # Unaccented + non-acuted words acquire falling accent on penultimate syllable
    if not re.search("[̀́̂̌ˀ]", word.form):
        word.transform(shiftAccent,
                       n_syl=-2,
                       accent_ch="̂",
                       description='Formerly unaccented words acquire falling pitch accent on penultimate syllable',
                       uncertain=True
        )

    # Vowels nasalized before NC cluster
    word.multisub(
        patterns=[rf'([{VOWELS}])([̌́̂])[mnŋ](?=[{CONSONANTS}])', rf'([{VOWELS}]̆?)[mnŋ](?=[{CONSONANTS}])'],
        repls=[r'\1̃\2ː', r'\1̃'],
        use_context=True,
        syl_type='CLOSED',
        description='Vowels nasalized before NC syllable coda'
    )
    
    # /ĩ/ > /ẽ/
    word.sub('ĭ?̃', 'ẽ', description='/ĩ/ > /ẽ/')

    # *ź /zʲ/ and *ś /sʲ/ merged with /z/ and /s/
    word.multisub(
        patterns=['zʲ', 'sʲ'],
        repls=['z', 's'],
        description='*ź /zʲ/ and *ś /sʲ/ merged with /z/ and /s/'
    )
    
    # Simplification of clusters
    word.sub('ps', 's', description='Simplification of clusters')
   
    # /w/ lost in syllable onset before unaccented rounded vowels
    word.sub(r'^w(?=[uoɔ][ː̃]?($|[^̂́̌ː̃ˀ]))', '', description='Initial /w/ lost before rounded vowels')

    # /w/ > /v/
    word.sub('w', 'v', description='/w/ > /v/')

    return word


ProtoBaltoSlavic = Lect(
    name = "Proto-Balto-Slavic"
)

ProtoSlavic = Lect(
    name = "Proto-Slavic",
    ancestor=ProtoBaltoSlavic,
    innovations = [toProtoSlavic]
)
