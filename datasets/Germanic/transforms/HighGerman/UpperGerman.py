import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, liquids, nasals
from phonUtils.phonTransforms import degeminate
from histphon.reconstruction import Lect, Dialect
from histphon.constants import vowels, consonants, obstruents
from datasets.Germanic.transforms.HighGerman.HighGerman import EarlyNewHighGerman, toNewHighGerman, GermanRVocalization
from datasets.Germanic.transforms.HighGerman.HighFranconian import StandardGerman
from datasets.Germanic.transforms.regions import Switzerland, Alsace, Swabia, Bavaria, Austria


def toBavarian(word, pos='', **kwargs):
    word.set_stage('Bavarian')
    
    # Stressed /ɑ(ː)/ > /ɔ(ː)/
    word.sub('ˈɑ(?!.̯)', 'ˈɔ', description='Stressed /ɑ(ː)/ > /ɔ(ː)/')
    # Unstressed /ɑ/ > /a/
    word.sub('(?<!ˈ)ɑ', 'a', description='Unstressed /ɑ/ > /a/')

    # Low vowels lengthened in monosyllabic words ending in a lenis consonant
    word.sub_nsyl(rf'([ɑɒaæɔ])(?=[bdɡzln][̥̊]?$)', r'\1ː', n_syl=1, op='=', description='Low vowels lengthened in monosyllabic words ending in a lenis consonant')

    # /z/ merged with /s/
    word.sub('z̥?', 's', description='/z/ merged with /s/')

    # Loss of final unstressed vowels
    word.sub(rf'(?<!ˈ)[{vowels}]$', '', description='Loss of final unstressed vowels')

    # Bavarian diphthong shifts
    word.multisub(
        patterns=['ɛ(i̯|j+)', 'ao̯', 'u[oə]̯', '(yə̯|i[oə]̯)'],
        repls=['oɐ̯', 'ou̯', 'uɐ̯', 'iɐ̯'],
        description='Bavarian diphthong shifts: /ɛi̯, ao̯, uə̯, yə̯~iə̯/ - /oɐ̯, ou̯, uɐ̯, iɐ̯/'
    )

    # /x/ > /ç/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'x(?!ˈ?[aɑoɔuʊ])'],
        repls=['ç'], 
        exception=[r'[aɑɒɐoɔuʊ](ə̯|ɐ̯)?[ː̯]*ç'],
        description='/x/ > /ç/ except adjacent to back vowels')
    # /yː, ø(ː)/ unrounded and merged with /i, e~ɛ/
    word.multisub(
        patterns=['øy̯', 'yː', 'øː', 'ø'],
        repls=['ei̯', 'iː', 'eː', 'e'],
        description='/yː, ø(ː)/ unrounded and merged with /i, e/'
    )

    # Short /y/ merges with /i/
    word.sub('y', 'i', description='Short /y/ merges with /i/')

    # /au̯/ > /aː/ before labials
    word.sub('[aɑ]u̯(?=[mpbfv])', 'aː', description='/au̯/ > /aː/ before labials')
    
    # /æː/ > /aː/
    word.sub('æː', 'aː')

    # /ei̯/ > /ai̯/
    word.sub('ei̯', 'ai̯')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ̊?(?!̊?$)', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # Voiceless (fortis) /p, t, k/ and voiced (lenis) plosives /b, d, g/ merged as /b̥, d̥, ɡ̊/
    # Exception is word-initial /k/ when a vowel follows
    word.multisub(
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'^kʰ?(?![ˈʰ{vowels}])', '(?<!^)k', 'ɡ̊?'],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊'],
        description="Voiceless (fortis) /p, t, k/ and voiced (lenis) plosives /b, d, g/ merged as /b̥, d̥, ɡ̊/"
    )
    # Initial /k/ is aspirated
    word.sub('^kʰ?', 'kʰ', description='Initial /k/ is aspirated')

    # Intervocalic /b̥/ > /β/
    word.sub(rf'([{vowels}][ː̯̃]*[lr]?)b̥?(?=ˈ?[{vowels}])', r'\1β', description='Intervocalic /b̥/ > /β/')

    # Unstressed vowels dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([{oral_obstruents}][̥̊]?)[{vowels}]([{plosives.union(nasals).union({"l"})}])', r'\1\2̩',
             description='Unstressed vowels dropped between an oral obstruent and a sonorant')
    # Final /ɡ̊n/ > /ɡ̊ŋ/ > /ŋ/
    word.sub('(?<!ŋ)(ɡ̊)+n̩?$', 'ŋ', description='Final /ɡ̊n/ > /ɡ̊ŋ/ > /ŋ/') 
    # Final /b̥n/ > /b̥m/ > /m/
    word.sub('(b̥|β)n̩?$', 'm', description='Final /b̥n, βn̩/ > /b̥m/ > /m/') 
    word.sub(fr'([{obstruents}][̥̊]?)([{nasals.union(liquids)}])$', r'\1\2̩', description='Final sonorant after obstruent becomes syllabic')
    # /nf/ > /mf/
    word.sub('nf', 'mf')
    # Syllabic /n̩/ vocalized to /a/ after velars and word-medially
    word.sub(fr'([kɡx]̊?)n̩', r'\1a', 'Syllabic /n̩/ vocalized to /a/ after velars')
    word.sub(fr'n̩(?!$)', r'a', 'Syllabic /n̩/ vocalized to /a/ word-medially')
    # Loss of gemination except intervocalically
    word.sub(rf'([pbtdkɡfvszʃxmnlr][̥̊]?)\1(?!ˈ?[{vowels}])', r'\1', description='Loss of gemination except intervocalically')

    # Loss of word-final /n/ after vowels
    word.sub(rf'([{vowels}][ː̯̃]*)n$', r'\1', description='Loss of word-final /n/ after vowels')
    
    # Loss of final post-vocalic /ç/
    word.sub(rf'([{vowels}][ː̯̃]*)ç$', r'\1', description='Loss of final post-vocalic /ç/')

    # Postvocalic (but not intervocalic) /r/ is vocalized to /a/
    word.transform(GermanRVocalization, target='ɐ', description='Postvocalic /r/ is vocalized to /ɐ/')
    word.sub('ɐ̯ɐ', 'ɐ̯', description='Postvocalic /r/ is vocalized to /ɐ/')
    word.sub('[ɑa]ɐ', 'ɐ', description='Postvocalic /r/ is vocalized to /ɐ/')

    # /l/ > /j/ in syllable coda
    word.sub_syl(rf'([{vowels}][ː̯]?)l+', r'\1j', syl_type='CLOSED', description='/l/ > /j/ in syllable coda')

    # /ɒj/ > /oj/
    word.sub('ɒj', 'oj')

    return word

