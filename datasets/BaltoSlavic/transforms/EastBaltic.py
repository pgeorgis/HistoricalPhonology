import re

from datasets.BaltoSlavic.transforms.CommonSlavic import \
    RegressivePalatalizationAssimilation
from datasets.BaltoSlavic.transforms.ProtoBaltoSlavic import ProtoBaltoSlavic
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import shiftAccent, shiftStress


def toEastBaltic(word, pos='', regions=[], **kwargs):
    word.set_stage("Proto-East Baltic")

    # # Acute (glottalization) lost in unaccented syllables
    # word.sub(rf'([{vowels}][ː̃]*)ˀ', r'\1', description='Acute lost in unaccented syllables')

    # Satemization
    word.multisub(
        patterns=['kʲ', 'ɡʲ'],
        repls=['sʲ', 'zʲ'],
        description='Satemization: /kʲ, ɡʲ/ > /sʲ, zʲ/'
    )
    
    # Accented /ɑː/ > /eː/
    word.sub('ɑ́ː', 'éː', description='Accented /ɑː/ > /eː/', uncertain=True)
    
    # Non-acuted stem accent shifts to ending (also occurred in Slavic)
    word.sub(rf'([{VOWELS}])́(ː?(?![rlmn]?[ˀː]).*)([{VOWELS}])(ː?ˀ?)$',
             r'\1\2\3́\4',
             description='Non-acuted stem accent shifts to ending'
    )
    
    # /w/ > /v/
    word.sub('w', 'v', uncertain=True)
    
    return word

