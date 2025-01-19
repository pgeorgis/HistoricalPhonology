import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.phonTransforms import shiftStress
from datasets.BaltoSlavic.transforms.CommonSlavic import RegressivePalatalizationAssimilation
from histphon.constants import vowels, consonants, obstruents, sonorants
from histphon.reconstruction import Lect
from datasets.BaltoSlavic.transforms.ProtoBaltoSlavic import ProtoBaltoSlavic

def toEastBaltic(word, pos='', regions=[], **kwargs):
    word.set_stage("Proto-East Baltic")

    # Acute (glottalization) lost in unaccented syllables
    word.sub(rf'([{vowels}][ː̃]*)ˀ', r'\1', description='Acute lost in unaccented syllables')

    # Satemization
    word.multisub(
        patterns=['kʲ', 'ɡʲ'],
        repls=['sʲ', 'zʲ'],
        description='Satemization: /kʲ, ɡʲ/ > /sʲ, zʲ/'
    )
    
    # Accented /aː/ > /eː/
    word.sub('áː', 'éː', description='Accented /aː/ > /eː/', uncertain=True)
    
    # Non-acuted stem accent shifts to ending (also occurred in Slavic)
    word.sub(rf'([{vowels}])́(ː?(?![rlmn]?[ˀː]).*)([{vowels}])(ː?ˀ?)$',
             r'\1\2\3́\4',
             description='Non-acuted stem accent shifts to ending'
    )
    
    # /w/ > /v/
    word.sub('w', 'v', uncertain=True)
    
    return word

def toLithuanian(word, pos='', regions=[], **kwargs):
    word.set_stage("Lithuanian")

    # /tl/ > /kl/
    word.sub('tl', 'kl', description='/tl/ > /kl/')

    # Accented /ai̯/ > /iə̯/ (intermediate stages?)
    word.sub(r'ái̯', r'íə̯', description='/ai̯/ > /iə̯/', uncertain=True)
    
    # # Pitch accents neutralize to stress accent
    # word.sub(rf'([{vowels}])[̀́̌̂]', r'ˈ\1', description='Pitch accents neutralize to stress accent')
    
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
    word.sub(r'([pbtdkɡʦʣfvʃʒxɣlrmnŋ])(?=ˈ?[eij])', r'\1ʲ',
             description='Consonants are palatalized before front vowels')
    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation,
        id='regressive palatalization assimilation',
        description='Regressive palatalization assimilation'
    )
    
    # Vowel reduction
    word.multisub(
        patterns=['i(?!ː|.̯)', 'u(?!ː|.̯)', 'e(?!ː)', 'a(?!ː)'],
        repls=['ɪ', 'ʊ', 'ɛ', 'ɐ'],
        description='Short /i, u, e, a/ laxen to /ɪ, ʊ, ɛ, ɐ/'
    )
    
    # /ʧʲ, ʃʲ, ʒʲ/ > [ʨ, ɕ, ʑ]
    word.multisub(
        patterns=['ʧʲ', 'ʃʲ', 'ʒʲ'],
        repls=['ʨ', 'ɕ', 'ʑ'],
        description='/ʧʲ, ʃʲ, ʒʲ/ > [ʨ, ɕ, ʑ]'
    )
    
    return word

def toLatvian(word, pos='', regions=[], **kwargs):
    word.set_stage("Latvian")
    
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