def toAlemannic(word, pos='', **kwargs):
    word.set_stage('Alemannic')

    # /ɑː, ɑ/ > /ɔː~oː, ɒ/
    if word.in_region(Swabia):
        word.sub('ɑː', 'ɔː')
    else:
        word.sub('[ɔɑ]ː', 'oː')
        word.sub('ˈɑ(?!.̯)', 'ˈɒ', description='Short stressed /ɑ/ > /ɒ/')

    # Vowels lengthened in monosyllabic words ending in a lenis consonant
    word.sub_nsyl(rf'([{vowels}])(?=[bdɡvzmnl][̥̊]?$)', r'\1ː', n_syl=1, op='=', description='Vowels lengthened in monosyllabic words ending in a lenis consonant')

    # /z/ merged with /s/
    word.sub('z̥?', 's', description='/z/ merged with /s/')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    # /mb/ simplifies to /mm/
    word.sub(r'mb[̥̊]?', 'mm', description='/mb/ simplifies to /mm/')

    # /lp͡f/ simplifies to /lf/
    word.sub('lp͡f', 'lf', description='/lp͡f/ simplifies to /lf/')


    return word

def toSwabian(word, **kwargs):
    word.set_stage('Swabian')
    # /æː/ > /ɛː/
    word.sub('æː', 'ɛː')
    # /ɑ/ > /a/
    word.sub('ɑ', 'a')
    # /uː/ > /au̯/
    if "PRON" not in word.pos:
        word.sub('uː', 'au̯')
    # /au̯/ > /ao̯/
    word.sub('au̯', 'ao̯')

    # /io̯/ > /iə̯/
    word.multisub(
        patterns=['io̯'],
        repls=['iə̯'],
        description='/io̯/ reduced to /iə̯/'
    )

    # /ɛi̯~ei̯/ > /ɔe̯/
    word.sub('[ɛe]i̯', 'ɔe̯')

    # /iː/ > /ae̯/
    word.sub(rf'iː(?![{vowels}]|[ɡ])', 'əi̯', description='/iː/ > /əi̯/')
    # /y/ unrounds to /i/
    word.sub('y', 'i', description='/y/ unrounds to /i/')
    # (former /yː/ >) /iː/ > /ae̯/
    word.sub(rf'iː(?![{vowels}]|[ɡ])', 'ae̯', description='/iː/ > /ae̯/')
    # /ø/ unrounds to /e/
    word.sub('ø', 'e', description='/ø/ unrounds to /e/')

    # Borrowings from Standard German
    word = word.loan_from(
        etyma=[
            "ɣˈɑi̯stɑz", # GHOST <Geist>
            "xˈɑi̯lɑɣɑz", # HOLY <heilig>
        ],
        patterns=['aɪ̯', 'ɪ', 'ç', 'st'],
        repls=['ae̯', 'i', 'ɡ̊', 'ʃt'],
        source=StandardGerman,
        description="Borrowed from Standard German"
    )

    # Initial /k/ acquires aspiration
    word.sub('^k(?!ʰ)', 'kʰ', description='Initial /k/ acquires aspiration')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # Voicing distinction lost on stops; all become voiced/lenis
    # except initial /k/, which is aspirated
    word.end_rule(id='regressive voicing assimilation')
    word.multisub(
        patterns=['p|b̥', 'b̥?͡f', 't|d̥', 'k(?!ʰ)', 'ɡ̊'],
        repls=['b', 'b̥͡f', 'd', 'ɡ', 'ɡ'],
        description='Voicing distinction lost on stops'
    )

    # /ən/ > /a/
    word.sub('ən', 'a', description='/ən/ > /a/')
    # /əl/ > /l̩/
    word.multisub(
        patterns=[rf'(?<=[{vowels}̯ː])əl$', 'əl$'],
        repls=['l', 'l̩'],
        description='/əl/ > /l̩~l/'
    )
    
    # /u/ > /o/ before nasals
    word.sub('u(?=[mnŋ])', 'o', description='/u/ > /o/ before nasals')
    # /i/ > /e/ before nasals
    word.sub('i(?=[mnŋ])', 'e', description='/i/ > /e/ before nasals')

    # Stressed short vowels lengthen in open syllables (New High German)
    word.sub_syl(
        rf'(ˈ[{vowels}])(?=$)',
        r'\1ː',
        exception=[r'(ː([ʦŋ]|.̥?͡))'],
        syl_type='OPEN',
        description='Stressed short vowels lengthen in open syllables'
    )

    # /n/ lost in syllable coda with compensatory lengthening
    word.sub(rf'([{vowels}])ː?n$', r'\1ː', description='/n/ lost in syllable coda with compensatory lengthening')
    word.sub_syl(rf'([{vowels}])ː?n(?=s)', r'\1ː', use_context=True, description='/n/ lost in syllable coda with compensatory lengthening')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # /n/ > /m/ before labials
    word.sub('n(?=[fvpb])', 'm', description='/n/ > /m/ before labials')

    # /x/ > /ç/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'x(?!ˈ?[ɑoɔuʊ])'],
        repls=['ç'], 
        exception=[r'[aɑɒɐoɔuʊ](ə̯|ɐ̯)?[ː̯]*ç'],
        description='/x/ > /ç/ except adjacent to back vowels')

    # /ə/ epenthesis between glide and /r/
    word.sub('̯r', '̯ər', description='/ə/ epenthesis between glide and /r/')
    # /r/ > /ʁ/
    word.sub('r', 'ʁ')
    # /əʁ/ > /ʌ/
    word.sub('ə[ʀrʁ]$', 'ʌ', description='/əʁ/ > /ʌ/')
    # /iə̯ʌ/ > /iə̯/
    word.sub('iə̯ʌ', 'iə̯')
    # Post-vocalic /ʁ/ > /ʕ/
    word.transform(GermanRVocalization, target='ʕ', description='Post-vocalic /ʁ/ > /ʕ/')
    # /iʕ/ > /ʌ/
    word.sub('iʕ', 'ʌ')

    return word

