import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, liquids, nasals
from phonUtils.phonTransforms import regressiveVoicingAssimilation
from histphon.reconstruction import Lect
from histphon.constants import vowels, consonants, obstruents
from datasets.Germanic.transforms.HighGerman.HighGerman import EarlyNewHighGerman, toNewHighGerman
from datasets.Germanic.transforms.regions import EastCentralGermany, Poland


def toEastCentralGerman(word, pos='', **kwargs):
    word.set_stage("East Central German")

    # Loss of gemination
    word.sub(rf'([{consonants}][̥̊]*)\1', r'\1', description='Loss of gemination')

    # /ʋ/ > /v/
    word.sub('ʋ', 'v')

    # Final /ə/ is dropped
    word.sub('ə$', '', description='Final /ə/ is dropped')

    # /œ, øː/ and /ʏ, yː/ merged with /ɛ, e:/ and /ɪ, i:/
    word.multisub(
        patterns=['œ', r'ø(ː)?', 'ʏ', r'y(ː)?'],
        repls=['ɛ', r'e\1', 'ɪ', r'i\1'],
        description='Front rounded vowels are unrounded'
    )

    # Diphthongization of certain long vowels /iː, uː/ > /aɪ̯, aʊ̯/
    word.multisub(
        patterns=['iː(?![ɡ])', '[uo]ː'],
        repls=['aɪ̯', 'aʊ̯'],
        description='Diphthongization of certain long vowels /iː, uː~oː/ > /aɪ̯, aʊ̯/'
    )

    # Centralizing diphthongs simplified to monophthongs
    word.sub('ə̯', 'ː', description='Centralizing diphthongs simplified to long monophthongs')

    # /p͡f/ simplified to /f/
    word.sub('p͡f', 'f', description='/p͡f/ simplified to /f/')
    
    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # /l/ darkens to /ɫ/
    word.sub('l', 'ɫ', description='/l/ darkens to /ɫ/')

    return word


def toYiddish(word, pos='', **kwargs):
    word.set_stage('Yiddish')

    # Loss of final obstruent devoicing
    word.end_rule('final obstruent devoicing')
    word.end_rule('/z/ final devoicing')
    word.sub('[̥̊]', '', description='Loss of final obstruent devoicing')

    # Development of regressive voicing assimilation
    word.set_rule(func=regressiveVoicingAssimilation, exception=[r'[bdɡʣvzʒɣʁɦ][vmnlɫrʀ]'], description='Regressive voicing assimilation')
    
    # /eː/ > /ɛɪ̯/
    word.sub('eː', 'ɛɪ̯')

    # /aʊ̯/ > /ɔɪ̯/
    word.sub('a[uʊ]̯', 'ɔɪ̯', description='/au̯/ > /ɔɪ̯/')

    # Long /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː')

    # Short /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ə/ dropped between a fricative and stop or nasal
    #word.sub(fr'(?<=[^mnŋ][{obstruents}])ə(?=[{plosives.union(nasals).union({"l"})}])', '', description='/ə/ dropped between a fricative and stop or nasal')
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([{oral_obstruents}][̥̊]?)ə([{plosives.union(nasals).union({"l"})}])', r'\1\2̩',
             description='/ə/ dropped between an oral obstruent and a sonorant')
    word.sub(fr'(?<=[{obstruents}])([{nasals.union(liquids)}])$', r'\1̩', description='Final sonorant after obstruent becomes syllabic')

    # Litvish: Loss of vowel length distinctions
    word.sub('ː', '', description='Standard Yiddish and Litvish: Loss of vowel length distinctions')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?!ː)',
                rf'u(?!ː)',
                rf'o(?!ː)',
                rf'e(?!ː)',
                ],
        repls=['ɪ', 'ʊ', 'ɔ', 'ɛ',],
        description='Short vowels laxen'
    )

    # /x/ > /χ/
    word.sub('x', 'χ')

    return word


def toWymysorys(word, pos='', **kwargs):
    word.set_stage("Wymysorys")
    
    # /aɪ̯, aʊ̯/ > /ɑi̯, ɑu̯/
    word.multisub(
        patterns=['aɪ̯', 'aʊ̯'],
        repls=['ɑi̯', 'ɑu̯'],
        description='/aɪ̯, aʊ̯/ > /ɑi̯, ɑu̯/'
    )

    # /k, ɡ/ > /c, ɟ/ after front vowels
    word.multisub(
        patterns=[r'(iː?ŋ)k', r'(iː?ŋ)ɡ'],
        repls=[r'\1c', r'\1ɟ'],
        description='/k, ɡ/ > /c, ɟ/ after front vowels'
    )

    # Short /i/ > /ɘ̟/
    word.sub('i(?![ː̯])', 'ɘ̟', description='Short /i/ > /ɘ̟/')
    # Long vowels shortened
    word.sub('ː', '', description='Long vowels shortened')
    # /ʊ/ > /ʏ/
    word.sub('[ʊu](?!ː)', 'ʏ')

    # /ɫ/ > /w/ after back vowels
    # /ɫ/ > /l/ after front vowels
    word.multisub(
        patterns=['(?<![aiʏy])ɫ̩(?![cɟ])', '(?<![aiʏy])ɫ(?![cɟ])', 'ɫ'],
        repls=['uw', 'w', 'l'],
        description='/ɫ/ > /(u)w/ after back vowels, > /l/ after front vowels'
    )

    # /o/ > /u/ before /ɫ~w/
    word.sub('o(?=[ɫw])', 'u', description='/o/ > /u/ before /ɫ/')
    # /o/ > /ɔ/
    word.sub('o', 'ɔ')
    # /aʏ̯/ > /ɑi̯/
    word.sub('[ɑa]ʏ̯', 'ɑi̯', description='/ɑʏ̯/ > /ɑi̯/')
    # /ei̯/ > /ɑi̯/
    word.sub('ei̯', 'ɑi̯', description='/ei̯/ > /ɑi̯/')
    # /ɛ(r)/ > /ɑ/
    word.sub('ɛr?', 'ɑ', description='/ɛ(r)/ > /ɑ/')
    
    # /ən/ suffix simplifies to /a/
    word.sub('ən$', 'a', description='/ən/ suffix simplifies to /a/')
    
    return word


EastCentralGerman = Lect(
    name = "East Central German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toEastCentralGerman],
    regions = [EastCentralGermany]
)

Yiddish = Lect(
    name = "Yiddish",
    ancestor = EastCentralGerman,
    innovations = [toYiddish]
)

Wymysorys = Lect(
    name = "Wymysorys",
    ancestor = EastCentralGerman,
    innovations = [toWymysorys],
    regions = [Poland]
)