def toLithuanian(word, pos='', regions=[], **kwargs):
    word.set_stage("Lithuanian")
    
    # High pitch accent becomes falling in acute syllables
    word.sub(r'́(ː?([rlmn]|.̯)?)ˀ', r'̂\1', description='High pitch accent becomes falling in acute syllables')
    # High pitch accent becomes rising in non-acute syllables
    word.sub(r'́', r'̌', description='High pitch accent becomes rising in non-acute syllables')

    # Final /(ij)aː/ > /eː/
    word.sub(r'(ij)?ɑ([̂̌])?ː(ˀ?)$', r'e\2ː\3', description='Final /(ij)aː/ > /eː/')
    # /ije/ > /iː/
    word.sub(r'i([̂̌])je', r'i\1ː', description='/ije/ > /iː/')

    # /tl, dl/ > /kl, ɡl/
    word.multisub(
        patterns=['tl', 'dl'],
        repls=['kl', 'ɡl'],
        description='/tl, dl/ > /kl, ɡl/'
    )
    
    # /VNS/ > /ṼːS/
    word.sub(rf'([{VOWELS}])[nɲ](ˀ?)s', r'\1̃ː\2s', description='Vowel nasalization: /VNS/ > /ṼːS/')

    # Accented /ai̯/ > /ɛi̯/ > /iə̯/
    word.sub(r'a([̀́̌̂])i̯', r'ɛ\1i̯', description='/ai̯/ > /ɛi̯/')
    word.sub(r'[eɛ]([̂̌]?)i̯(?!$)', r'i\1ə̯', description='/ɛi̯/ > /iə̯/')
    
    # /ei̯/ > /i/
    word.sub('ei̯', 'i')

    # Unaccented words acquire rising pitch accent on final syllable
    # for verbs, final syllable of stem
    if not re.search('[̂̌́]', word.form):
        if VERB_TAG in word.pos:
            if 'ˀ' in word.form:
                word.sub(rf'([{VOWELS}]̃?ː?[rlmn]?ˀ?)([^{VOWELS}ˀː])*ti$', r'\1̂\2ti', description='Unaccented verbs acquire falling pitch on final acute syllable of stem')
            else:
                word.sub(rf'([{VOWELS}]ː?[rlmn]?ˀ?)([^{VOWELS}ˀː])*ti$', r'\1̌\2ti', description='Unaccented verbs acquire rising pitch on final syllable of stem')
        else:
            word.transform(shiftAccent, n_syl=-1,  accent_ch='̌',
                        description='Unaccented words acquire rising pitch accent on penultimate syllable',
                        uncertain=True
            )

    # Accent shifts backward (becomes rising, unless previous syllable had acute) away from final -as
    if 'ˀ' in word.form:
        word.sub(rf'([{VOWELS}]ː?ˀ?([rlmn]|.̯)?ˀ?)([^̂̌ˈ{VOWELS}]*)ɑ([̂̌])s$', r'\1̂\3as', description='Accent shifts backward (becomes falling) away from final /-as/ onto acute syllable')
    else: 
        word.sub(rf'([{VOWELS}]ː?([rlmn]|.̯)?)([^̂̌ˈ{VOWELS}]*)ɑ([̂̌])s$', r'\1̌\3as', description='Accent shifts backward (becomes falling) away from final /-ɑs/ onto acute syllable')
    word.add_illegal_sequence(r'([ːrlmn])([̂̌])', r'\2\1', description='Pitch accent notation correction')
    word.add_illegal_sequence(rf'([{VOWELS}])(.)̯([̂̌])', r'\1\3\2̯', description='Pitch accent notation correction')
    word.sub('ˀ', '', 'Acute glottalization lost')

    word.sub('e(?![̂̌]?ː|[̂̌]?.̯)', 'ɛ', description='Short /e/ > /ɛ/')

    # /oː/ > /uə̯/
    word.sub(r'o([̀́̌̂])ː', r'u\1ə̯', description='/oː/ > /uə̯/')

    # /ɑː/ > /oː/
    word.sub(rf'ɑ([^̂̃{CONSONANTS}{VOWELS}]*?)ː', r'o\1ː', description='/ɑː/ > /oː/')
    
    # Accented /ɑ, ɛ, o/ lengthen
    word.sub(rf'([ɑeɛo][̀́̌̂])(?!ː|.̯)', r'\1ː', exception=['ɑ[̀́̌̂]?ːs$', rf'[ɑeɛo]̌ː?[nmrl][^ˈ{VOWELS}]'], description='Accented /a, e, ɛ, o/ lengthen')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # Pitch accents neutralize to stress accent on short vowels
    # (except sonorant diphthongs with circumflex accent)
    word.multisub(
        patterns=[
            rf'([{VOWELS}])[̂̌](?!ː|[nmrl][^ˈ{VOWELS}]|.̯)',
            rf'([{VOWELS}])[̂](?!ː|.̯)',
        ], 
        repls=[r'ˈ\1', r'ˈ\1'],
        description='Pitch accents neutralize to stress accent on short vowels'
    )

    # /ia/ > /ɛ/
    word.sub('ia', 'ɛ')

    # /zʲ, sʲ/ > /ʒ, ʃ/
    word.multisub(
        patterns=['zʲ', 'sʲ'],
        repls=['ʒ', 'ʃ'],
        description='/zʲ, sʲ/ > /ʒ, ʃ/',
        uncertain=True
    )
    
    # /n/ > /ŋ/ before velars
    word.sub('n(?=ʲ?[kɡxɣ])', 'ŋ', description='/n/ > /ŋ/ before velars')
    
    # Palatalization
    word.sub(r'([pbtdkɡʦʣfvszʃʒxɣlrmnŋ])(?=ˈ?[eɛij])', r'\1ʲ',
             description='Consonants are palatalized before front vowels')
    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation,
        exception=[fr'[kɡ]ʲ(?=[{CONSONANTS}])'],
        id='regressive palatalization assimilation',
        description='Regressive palatalization assimilation'
    )
    
    # Vowel reduction
    word.multisub(
        patterns=['i(?![̂̌]?[ː̃]|[̂̌]?.̯|[̂̌])', 'u(?![̂̌]?[ː̃]|[̂̌]?.̯)', 'e(?![̂̌]?[̂̌]?ː|̃)', fr'a(?![̂̌]?[ː̂]|̌ː|̃)'],
        # NB: /a/ does not reduce in acute syllables or diphthongs (/á(u)/ but does in circumflex diphthongs /aũ/
        repls=['ɪ', 'ʊ', 'ɛ', 'ɐ'],
        description='Short /i, u, e, a/ laxen to /ɪ, ʊ, ɛ, ɐ/'
    )
    
    # /ɛː/ lowers to /æː/
    word.sub('ɛ(?=[̂̌]?ː)', 'æ', description='/ɛː/ lowers to /æː/')
    
    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')
    
    # /ʧʲ, ʃʲ, ʒʲ/ > [ʨ, ɕ, ʑ]
    word.multisub(
        patterns=['ʧʲ', 'ʃʲ', 'ʒʲ'],
        repls=['ʨ', 'ɕ', 'ʑ'],
        description='/ʧʲ, ʃʲ, ʒʲ/ > [ʨ, ɕ, ʑ]'
    )
    
    # Non-palatalized /l/ is dark [ɫ]
    word.set_rule(patterns=['l(?!ʲ)'], repls=['ɫ'], id='/l/ darkening', description='Non-palatalized /l/ is dark [ɫ]')
    
    return word

def toLatvian(word, pos='', regions=[], **kwargs):
    word.set_stage("Latvian")

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # /o/ > /uɔ̯/
    word.sub('oː?', 'uɔ̯', description='/o/ > /uɔ̯/')
    
    # Stress fixed on first syllable
    word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')
    
    return word

ProtoEastBaltic = Lect(
    name = "Proto-East Baltic",
    ancestor=ProtoBaltoSlavic,
    innovations = [toEastBaltic]
)

Lithuanian = Lect(
    name = "Lithuanian",
    ancestor = ProtoEastBaltic,
    innovations = [toLithuanian]
)

Latvian = Lect(
    name = "Latvian",
    ancestor = ProtoEastBaltic,
    innovations = [toLatvian]
)