def toAlsatian(word, pos='', **kwargs):
    word.set_stage('Alsatian')
    
    # Initial /t/ > /d/ except before /r/
    word.sub('^t(?!r)', 'd', description='Initial /t/ > /d/ except before /r/')

    # Voicing distinction lost on stops; all become voiceless
    word.multisub(
        patterns=['b̥?', 'd̥?', 'ɡ̊?'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='Voicing distinction lost on stops; all become voiceless'
    )

    # Loss of /-n/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub('n$', '', description='Loss of /-n/ on verbal infinitives')

    # /ɛi̯, ei̯/ > /ai̯/
    word.sub('[ɛe]i̯', 'ai̯')

    # /ɛ/ > /æ/
    word.sub('ɛ', 'æ')

    # /ɒː/ > /oː/
    word.sub('ɒː', 'oː')
    
    # /y/ unrounds to /i/
    word.sub('y', 'i', description='/y/ unrounds to /i/')

    # /uː, uə̯/ > /yː, yə̯/
    word.sub('uː', 'yː')
    word.sub('uə̯', 'yə̯')
    
    # /VxC/ > /VːxC/
    word.sub(rf'([{vowels}])(?=x(?!x)[{consonants}])', r'\1ː', description='/VxC/ > /VːxC/')
    
    # /x/ > /ç/ > /ʃ/ after front vowels
    word.set_rule(patterns=[r'([iyæe](ə?̯)?)x'], repls=[r'\1ʃ'], description='/x/ > /ç/ > /ʃ/ after front vowels')
    # /ɡ̊/ > /j/ after front vowels
    word.set_rule(patterns=[r'([iyæe](ə?̯)?)ɡ̊(?!$)'], repls=[r'\1j'], description='/ɡ̊/ > /j/ after front vowels')
    # Final /ɡ̊/ > ∅ after (unstressed) front vowels
    word.set_rule(patterns=[r'((?<!ˈ)[iyæe](ə?̯)?)ɡ̊$'], repls=[r'\1'], exception=['ˈ..̯$'], description='Final /ɡ̊/ > ∅ after (unstressed) front vowels')

    # /ŋɡ̊/ > /ŋ/
    word.sub('ŋɡ̊', 'ŋ')

    # Intervocalic /b̥, ɡ̊/ > /ʋ/
    word.sub(rf'([{vowels}][ː̯̃]*)(b̥|ɡ̊)(?=ˈ?[{vowels}])', r'\1ʋ', description='Intervocalic /b̥, ɡ̊/ > /ʋ/')

    # /yə̯/ > /ʊː/
    word.sub('yə̯', 'ʊː')

    # /au̯/ > /ʊː/ before /m/
    word.sub('au̯(?=m)', 'ʊː', description='/au̯/ > /ʊː/ before /m/')
    # /au̯/ > /ɔːi̯/ elsewhere
    word.sub('au̯ʋ?', 'ɔːi̯')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants) + ['b̥', 'd̥', 'ɡ̊'], description='Loss of gemination')

    # /r/ > /ʁ/
    word.sub('r', 'ʁ')
    
    # Final /əl/ > syllabic /l/
    word.sub('əl$', 'l̩', description='Final /əl/ > syllabic /l/')

    return word

