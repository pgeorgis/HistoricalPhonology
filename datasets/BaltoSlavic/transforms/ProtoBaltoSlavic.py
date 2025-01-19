# import sys
# from pathlib import Path
# sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
# from phonUtils.segment import segment_ipa
# from phonUtils.syllables import syllabify
# from phonUtils.phonTransforms import regressiveVoicingAssimilation
from histphon.constants import VOICED_CONSONANTS, vowels
from histphon.reconstruction import Lect, Region

def toProtoSlavic(word, regions=[], **kwargs):
    word.set_stage('Proto-Slavic', add_regions=regions)
    
    # /tl/ > /dl/
    word.sub('tl', 'dl')
    
    # /ai̯/ > /ɛː/
    word.sub(r'a(́)?i̯', r'ɛ\1ː', description='/ai̯/ > /ɛː/')
    
    # Short /a/ > /o/
    word.sub('a(?!́?ː)', 'o', description='Short /a/ > /o/')
    
    # Long /uː/ unrounded to *y /ɨ/
    word.sub(r'u(́)?ː', r'ɨ\1', description='Long /uː/ unrounded to *y /ɨ/')
    
    # Long /eː/ lowered to /ɛː/
    word.sub(r'e(́)?ː', r'ɛ\1ː', description='Long /eː/ lowered to /ɛː/')
    
    # Liquid diphthongs' shift glottalization to vocalic component: /VLˀ/ > /VˀL/
    word.sub(r'([lrmn]́?)ˀ', r'ˀ\1', description="'Sonorant diphthongs' shift glottalization to vocalic component")

    # Dybo's Law: accent shifted one syllable to the right from non-acute and onto acute syllables
    word.sub(rf'([{vowels}])́([ː̃]*)([^ˀ{vowels}]*[{vowels}])(?=ː?̃?ˀ)', r'\1\2\3́',
             description="Dybo's Law: accent shifted one syllable to the right from non-acute and onto acute syllables")    

    # Word-final syllables with the Balto-Slavic acute shortened
    word.sub(rf'(([{vowels}]̃?)ː?)ˀ$', r'\2ˀ', description='Word-final syllables with Balto-Slavic acute shortened')

    # Acute (glottalization) lost in unaccented syllables
    word.sub(rf'([{vowels}][ː̃]*)ˀ', r'\1', description='Acute lost in unaccented syllables')

    # Accented syllables acquire rising pitch
    word.sub('́', '̌', description='Accented syllables acquire rising pitch')

    # Velar spirantization before front vowels: /k/ > /ʦ/, /g/ > /ʣ/
    word.multisub(
        patterns=['k(?=ˈ?[ieɛj])', 'ɡ(?=ˈ?[ieɛj])'],
        repls=['ʦ', 'ʣ'],
        description='Velar palatalization before front vowels: /k/ > /ʦ/, /g/ > /ʣ/'
    )
    
    # Short /i/ and /u/ reduce to *ь /ĭ/ and *ъ /ŭ/
    word.multisub(
        patterns=['i(?![̯ː])', 'u(?![̯ː])'],
        repls=['ĭ', 'ŭ'],
        description='Short /i/ and /u/ reduce to *ь /ĭ/ and *ъ /ŭ/'
    )
    
    # Loss of nominal/adjectival /-s/ suffix
    if word.pos in ['NOUN', 'ADJ']:
        word.sub('s$', '', description='Loss of nominal/adjectival /-s/ suffix')

    # Unstressed /-o/ suffix reduced to /-ŭ/
    word.sub('o(?=$)', 'ŭ', description='Unstressed /-o/ suffix reduced to /-ŭ/', uncertain=True)
    
    # /w/ > /v/
    word.sub('w', 'v', description='/w/ > /v/')
    
    return word

def toProtoWestBaltic():
    return

ProtoBaltoSlavic = Lect(
    name = "Proto-Balto-Slavic"
)

ProtoSlavic = Lect(
    name = "Proto-Slavic",
    ancestor=ProtoBaltoSlavic,
    innovations = [toProtoSlavic]
)
