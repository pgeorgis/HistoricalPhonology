import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, liquids, nasals
from phonUtils.phonTransforms import regressiveVoicingAssimilation
from histphon.reconstruction import Lect
from histphon.constants import vowels, consonants, obstruents
from datasets.Germanic.transforms.HighGerman.HighGerman import EarlyNewHighGerman, toNewHighGerman
from datasets.Germanic.transforms.regions import EastCentralGermany, EasternEurope, Poland, EastPrussia


def toEastCentralGerman(word, pos='', **kwargs):
    word.set_stage("East Central German")

    # /ʋ/ > /v/
    if word.in_region(EasternEurope):
        word.sub('ʋ', 'v')

    # Diphthongization of certain long vowels /iː, uː/ > /aɪ̯, aʊ̯/
    word.multisub(
        patterns=['iː(?![ɡ])', '[uo]ː', 'yː'],
        repls=['ai̯', 'au̯', 'øy̯'],
        description='Diphthongization of certain long vowels /iː, uː~oː, yː/ > /ai̯, au̯, øy̯/'
    )

    # /œ, øː/ and /ʏ, yː/ merged with /ɛ, e:/ and /ɪ, i:/
    unround_patterns =['øː', 'ø(?!ː|.̯)', 'y(?!̯)']
    unround_repls = ['eː', 'e', r'i']
    if not word.in_region(Poland):
        unround_patterns.append('øy̯')
        unround_repls.append('ai̯')
    word.multisub(
        patterns=unround_patterns,
        repls=unround_repls,
        description='Front rounded vowels are unrounded'
    )

    # Centralizing diphthongs simplified to monophthongs
    word.sub('ə̯', 'ː', description='Centralizing diphthongs simplified to long monophthongs')

    # Long /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː')

    # /p͡f/ simplified to /f/
    word.sub('p͡f', 'f', description='/p͡f/ simplified to /f/')
    
    # /xs/ > /ks/
    word.sub('xs', 'ks')

    
    # /nʃ/ > /ntʃ/ > /nʧ/
    word.sub('nʃ+', 'nʧ', description='/nʃ/ > /ntʃ/ > /nʧ/')
    
    # Eastern Europe (Yiddish and Wymysorys)
    if word.in_region(EasternEurope):
        # /l/ darkens to /ɫ/
        word.sub('l', 'ɫ', description='/l/ darkens to /ɫ/')
        # Loss of gemination
        word.sub(rf'([{consonants}][̥̊]*)\1', r'\1', description='Loss of gemination')

    return word


def toYiddish(word, pos='', **kwargs):
    word.set_stage('Yiddish')

    # Loss of final obstruent devoicing
    word.end_rule('final obstruent devoicing')
    word.end_rule('/z/ final devoicing')
    word.sub('[̥̊]', '', description='Loss of final obstruent devoicing')

    # Development of regressive voicing assimilation
    word.set_rule(func=regressiveVoicingAssimilation, exception=[r'[bdɡʣvzʒɣʁɦ][vmnlɫrʀ]'], description='Regressive voicing assimilation')

    # Final /ə/ is dropped
    word.sub('ə$', '', description='Final /ə/ is dropped')

    # /β/ > /b/
    word.sub('β', 'b')
    
    # /eː/ > /ei̯/
    word.sub('eː', 'ei̯')

    # /au̯/ > /ɔɪ̯/
    word.sub('au̯', 'ɔi̯', description='/au̯/ > /ɔi̯/')

    # Short /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ə/ dropped between a fricative and stop or nasal
    #word.sub(fr'(?<=[^mnŋ][{obstruents}])ə(?=[{plosives.union(nasals).union({"l"})}])', '', description='/ə/ dropped between a fricative and stop or nasal')
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.multisub(
        patterns=[
            fr'([{oral_obstruents}][̥̊]?)ə([{plosives.union(nasals).union({"l"})}])',
            fr'(?<=[{obstruents}])([{nasals.union(liquids)}])$',
        ],
        repls=[r'\1\2', r'\1̩'],
        description='/ə/ dropped between an oral obstruent and a sonorant'
    )
    # Litvish: Loss of vowel length distinctions
    word.sub('ː', '', description='Standard Yiddish and Litvish: Loss of vowel length distinctions')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?!ː)',
                rf'u(?!ː)',
                rf'o(?!ː)',
                rf'e(?!ː)',
                'i̯',
                'u̯',
                ],
        repls=['ɪ', 'ʊ', 'ɔ', 'ɛ', 'ɪ̯', 'ʊ̯'],
        description='Short vowels and diphthongs laxen'
    )

    # /x/ > /χ/
    word.sub('x', 'χ')

    return word


