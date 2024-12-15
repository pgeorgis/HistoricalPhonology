import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from histphon.reconstruction import Lect, Region
from histphon.constants import vowels, consonants
from datasets.Romance.transforms.EarlyRomance import ProtoRomance

def Sardinian(word, regions=[], **kwargs):
    word.set_stage('Sardinian')

    # /ŋ/ assimilates in place to adjacent consonants
    word.multisub(
        patterns=['ŋ(?=[ʦʣʧʤʃʒʎ]|.ʲ)', 'ŋ(?=[tdszrl])', 'ŋ(?=[pbfv])'],
        repls=['ɲ', 'n', 'm'],
        description='/ŋ/ assimilates in place to adjacent consonants'
        )

    #Campidanese dialect only
    if word.in_region('Southern Sardinia'):
        word.sub('(?<=[kɡ])l', 'ʎ', description='Campidanese: /kl, ɡl/ > /kʎ, ɡʎ/')

    #/ɛ, ɪ, ɔ, ʊ/ > /e, i, o, u/
    word.multisub(
        patterns=['ɛ', 'ɪ', 'ɔ', 'ʊ'],
        repls=['e', 'i', 'o', 'u'],
        description='Sardinian vowel shift: /ɛ, ɪ, ɔ, ʊ/ > /e, i, o, u/'
    )

    #/au̯/ > /o/ before /r/, > /a/ elsewhere
    word.multisub(
        patterns=['au̯r', 'au̯'],
        repls=['or', 'a'],
        description='/au̯/ > /o/ before /r/, > /a/ elsewhere'
    )

    #Final vowel shortens in /V_i r V_i/ sequences, stress shifts backward
    word.multisub(
        patterns=[r'([aeiou])([^aeiou]*)ˈ([ei])r\3', r'([^aeiou]+)ˈ([ei])r\2([^aeiou]*)'],
        repls=[r'ˈ\1\2\3r\3̆', r'\1ˈ\2r\3'],
        description='Final vowel shortens or is deleted in /V_i r V_i/ sequences, stress shifts backward'
    )

    #/β~v/ > /b/
    word.sub('[βv]', 'b', description='Betacism: /β~v/ merged with /b/')

    #Logudorese: /kʷ, ɡʷ/ > /b/
    if not word.in_region('Southern Sardinia'):
        word.multisub(
            patterns=['(?<=[aeiou])[kɡ]ʷ', '^[kɡ]ʷ', 'ŋ[kɡ]ʷ'],
            repls=['bb', 'b', 'mb'],
            description='Logudorese: Labialized /kʷ, ɡʷ/ > /b(b)/'
        )
    else: #Campidanese: /kʷ, ɡʷ/ > /kw, ɡw/
        word.sub(r'([kɡ])ʷ', r'\1w', description='Campidanese: /kʷ, ɡʷ/ > /kw, ɡw/')

    # Initial /ɡV/ > /b/
    word.sub(fr"^ɡ(?![{consonants}])", "b", description="Initial /ɡ/ > /b/")

    #/kj, ɡj, dʲ/ > / /ʦ, ʣ/
    word.multisub(
        patterns=['kj', 'ɡj'],
        repls=['ʦ', 'ʣ'],
        description='Palatal assibilation: /kj, ɡj/ > / /ʦ, ʣ/'
    )

    #/ss/ > /ʃʃ/
    word.sub('ss', 'ʃʃ')

    #Metathesis of /r/: /C(r)VCrV/ > /CrVCV/
    if word.in_region('Southern Sardinia'):
        word.sub(r'([ptkf])(r?)(ˈ?)([aeiou])([ptk])r(ˈ?)([aeiou])', r'\1r\3\4\5\6\7', description='Metathesis of /r/: /C(r)VCrV/ > /CrVCV/')

    #Cl > Cr
    #Cʎ > Cj
    #word.sub('(?<=[pf])l', 'r', description='Cl > Cr')
    #word.sub('(?<=[kɡ])[ʎl]', 'j', description='Cʎ > Cj')
    word.sub('(?<=[kɡpf])l', 'r', description='Cʎ > Cj')
    word.sub('(?<=[kpɡpf])ʎ', 'j', description='Cʎ > Cj')
    word.sub('ɡj', 'ɡ')

    #Single stops undergo lenition intervocalically
    #Logudorese and Campidanese: both voiced and voiceless stops undergo lenition
    #Nuorese: only voiced stops
    if not word.in_region("Nuoro"):
        word.multisub(
            patterns=[
                '(?<=[aeiou])p(?=[ˈaeiouj])',
                '(?<=[aeiou])t(?=[ˈaeiouj])',
                '(?<=[aeiou])k(?=[ˈaeiouj])'],
            repls=['b', 'd', 'ɡ'],
            description='Intervocalic lenition of voiceless stops /p, t, k/ > /b, d, ɡ/'
        )
    #Campidanese only: palatalization of velars before front vowels
    if word.in_region("Southern Sardinia"):
        word.multisub(
            patterns=['sk(?=ˈ?[ie])', 'k(?=ˈ?[ie])', 'ɡ(?=j?ˈ?[ie])'],
            repls=['ʃʃ', 'ʧ', 'ʒ'],
            description='Campidanese: palatalization and lenition of velars before front vowels /k, ɡ, sk/ > /kʲ, ɡʲ, sʲkʲ/ > /ʧ, ʒ, ʃʃ/'
        )

    word.multisub(
        patterns=[
            '(?<=[aeiou])b(?=[ˈaeiouj])',
            '(?<=[aeiou])d(?=[ˈaeiouj])',
            '(?<=[aeiou])ɡ(?=[ˈaeiouj])'],
        repls=['β', 'ð', 'ɣ'],
        description='Intervocalic lenition of voiced stops /b, d, ɡ/ > /β, ð, ɣ/'
    )

    #/iɣi/ > /iji/ > /i/
    word.sub(r'([i])ɣ(ˈ?)\1', r'\2\1', description='/iɣi/ > /iji/ > /i/')

    #Campidanese: Final unstressed /e, o/ reduce to /i, u/
    if word.in_region("Southern Sardinia"):
        word.multisub(
            patterns=[r'(?<!ˈ)e$', r'(?<!ˈ)o$'],
            repls=['i', 'u'],
            description='Campidanese: Final unstressed /e, o/ reduce to /i, u/'
        )

    if not word.in_region("Nuoro"):
        #/iβe, iβa/ > /ie, ia/
        word.multisub(
            patterns=[r'iβ([ea])', r'(?<!ˈ)i([ea])'],
            repls=[r'i\1', r'j\1'],
            description='/β/ deletes intervocalically between /i/ and /e/ or /a/'
        )

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([kl])([ts])', '[βɣ]j', r'([kɡ])([mn])', 'rn'],
        repls=[r'\2\2', 'j', r'\2\2', 'rr'],
        description='Simplification of consonant clusters'
    )

    #Word-initial epenthesis /sC/ > /isC/
    word.sub('^(?=s[ptkf])', 'i', description='Word-initial epenthesis /sC/ > /isC/')

    #/uj/ > /oj/ (?)
    word.sub('uj', 'oj')

    #/ll/ > /ɭɭ/ > /ɖɖ/
    word.sub('ll', 'ɭɭ')
    word.sub('ɭɭ', 'ɖɖ')

    #/ʎ, dʲ, tʲ/ > /ʣ, ʣ, ʦ/
    if not word.in_region("Southern Sardinia"):
        word.sub('ʎ', 'ʣ')
    else:
        word.sub('ʎ', 'll')
    word.sub('tʲ', 'ʦ')
    word.sub('dʲ', 'ʣ')

    #Epenthesis of extra short vowel after word-final consonant
    word.sub(r'([aeiou])([^aeioŭ])$', r'\1\2\1̆', description='Epenthesis of extra short vowel after word-final consonant')

    #/s/ > /z/ intervocalically
    word.sub('(?<=[aeiou])s(?=[ˈaeiou])', 'z', description='/s/ > /z/ intervocalically')

    #De-gemination of voiceless consonants
    word.sub(r'([ptks])\1', r'\1', description='De-gemination of voiceless consonants')

    return word

SouthSardinia = Region(name='Southern Sardinia')
NorthSardinia = Region(name='Northern Sardinia')
Nuoro = Region(name='Nuoro', macroregion=NorthSardinia)

Nuorese = Lect(
    name = "Nuorese",
    ancestor = ProtoRomance,
    innovations = [Sardinian],
    regions = [Nuoro]
)

Logudorese = Lect(
    name = "Logudorese",
    ancestor = ProtoRomance,
    innovations = [Sardinian],
    regions = [NorthSardinia]
)

Campidanese = Lect(
    name = "Campidanese",
    ancestor = ProtoRomance,
    innovations = [Sardinian],
    regions = [SouthSardinia]
)