def toSwissGerman(word, pos='', **kwargs):
    word.set_stage('Swiss German')
    
    # Unstressed /ɑ/ reduces to schwa
    word.sub('(?<!ˈ)ɑ(?!ː)', 'ə', description='Unstressed /ɑ/ reduces to schwa')
    # Final /ə/ lost except after velars
    word.sub('ə$', '', exception=['[kɡŋχx]̊?$'], description='Final /ə/ lost except after velars')

    # /øy̯/ > /øi̯/
    word.sub('øy̯', 'øi̯')
    
    # # /yː/ shortened in closed syllables ending in two consonants
    # word.sub_syl(rf'yː(?=[{consonants}][{consonants}])',
    #              'y',
    #              syl_type='CLOSED',
    #              description='/yː/ shortened in closed syllables ending in two consonants'
    # )

    # Short /e, i/ and /iə̯/. round to /ø, y, yː/ adjacent to labials (and velars?)
    # /iə̯/ > /yə̯/ > /yː/
    word.multisub(
        patterns=[r'((?<!p͡)[ʋvf][lr]?ˈ?)[eɛ](?!ː|[rnŋ]|i̯)',
                  r'((?<!p͡)[ʋvf][lr]?ˈ?)i(?!ː|[rnŋ]|i̯)',
                  r'((?<!p͡)[ʋvf][lr]?ˈ?)iə̯(?=[wʋvfmɡ]|$)',
                  ],
        repls=[r'\1ø', r'\1y', r'\1yə̯'],
        description='Short /e, i/ and /iə̯/ round to /ø, y, yə̯/ adjacent to labials'
    )
    # /yə̯/ > /yː/ in certain contexts (labials, /r/, /g/, word finally?)
    word.sub('yə̯(?=[wʋvfmɡr]|$)', 'yː', description='/yə̯/ > /yː/')

    # Initial /k͡x/ > /x/
    word.sub('^k͡x', 'x', description='Initial /k͡x/ > /x/')

    # /x/ > /χ/
    word.sub('x', 'χ', description='/x/ > /χ/')
    
    # /nd̥/ in coda > /ŋɡ̊/
    word.sub('nd̥$', 'ŋ', exception=['[iy]ː?ŋ'], description='/nd̥/ in coda > /ŋ/')

    # /ns/ in coda > /s/ with compensatory lengthening
    # in some dialects vowel also becomes nasalized
    word.multisub(
        patterns=['(?<=ə)ns', 'ː?ns'],
        repls=['s', 'ːs'],
        syl_type='CLOSED',
        description='/ns/ in coda > /s/ with compensatory lengthening'
    )

    # Swiss German lenis-fortis rules:
    # Fricatives
    # - Initial fricatives are voiceless lenes [v̥, z̥, ʒ̊, ɣ̊], unless followed by a fortis consonant
    # - Medial and final fricatives may be either lenis [v̥, z̥, ʒ̊, ɣ̊] or fortis [f, s, ʃ, χ]
    # - Fortis fricatives correspond to former geminates (or pre-fortis plosives), else lenes 
    
    # Plosives
    # - Former geminates are fortis [p, t, k]
    # - Former voiceless plosives are fortis [p, t, k]
    # - Former voiced plosives are voiceless lenes [b̥, d̥, ɡ̊]
    # - Intervocalically fortis plosives surface as geminates, else singleton voiceless
    word.multisub(
        patterns=[
            '^f', '^s', '^ʃ(?![ptk])', '^χ', 
            '(?<![fp͡])f(?!f)', '(?<![sχ])s(?![sptk])', '(?<!ʃ)ʃ(?![ʃptk])', '(?<![kχ͡])χ(?![χsptk])',
            'ff','ss', 'ʃʃ', 'χχ',
            #r'([^psʃ])p(?!(p|͡f|$))', r'([^tsʃ])t(?!t|$)', r'([^ksʃ])k(?!k|͡χ|$)',
            'nt',
            'pp', 'tt', 'kk',
            ],
        repls=[
            'v̥', 'z̥', 'ʒ̊', 'ɣ̊',
            'v̥', 'z̥', 'ʒ̊', 'ɣ̊',
            'f', 's', 'ʃ', 'χ',
            #r'\1b̥', r'\1d̥', r'\1ɡ̊',
            'nd̥',
            'p', 't', 'k',
            ],
        description='Swiss German fortis/lenis realignment'
    )
    # Loss of geminated nasals
    word.sub(r'([mn])\1', r'\1', description='Loss of geminated nasals')

    # /e, ei̯/ > /æ(ː), æi̯/
    word.sub('e(i̯|j+)', 'æi̯', description='/ei̯/ > /æi̯/')
    word.sub_syl('e(?![ː̯])', 'ɛ', syl_type='CLOSED', description='/e/ > /ɛ/ in closed syllables')
    word.sub('ɛ', 'æ')

    # Low vowels lengthened in monosyllabic words ending in a lenis consonant (again)
    word.sub_nsyl(r'([ɑɒaæ])(?=[bdɡzl][̥̊]?$)', r'\1ː', n_syl=1, op='=', description='Low vowels lengthened in monosyllabic words ending in a lenis consonant')

    # Loss of other geminated sonorants
    word.sub(r'([lr])\1', r'\1', description='Loss of remaining geminated sonorants')

    # /oː/ > /ɒː/ before /r, l/
    word.sub('oː(?=[rl])', 'ɒː', description='/oː/ > /ɒː/ before /r, l/')
    
    # Loss of final /-n/ in unstressed syllable
    if 'VERB' in word.pos:
        word.sub('n$', '', 'Loss of final /-n/ on verbal infinitives')
    else:
        word.sub(r'(ə|i̯)n$', r'\1', description='Loss of final /-n/')

    return word


SwissGerman = Lect(
    name = "Swiss German",
    ancestor = EarlyNewHighGerman,
    innovations = [toAlemannic, toSwissGerman],
    regions = [Switzerland]
)

Alsatian = Lect(
    name = "Alsatian",
    ancestor = EarlyNewHighGerman,
    innovations = [toAlemannic, toAlsatian],
    regions = [Alsace]
)

Swabian = Lect(
    name = "Swabian",
    ancestor = EarlyNewHighGerman,
    innovations = [toAlemannic, toSwabian],
    regions = [Swabia]
)

Bavarian = Lect(
    name = "Bavarian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toBavarian],
    regions = [Bavaria]
)

Viennese = Dialect(
    Bavarian,
    name = "Viennese",
    regions = [Austria]
)