def toWymysorys(word, pos='', **kwargs):
    word.set_stage("Wymysorys")

    # Final /ə/ is dropped in plurals
    if 'PL' not in word.pos:
        word.sub('ə$', '', description='Final /ə/ is dropped except in plurals')
    else:
        word.sub('ə$', 'a', description='Final plural /-ə/ suffix > /-a/')

    # /β/ merged with /b/ word-finally, elsewhere merged with /v/
    word.multisub(
        patterns=['β$', 'β'],
        repls=['b', 'v'],
        description='/β/ merged with /b/ word-finally, elsewhere merged with /v/'
    )
    
    # /ei̯/ > /a/
    word.sub('ei̯', 'a')

    # /k, ɡ, x/ > /c, ɟ, ç/ after front vowels
    word.multisub(
        patterns=[r'(i[ː̯]?ŋ)k', r'(i[ː̯]?ŋ)ɡ', r'(i[ː̯]?)x'],
        repls=[r'\1c', r'\1ɟ', r'\1ç'],
        description='/k, ɡ, c/ > /c, ɟ, ç/ after front vowels'
    )

    # Short /i/ > /ei̯/ before /v, ʃ/
    word.sub('i(?=[vʃ])', 'ei̯', description='Short /i/ > /ei̯/ before /v, ʃ/', uncertain=True)
    # Short /i/ > /ɘ̟/ elsewhere
    word.sub('i(?![ː̯])', 'ɘ̟', description='Short /i/ > /ɘ̟/')
    # /ɑ/ > /i̯ø/ adjacent to /r/
    word.multisub(
        patterns=['ɑː?r', r'(rˈ?)ɑː(?!.̯)', r'(rˈ?)ɑ(?!.̯)'],
        repls=['i̯ø', r'\1i̯ø', r'\1i̯ø'],
        description='/ɑ/ > /i̯ø/ adjacent to /r/'
    )

    # Long vowels shortened
    word.sub('ː', '', description='Long vowels shortened')
    # /au̯, u/ > /œʏ̯, ʏ/
    word.multisub(
        patterns=['a[uʊ]̯', 'øy̯', '[ʊu](?!ː)'],
        repls=['œʏ̯', 'œʏ̯', 'ʏ'],
        description='/au̯~øy̯, u/ > /œʏ̯, ʏ/'
    )

    # /ɫ/ > /w/ after back vowels
    # /ɫ/ > /l/ after front vowels
    word.multisub(
        patterns=['(?<![aiʏy])ɫ̩(?![cɟ])', '(?<![aiʏy])ɫ(?![cɟ])', 'ɫ'],
        repls=['uw', 'w', 'l'],
        description='/ɫ/ > /(u)w/ after back vowels, > /l/ after front vowels'
    )

    # /o/ > /u/ before /ɫ~w/
    word.sub('o(?=[ɫw])', 'u', description='/o/ > /u/ before /ɫ/')
    # /o, ɔ/ > /ø, œ/ in closed syllables (not adjacent to coronals?)
    word.sub(r'(?<![tdʦszˈ])(ˈ)?ɔ(?![tdʦsz])', r'\1œ', description='/ɔ/ > /œ/ except adjacent to coronal obstruents')
    word.sub(r'(?<![tdʦsznˈ])(ˈ)?o(?![tdʦszn])', r'\1ø', exception=['øx'], description='/o/ > /ø/ except adjacent to coronal obstruents')
    # /o/ > /ɔ/
    word.sub('o', 'ɔ', description='Remaining short /o/ merged with /ɔ/')

    # /ɛ(r)/ > /ɑ/
    word.sub('ɛr?', 'ɑ', description='/ɛ(r)/ > /ɑ/')
    
    # /ən/ suffix simplifies to /a/
    word.sub('ən$', 'a', description='/ən/ suffix simplifies to /a/')
    
    return word


def toUpperSaxon(word, **kwargs):
    word.set_stage('Upper Saxon')

    # /β/ > /ʋ/
    word.sub('β', 'ʋ')
    
    # /x/ > /χ/
    word.sub('x', 'χ')

    # Binnendeutsche Konsonantenschwächung: all plosives become (voiceless) lenes
    word.multisub(
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'k(?![ˈʰ{vowels}])', 'k(?!ʰ)', 'ɡ̊?'],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊'],
        description="Binnendeutsche Konsonantenschwächung: plosives become (voiceless) lenes"
    )
    
    # /z/ merged with /s/
    word.sub('z̥?', 's', description='/z/ merged with /s/')
    
    # Stressed vowels lengthen in open syllables
    word.sub_syl(rf'(ˈ[{vowels}])$', r'\1ː', syl_type='OPEN', description='Stressed vowels lengthen in open syllables')

    # Loss of gemination
    word.sub(rf'([{consonants}][̥̊]*)\1', r'\1', description='Loss of gemination')

    # Stressed vowels lengthen before /r/ in coda
    word.sub_syl(rf'(ˈ[{vowels}])(?=[rʀ])', r'\1ː', syl_type='CLOSED', description='Vowels lengthen before /r/ in coda')

    # /uː, u/ > /ʉː, ɵ/
    word.sub('uː', 'ʉː')
    word.sub('u', 'ɵ', description='Short /u/ > /ɵ/')
    # /ei̯/ > /eː/
    word.sub('ei̯', 'eː')
    # Short /i/ > /ɪ/
    word.sub('i(?!ː)', 'ɪ', description='Short /i/ > /ɪ/')
    # Long /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː', description='Long /ɑː/ > /ɔː/')
    # /ɑ/ > /ʌ/
    word.sub('ɑ', 'ʌ', description='Short /ɑ/ > /ʌ/')
    # /aɪ̯/ > /ae̯/
    word.sub('aɪ̯', 'ae̯')

    # /ʀ/ > /ʁ̞/
    word.sub('ʀ', 'ʁ̞')
    # Postvocalic /ʁ̞/ > /Vˤ/
    word.multisub(
        patterns=['əʁ̞', rf'([{vowels}]ː?)ʁ̞'],
        repls=['oˤ', r'\1ˤ'],
        description='Postvocalic /ʁ̞/ > /Vˤ/'
    )
    # /ɛːˤ/ > /aːˤ/
    word.sub('ɛːˤ', 'aːˤ')
    
    # /ən/ reduces to /n̩/
    word.sub('ən', 'n̩', description='/ən/ reduces to /n̩/')
    # /n̩/ > /m̩/ after labial consonants
    word.sub(r'([bpfvʋ]̥?)n̩', r'\1m̩', description='/n̩/ > /m̩/ after labial consonants')

    # Final /ə/ is dropped on nouns, not adjectives
    if 'NOUN' in word.pos:
        word.sub('ə$', '', description='Final /ə/ is dropped from nouns')

    # Loss of final /n/ after diphthongs
    word.sub(rf'(?<=̯)n$', '', description='Loss of postvocalic final /n/')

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
    innovations = [toYiddish],
    regions = [EastPrussia]
)

UpperSaxon = Lect(
    name = "Upper Saxon",
    ancestor = EastCentralGerman,
    innovations = [toUpperSaxon],
)

Wymysorys = Lect(
    name = "Wymysorys",
    ancestor = EastCentralGerman,
    innovations = [toWymysorys],
    regions = [Poland]
)
