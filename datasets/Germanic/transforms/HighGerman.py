from collections import defaultdict
import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, fricatives, liquids, nasals
from phonUtils.phonTransforms import finalDevoicing, regressiveVoicingAssimilation, degeminate, devoice_dict
from histphon.reconstruction import Lect
from histphon.constants import vowels, consonants, obstruents
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import ProtoWestGermanic
from datasets.Germanic.transforms.regions import UpperGermany, Swabia, Switzerland, Bavaria, CentralGermany, SouthRhine, Pennsylvania, CentralRhine, NorthRhine, WestCentralGermany, EastCentralGermany, Poland

def GermanRVocalization(word, target='ɐ'):
    word = re.sub(fr'ə[rʁʀɾ](?!ˈ?[{vowels}])', target, word)
    word = re.sub(rf'([{vowels}][ː̯]?)[rʁʀɾ](?!ˈ?[{vowels}])', rf'\1{target}', word)
    return word

def toOldHighGerman(word, pos='', **kwargs):
    word.set_stage('Old High German', add_regions=word.regions)

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # /a/ inserted to break up illegal clusters
    word.sub(r'([pbtdkɡmnŋ])(?!\1)([rlnm])$', r'\1ɑ\2', description='/ɑ/ inserted to break up illegal clusters')
    # Metathesis
    word.sub(r'(?<![lr])([lr])([uoɔ])$', r'\2\1', description='Liquid metathesis')
    # Stressed /i/ lowers to /e/ when /o, ɔ/ follow in next syllable
    word.sub(rf'ˈi(?=ː?[^ː{vowels}]+[oɔ])', 'ˈe', description='Stressed /i/ lowers to /e/ when /o, ɔ/ follow in next syllable', uncertain=True)

    # /eu̯/ > /io̯/ when not umlauted
    word.sub('e(u̯|w+)[oɔ]?', 'io̯', description='/eu̯~ew/ > /io̯/')

    # Proto-Germanic /e/ > /ɛ/
    word.sub('e(?!u̯|w)', 'ɛ', description='/e/ > /ɛ/')

    # /ɔ/ lengthens in open syllables (needed for DE fühlen; other vowels?)
    word.sub_syl('ɔ(?!ː)', 'ɔː', syl_type='OPEN', description='/ɔ/ lengthens in open syllables', uncertain=True)

    # Stressed /ɔː/ > /uo̯/
    word.sub('ˈɔː', 'ˈuo̯', description='Stressed /ɔː/ > /uo̯/')

    # Stressed /uː/ > /uo̯/ after velars (e.g. DE Kuh vs. Sau)
    word.sub('(?<=[kɡ])ˈuː', 'ˈuo̯', description='Stressed /uː/ > /uo̯/ after velars', uncertain=True)

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{consonants}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # /kʷ, ɡʷ/ merged with /k, ɡ/
    word.sub(r'(?<=[kɡ])ʷ', '', description='/kʷ, ɡʷ/ merged with /k, ɡ/')

    # Allophonic aspiration of voiceless stops before stressed syllables
    # except in North Rhine and East Central German (except Standard German)
    if not word.in_region(CentralGermany):
        word.transform(GermanicAspiration, exception=['ʰr'], description='Allophonic aspiration of voiceless stops before stressed syllables')
    elif word.in_region(UpperGermany):
        word.transform(GermanicAspiration, exception=['ʰr'], description='Allophonic aspiration of voiceless stops before stressed syllables')

    # High German consonant shift: Phase 1
    # /p/, /t/ and /k/ in intervocalic and word-final position became geminated fricatives
    # except in word-final position where they were shortened and merged with the existing single consonants
    word.multisub(
        patterns=[
        rf'([{vowels}][̯ː])pʰ?(?=ˈ?[{vowels}])',
        rf'([{vowels}])pʰ?(?=ˈ?[{vowels}])',
        rf'([{vowels}]̯?ː?)pʰ?(?=$)',
        rf'([{vowels}][̯ː])tʰ?(?=ˈ?[{vowels}])',
        rf'([{vowels}])tʰ?(?=ˈ?[{vowels}])',
        rf'([{vowels}]̯?ː?)tʰ?(?=$)',
        rf'([{vowels}][̯ː])kʰ?(?=j?ˈ?[{vowels}])',
        rf'([{vowels}])kʰ?(?=j?ˈ?[{vowels}])',
        rf'([{vowels}]̯?ː?)kʰ?(?=$)'],
        repls=[r'\1f', r'\1ff', r'\1f',
               r'\1s̻', r'\1s̻s̻', r'\1s̻',
               r'\1x', r'\1xx', r'\1x'
               ],
        description='High German consonant shift: /p, t, k/ > /(f)f, (s̻)s̻, (x)x/'
    )

    # Loss of /-i, -u/ suffix (seemingly only after coronals/dentals?)
    # not when plural suffix
    if not re.search('PL', word.pos):
        word.sub(rf'([{vowels}].*[tdθð])[ui]$', r'\1', description='Loss of /-u, -i/ suffixes')

    # /hh(j)/ > /x/
    word.sub('hhj?', 'xx', description='/hh(j)/ > /xx/')

    # Long mid vowels diphthongize: /eː, oː~ɔː/ > /ie̯, uo̯/
    word.multisub(
        patterns=['ˈeː', 'ˈ[oɔ]ː'],
        repls=['ˈie̯', 'ˈuo̯'],
        description='Stressed long mid vowels diphthongize: /eː, oː~ɔː/ > /ie̯, uo̯/',
    )

    # /ɑi̯, ɑu̯/ > /eː, oː/ before /r/, /h/, /w/ and word-finally (and also before dentals for ɑu̯ > oː)
    # /ɑi̯, ɑu̯/ > /ei̯, ou̯/ elsewhere
    word.multisub(
        patterns=['ɑi̯w', 'ɑi̯(?=[rh])', 'ɑi̯', 'ɑu̯(?=[rhwθðtdsn]|$)', 'ɑ(u̯|w)'],
        repls=['eː', 'eː', 'ei̯', 'oː', 'ou̯'],
        description='/ɑi̯(w), ɑu̯/ > /ei̯~eː, ou̯~oː/')

    # High German umlaut: /ɑ, o, u, ɑu̯/ > [e, ø, y, øy̯] when /i~j/ follow in the next syllable
    # /eu̯/ merges with /iu̯/ under i-umlaut and u-umlaut
    word.set_rule(
        patterns=[rf'ɑ(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  rf'[ɔo](?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  rf'u(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  rf'(eu̯|io̯)(?=[{consonants}̻]*([iu](?!.?̯)|j))',
                  rf'(uo̯)(?=[{consonants}̻]*([iu](?!.?̯)|j))',
                  rf'(ou̯)(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  ],
        repls=['e', 'ø', 'y', 'iu̯', 'yə̯', 'øy̯'],
        id='High German umlaut',
        description='High German umlaut: /ɑ, o, u, uo̯, ou̯/ > /e, ø, y, yə̯, øy̯/ when /i/ or /j/ follow in the next syllable'
    )

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    # Verbal /-jɑn/ suffix (infinitive, plural conjugations) reduces to /-ɑn/
    if word.pos in 'VERB':
        word.sub('jɑn$', 'ɑn', description='Verbal /-jɑn/ suffix reduces to /-ɑn/')

    # Final short /ɔ/ becomes /ɑ/
    word.sub('ɔ$', 'ɑ', description='Final short /ɔ/ becomes /ɑ/')

    # High German consonant shift: Phase 2 (by 8th century)
    # /p/ > /pf/ does not occur in Central German
    if word.in_region(CentralGermany) and not word.in_region(UpperGermany):
        word.multisub(
            patterns=['ttʰ?', '^tʰ?', '(?<=[lrmnŋ])tʰ?'],
            repls=['ʦ', 'ʦ', 'ʦ'],
            exception=['ʦr'],
            description='High German consonant shift: /t/ > /ʦ/ when word-initial, geminate, or post-sonorant'
        )
        if word.in_region(EastCentralGermany):
            word.multisub(
                patterns=[r'(^|[lrmnŋ])pʰ?', '(?<!p)pʰ?$'],
                repls=[r'\1p͡f', 'p͡f'],
                description='High German consonant shift: /p/ > /p͡f/ when word-initial or post-sonorant'
            )
        elif word.in_region(SouthRhine):
            word.multisub(
                patterns=[r'([lrmnŋ])pʰ?', '(?<!p)pʰ?$'],
                repls=[r'\1p͡f', 'p͡f'],
                description='High German consonant shift: /p/ > /p͡f/ when post-sonorant'
            )
    else:
        word.multisub(
            patterns=['ppʰ?', '^pʰ?', '(?<=[lrmnŋ])pʰ?', 'ttʰ?', '^tʰ?', '(?<=[lrmnŋ])tʰ?'],
            repls=['p͡f', 'p͡f', 'p͡f', 'ʦ', 'ʦ', 'ʦ'],
            exception=['(ʦ|p͡f)r'],
            description='(Upper) High German consonant shift: /p, t/ > /p͡f, ʦ/ when word-initial, geminate, or post-sonorant'
        )
    if word.in_region(Switzerland):
        word.multisub(
            patterns=['kkʰ?', '^kʰ?', '(?<=[lrmnŋ])kʰ?'],
            repls=['k͡x', 'k͡x', 'k͡x'],
            description='Upper High consonant shift: /k/ > /k͡x/ when word-initial, geminate, or post-sonorant'
        )

    # North Central German: geminate /ɣɣ/ > /ɡɡ/
    if word.in_region(NorthRhine):
        word.sub('ɣɣ', 'ɡɡ', description='/ɣɣ/ > /ɡɡ/')
        word.sub('β', 'v')
    if word.in_region(SouthRhine): # /β/ > /v/ medially
        word.sub(rf'β(?=ˈ?[{vowels}])', 'v')
    # /β, ɣ/ > /b, ɡ/ in all positions
    if not word.in_region(NorthRhine):
        word.multisub(patterns=['ɣ', 'β'], repls=['ɡ', 'b'], description='/β, ɣ/ > /b, ɡ/ in all positions')

    # /gg/ > /g/ in verbal infinitives by analogy with third person singular form
    # /liggen/ > /ligen/
    if not word.in_region(Switzerland):
        if word.pos == 'VERB':
            word.sub('ɡɡ(?=.n$)', 'ɡ', description='/gg/ > /g/ in verbal infinitives by analogy with third person singular form')

    # High German consonant shift: Phase 3 (~8-9th century)
    # Not in Central German
    if not word.in_region(WestCentralGermany):
        word.multisub(
            patterns=[fr'([{vowels}])d+(?!d?l|$)', 'd(?!l)'], # blocked if followed by /l/
            repls=[r'\1tt', 't'],
            description='High German consonant shift: /d/ > /t(t)/'
        )
    # Geminates /bb, ɡɡ/ > /pp, kk/
    word.multisub(
        patterns=['bb', 'ɡɡ'],
        repls=['pp', 'kk'],
        description='High German consonant shift: /bb, ɡɡ/ > /pp, kk/')


    # /β/ > /b/ intervocalically and after /l/
    word.sub(f'([{vowels}l]ː̯?)β', r'\1b', description='/β/ > /b/ intervocalically and after /l/')

    # /θ/ > /d/
    word.sub('θ', 'd')

    # Initial /w, h/ are dropped before another consonant
    word.sub(rf'^[wh](?=[{consonants}])', '', description='Initial /w, h/ are dropped before another consonant')

    # Except in Central Franconian (Ripuarian/Luxembourgish), /e/ > /i/ before /lC/
    if not word.in_region(NorthRhine):
        word.sub_syl(fr'ɛ(?=l[{consonants}])', 'i', syl_type='CLOSED', description='/e/ > /i/ before tautosyllabic /lC/', uncertain=True)
    
    # Unstressed long vowels are shortened
    word.sub(rf'(?<!ˈ)([{vowels}])ː(?!(.̯)|[̯̃])', r'\1', description='Unstressed long vowels are shortened')
    # Short /ɔ/ merged with /o/
    word.sub('ɔ(?!ː)', 'o', description='Short /ɔ/ merged with /o/')

    return word

def toMiddleHighGerman(word, pos='', **kwargs):
    word.set_stage('Middle High German')

    # /sk/ > /ʃʃ/ in all positions
    word.multisub(
        patterns=['ski?j?', '^ʃʃ'],
        repls=['ʃʃ', 'ʃ'],
        description='/sk/ > /ʃʃ/'
    )

    # /s/ > /ʃ/ before another consonant (not before another /s/)
    if word.in_region(WestCentralGermany, UpperGermany) and not word.in_region(EastCentralGermany):
        word.sub(rf's(?=[{consonants}])', 'ʃ', exception=['ʃs'], description='/s/ > /ʃ/ before another consonant')
    else: # Standard German: only in syllable onset
        word.sub_syl(rf'^s(?=[{consonants}])', 'ʃ', exception=['ʃs'], syl_type='ALL', description='/s/ > /ʃ/ before another consonant in syllable onset')

    # /io/ > /iu̯/
    word.sub(r'i(ː)?o(?!̯)', r'i\1u̯', description='/io/ > /iu̯/')

    # /iu̯/ > /yː/
    word.sub('iː?u̯u?j?', 'yː', description='/iu̯/ > /yː/')

    # /niŋɡ/ suffix > /niɡ/
    if not word.in_region(NorthRhine):
        word.sub(r'niŋɡ(̊)?$', r'niɡ\1', description='/niŋɡ/ suffix > /niɡ/')

    # Unstressed vowels reduce to /ə/
    if not word.in_region(WestCentralGermany, Bavaria):
        word.multisub(
            patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.̯)|[̯̃])', 'ə+', 'ːə'],
            repls=[r'ə', 'ə', 'ː'],
            exception=['ləx+$'], # -lich/-lig suffix does not reduce (better explanation?)
            description='Unstressed vowels reduce to schwa')
    elif word.in_region(Bavaria): # except <a>
        vowels_to_reduce = vowels.replace('ɑ', '')
        word.multisub(
            patterns=[rf'(?<!ˈ)[{vowels_to_reduce}]ː?(?!(.̯)|[̯̃])', 'ə+', 'ːə'],
            repls=[r'ə', 'ə', 'ː'],
            exception=['ləx+$'], # -lich/-lig suffix does not reduce (better explanation?)
            description='Unstressed vowels except <a> reduce to schwa')
    else:
        word.multisub(
            patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.̯)|[̯̃])', 'ə+', 'ːə'],
            repls=[r'ə', 'ə', 'ː'],
            description='Unstressed vowels reduce to schwa')

    # /uo̯, io̯/ > /uə̯, iə̯/
    word.multisub(
        patterns=['uo̯', 'io̯'],
        repls=['uə̯', 'iə̯'],
        description='/uo̯, io̯/ reduced to /uə̯, iə̯/'
    )

    # Word-final /ə/ drops after /r/
    word.sub('rə$', 'r', description='Word-final /ə/ drops after /r/')

    # /ŋɡ/ > /ŋ/ within syllables
    #word.sub_syl('ŋ[ɡk]$', 'ŋ', syl_type='ALL', description='/ŋɡ/ > /ŋ/')

    # Final devoicing (not in Upper German nor in East Central German, except Standard German)
    devoice_map = defaultdict(lambda x: x+'̥')
    devoice_map['ɡ'] = 'ɡ̊'
    devoice_map['ɣ'] = 'ɣ̊'
    if not word.in_region(UpperGermany) or (word.in_region(UpperGermany) and word.in_region(EastCentralGermany)):
        word.set_rule(
            func=finalDevoicing,
            phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ɣ'],
            devoice_dict=devoice_map,
            id='final obstruent devoicing',
            description='Allophonic final obstruent devoicing')

    word.set_rule(
        func=regressiveVoicingAssimilation,
        devoice_dict=devoice_map,
        to_voiced=False,
        id='regressive voicing assimilation',
        description='Regressive voicing assimilation'
    )

    # /nt/ revoices to /nd/
    word.sub(fr'([{vowels}][ː̯]*)([nm])t', r'\1\2d',
             exception=['^ˈ?und[eə]r$'], # not <unter> 'UNDER'
             description='/nt/ revoices to /nd/')
    # Sporadic revoicing of /lt/ > /ld/
    word.add_irregularity(
            etymons=['skˈelduz'],
            patterns=['lt'],
            repls=['ld'],
            description='Sporadic revoicing of /lt/ > /ld/'
        )
    return word

def toEarlyNewHighGerman(word, pos='', **kwargs):
    word.set_stage('Early New High German')
    word.end_rule('High German umlaut')
    # /ə/ > /i/ adjacent to palatals/velars
    word.set_rule(patterns=[r'ə(?=[kɡŋç]̊?$)'], repls=['i'], description='/ə/ > /i/ adjacent to velars', uncertain=True)
    # /ə/ elided between licit consonants
    word.sub(rf'([{vowels}][̯ː]*[ptkbdɡmnŋlr]+)ə([{plosives}{fricatives}l])',
             r'\1\2',
             exception=[r'n[kɡ]',
                        rf'[ptkbdɡ][lr][{plosives}{fricatives}l]'
                        ],
             description='Schwa elided between licit consonants')

    # Syllabification of nasals and /l/
    word.sub(rf'([^{vowels}ː̯mnŋlʀr][̯ː]*)([lmnŋ])(?=[^ˈ{vowels}]|$)', r'\1\2̩', description='Syllabification of nasals and /l/')

    # /i, e, ɛ/ round to /y, ø, œ/ when surrounded by labials within a syllable
    # (not /m/ seemingly, so far)
    if not word.in_region(WestCentralGermany):
        word.multisub(
            patterns=[
                r'(?<=[pbfvw])(ˈ)?i(?=[lnm]?[pbfvw])',
                r'(?<=[pbfvw])(ˈ)?[eɛ](?=[lnm]?[pbfvw])'
                ],
            repls=[r'\1y', r'\1ø'],
            syl_type='ALL',
            description='/i, e~ɛ/ round to /y, ø/ when surrounded by labials within a syllable'
        )

    # /m/ > /n/ in syllable coda before another consonant
    word.sub_syl(rf'([{vowels}ˌ].*)m(?!$|[bp])', r'\1n', syl_type='CLOSED', description='/m/ > /n/ in syllable coda before another consonant')

    # Exception: DE schlagen
    # /ɡ/ instead of /h/ in infinitive and present tense forms due to analogy with past tense forms
    if not word.in_region(WestCentralGermany, Switzerland):
        word.add_irregularity(
            etymons=['slˈɑxɑnɑ̃'],
            patterns=['h'],
            repls=['ɡ'],
            description='/ɡ/ > /h/ in infinitive and present tense forms due to analogy with past tense forms'
        )

    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{vowels}])ː?h', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')

    # /e/ lowers to /ɛ/ before /r/ in closed syllables
    #word.sub_syl(r'e(ː?)r', r'ɛ\1r', syl_type='CLOSED', description='/e/ lowers to /ɛ/ before /r/ in closed syllables')

    # Stressed vowels lengthen if followed by only a single consonant (other than nasals)
    # affricates count like two consonants
    if word.in_region(EastCentralGermany) and not word.in_region(UpperGermany):  # Yiddish but not Standard German
        # only /ɑ/ lengthens
        word.sub_syl(rf'(ˈɑ)(?!.̯)(?=([{consonants}][̥̊ʰʲː̻]*)?([{consonants}̻]̩)?($|[{vowels}]))',
                r'\1ː',
                exception=[r'(ː([ʦŋ]|.͡))'],
                syl_type='ALL',
                use_context=True,
                description='Stressed short vowels lengthen in open syllables or when followed by a single consonant')
    elif word.in_region(EastCentralGermany, SouthRhine) \
        or (word.in_region(UpperGermany) and not word.in_region(Bavaria, Swabia, Switzerland)):
        # High Franconian (Standard German + East Franconian) + Rhine Franconian 
        # word.sub_syl(rf'(ˈ[{vowels}])(?!.̯)(?=([{consonants}][̥̊ʰʲː]*)?([{consonants}]̩)?($|[{vowels}]))',
        #         r'\1ː',
        #         exception=[r'(ː([ʦŋ]|.͡))'],
        #         syl_type='ALL',
        #         use_context=True,
        #         description='Stressed short vowels lengthen in open syllables or when followed by a single consonant')
        word.sub_syl(
            rf'(ˈ[{vowels}])(?=$)',
            r'\1ː',
            exception=[r'(ː([ʦŋ]|.͡))'],
            syl_type='OPEN',
            description='Stressed short vowels lengthen in open syllables'
        )
        # Vowels lengthened in monosyllabic words ending in a lenis consonant
        word.sub_nsyl(rf'([{vowels}])(?=[bdɡvzmnlr][̥̊]?$)', r'\1ː', n_syl=1, op='=', description='Vowels lengthened in monosyllabic words ending in a lenis consonant')

    # /ou̯/ > /au̯/
    word.sub('ou̯', 'au̯')

    if (not word.in_region(UpperGermany) and not word.in_region(SouthRhine)) \
        or word.in_region(EastCentralGermany):
        # Initial and intervocalic /s/ > /z/
        word.sub(rf'(^|[{vowels}][ː̯]?)s(?=ˈ?[{vowels}])', r'\1z', description='Initial and intervocalic /s/ > /z/')
    
    # /s̻/ merged with /s/
    word.sub('s̻', 's', description='/s̻/ merged with /s/')
    
    # Upper German
    if word.in_region(UpperGermany) and not word.in_region(EastCentralGermany):
        word.set_stage('Upper German')

        word.sub('w', 'ʋ')

        word.sub('ao̯', 'ou̯')

        # /ɑː, ɑ/ > /ɔː, ɒ/
        if word.in_region(Bavaria, Swabia):
            word.sub('ɑː', 'ɔː')
            word.sub('uː', 'au̯')
        if not word.in_region(Swabia):
            word.sub('[ɔɑ]ː', 'oː')
            word.sub('ˈɑ', 'ˈɒ')

        # Loss of voicing distinction on stops and fricatives
        word.multisub(
            patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])', 'v'],
            repls=['b̥', 'd̥', 'ɡ̊', 'f'],
            description='Loss of voicing distinction on stops'
        )

    return word

def toNewHighGerman(word, pos='', **kwargs):
    word.set_stage('New High German')

    # /mb/ simplifies to /mm/
    word.sub('mb̥?', 'mm', description='/mb/ simplifies to /mm/')

    # Loss of gemination
    word.sub(rf'([{consonants}][̥̊]*)\1', r'\1', description='Loss of gemination')

    if word.in_region(WestCentralGermany):
        # /ei̯/ > /eː/
        word.sub('ei̯', 'eː', description='/ei̯/ > /eː/')

    # /r/ > /ʀ/ (unsure of when, perhaps an areal feature affecting German, Yiddish, Luxembourgish but not Swiss German or Wymysorys)
    if word.in_region(EastCentralGermany) and not word.in_region(Poland):
        word.sub('r', 'ʀ')
    # /w/ > /ʋ/
    word.sub('w', 'ʋ')

    # Word-final /ɪɡ/ [ɪk] > /ɪç/
    word.sub(r'(?<=[iɪ])[ɡk]$', 'ç', description='Word-final /iɡ/ [ik] > /iç/')

    # /t/ > /ʦ/ before /v~ʋ/
    word.sub('tʰ?(?=[vʋ])', 'ʦ', description='/t/ > /ʦ/ before /ʋ/', uncertain=True)

    # Unstressed /e/ reduces to /ə/
    word.sub('(?<!ˈ)e', 'ə', description='Unstressed /e/ reduces to /ə/')

    # Loss of /-ə/ suffix on adjectives
    if word.pos == 'ADJ':
        word.sub('ə$', '', description='Loss of /-ə/ suffix on adjectives')

    return word

def toHighFranconian(word, pos='', **kwargs):
    word.set_stage("High Franconian")

    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # /lp͡f/ simplifies to /lf/
    word.sub('lp͡f', 'lf', description='/lp͡f/ simplifies to /lf/')

    # Short vowels lower/laxen
    word.set_rule(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'ø(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ', 'œ'],
        id='Germanic short vowel laxening',
        description='Short high and mid vowels laxen and/or lower'
    )

    # /au̯/ > /aʊ̯/
    word.sub('au̯', 'aʊ̯')

    # /x/ > /ç/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'(x|ɣ̊)(?!ˈ?[aɑoɔuʊ])'],
        repls=['ç'], 
        exception=[r'[aɑɒoɔuʊ](ə̯)?[ː̯]*ç'],
        description='/x/ > /ç/ except adjacent to back vowels')

    return word
    

def toEastFranconian(word, pos='', **kwargs):
    word.set_stage("East Franconian")

    # Loss of final schwa after vowels, fricatives, and all coronal obstruents except /n/
    word.set_rule(
        patterns=[fr'([tdszʃfvxɣ{vowels}][̥̊ː]*)ə$'],
        repls=[r'\1'],
        description='Loss of final schwa after vowels, fricatives and coronal obstruents'
    )

    # /ʋ/ > /v/ [unsure of exact articulation of <w> in East Franconian]
    word.sub('ʋ', 'v', uncertain=True)

    # /aʊ̯, ei̯/ > /aː/
    word.sub("aʊ̯|ei̯", "aː", description="/aʊ̯, ei̯/ > /aː/")

    # Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/
    word.multisub(
        patterns=['iː(?![ɡ])', 'yːj?', 'uː'],
        repls=['aɪ̯', 'ɔʏ̯', 'aʊ̯'],
        description='Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/'
    )

    # Middle High German /eː, oː/ > /iː, uː/
    word.multisub(
        patterns=["eː", "oː"],
        repls=["iː", "uː"],
        description="/eː, oː/ raise to /iː, uː/"
    )

    # Monophthongization: /uə̯, iə̯, yə̯/ > /uː, iː, yː/
    word.multisub(
        patterns=['uə̯', 'iə̯', 'yə̯'],
        repls=['uː', 'iː', 'yː'],
        description='Monophthongization: /uə̯, iə̯, yə̯/ > /uː, iː, yː/'
    )

    # /ɒː/ > /oː/
    word.sub('ɒː', 'oː')
    
    # /ʊr/ > /ɔr/
    word.sub('[ʊu]r', 'ɔr', description='/ʊr/ > /ɔr/')
    
    # Entrundung/entlabialisierung: front rounded vowels are unrounded
    word.multisub(
        patterns=['œ', r'ø(ː?)', 'ɔʏ̯', 'ʏ', r'y(ː?)'],
        repls=['ɛ', r'e\1', 'aɪ̯', 'ɪ', r'i\1'],
        description='Entrundung/entlabialisierung: front rounded vowels are unrounded'
    )
    
    # Binnendeutsche Konsonantenschwächung: all plosives become (voiceless) lenes
    word.multisub(
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'k(?![ˈʰ{vowels}])', 'k(?!ʰ)', 'ɡ̊?',
                  rf'([{vowels}][ː̯̃]*)s(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)f(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)x(?=ˈ?[{vowels}])',
                  ],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊', r'\1z̥', r'\1v̥', r'\1ɣ̊'],
        description="Binnendeutsche Konsonantenschwächung: obstruents undergo lenition"
    )
    
    # Intervocalic /b̥/ > /β/
    word.sub(rf'([{vowels}][ː̯̃]*)b̥?(?=ˈ?[{vowels}])', r'\1β', description='Intervocalic /b̥/ > /β/')
    # Postvocalic /ɡ̊/ > /ɣ/
    word.sub(fr'([{vowels}]ː?[rl]?)ɡ(̊)?(?!ɡ)', r'\1ɣ\2', description='Postvocalic /ɡ/ > /ɣ/')
    # Final /ç/ is dropped after /i/
    word.sub('(?<=[ɪi])ç$', '', description='Final /ç/ is dropped after /i, ɪ/')

    # (copied from Bavarian)
    # /ə/ dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([{oral_obstruents}][̥̊]?)ə([{plosives.union(nasals).union({"l"})}])', r'\1\2̩',
             description='/ə/ dropped between an oral obstruent and a sonorant')

    # Loss of postvocalic final /n/
    word.sub(rf'([{vowels}][ː̯]*)n$', r'\1', description='Loss of postvocalic final /n/')

    # Postvocalic (but not intervocalic) /r/ is vocalized to /ɐ~a/
    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')
    
    # Short front (mid-) high vowels /ɪ, ʏ/ + /ɐ/ > /ɘ/
    word.sub("[ɪʏ]ɐ", "ɘ", description="Short front (mid-) high vowels /ɪ, ʏ/ + /ɐ/ > /ɘ/")

    # /ŋɡ̊/ > /ŋ/
    word.sub('ŋɡ̊', 'ŋ', description='/ŋɡ̊/ > /ŋ/')
    # /ŋn/ > /ŋn̩/
    word.sub('ŋn$', 'ŋn̩', description='/ŋn/ > /ŋn̩/')
    # Final /ɡ̊n, çn/ > /ɡ̊ŋ, çŋ/ > /ŋ/
    word.sub('[ɡxɣç][̥̊]?n̩?$', 'ŋ', description='Final /ɡ̊n, xn, çn/ > /ɡ̊ŋ, xŋ, çŋ/ > /ŋ/') 
    # Final /b̥n/ > /b̥m/ > /m/
    word.sub('(b̥|β)n̩?$', 'm', description='Final /b̥n~βn/ > /b̥m/ > /m/') 
    word.sub(fr'([{obstruents}][̥̊]?)([{nasals.union(liquids)}])$', r'\1\2̩', description='Final sonorant after obstruent becomes syllabic')
    # /nf/ > /mf/
    word.sub('nf', 'mf')
    # /βd̥/ > /d̥/
    word.sub('βd̥', 'd̥')

    # Remaining final schwa merged with /a/ or syllabic /n/
    word.sub('([bpmβvnŋ]̥?)ə$', r'\1a', description='Remaining final schwa merged with /a/ after labials and nasals')
    # /ə/ > /n̩/ elsewhere
    word.multisub(
        patterns=['(?<!̩)ə$', '(?<=̩)ə'],
        repls=['n̩', ''],
        description='Remaining final schwa merged with syllabic /n/ or dropped'
    )
    word.sub('ə$', 'n̩', description='Remaining final schwa merged with syllabic /n/')

    # Intervocalic /d/ > /ɾ/
    word.sub(rf'([{vowels}][ː̯̃]*)d̥?(?=ˈ?[{vowels}])', r'\1ɾ', description='Intervocalic /d/ > /ɾ/')
    
    
    return word

def toStandardGerman(word, pos='', **kwargs):

    word.set_stage('Standard German')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/
    word.multisub(
        patterns=['iː(?![ɡ])', 'yːj?', 'uː'],
        repls=['aɪ̯', 'ɔʏ̯', 'aʊ̯'],
        description='Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/'
    )
    word.multisub(
        patterns=['[eɛ](i̯|j)', 'øy̯'],
        repls=['aɪ̯', 'ɔʏ̯'],
        description='/ei̯~ɛi̯, øy̯/ > /aɪ̯, ɔʏ̯/'
    )

    # Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/
    word.sub(r'(?<=[iyu])ə̯', r'ː', description='Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ŋɡ/ simplified to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplified to /ŋ/')

    # /ʋ/ > /v/
    word.sub('ʋ', 'v')

    # Central and northern dialects: final /ɡ̊/ merged with /ç/
    word.sub('(?<=[iɪyʏeɛøœ])ɡ̊$', 'ç', description='Non-southern German: final /ɡ̊/ merged with /ç/')

    # Monosyllabic feminine nouns add /ə/ suffix (after certain consonants only?)
    if word.pos == 'NOUN_FEM':
        word.sub_nsyl(fr'(?<=[ç])$', 'ə', n_syl=1, op='=', description='Feminine nouns add /ə/ suffix')

    # /ʀ/ > /ʁ/
    word.sub('ʀ', 'ʁ')

    # Postvocalic (but not intervocalic) /r/ is vocalized to /ɐ~a/
    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')

    # /ə/ dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.multisub(
        patterns=[fr'(?<=[{oral_obstruents}])ə(?=[{plosives.union(nasals).union({"l"})}])',
                  fr'(?<=[l])ə([{nasals}])',
                  ],
        repls=['', r'\1̩'],
        exception=['ʁ[tdn]'],
        description='/ə/ dropped between an oral obstruent and any obstruent or /l/')
    word.sub(fr'(?<=[{obstruents}])([{nasals.union(liquids)}])$', r'\1̩', description='Final sonorant after obstruent becomes syllabic')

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

def toEastCentralGerman(word, pos='', **kwargs):
    word.set_stage("East Central German")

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

def toCentralFranconian(word, pos='', **kwargs):
    word.set_stage('Central Franconian')
    
    # /øy̯/ > /øː/
    word.sub('øy̯', 'øː')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    if word.in_region(CentralRhine): # Luxembourgish
        # /ɑː/ > /oː/
        word.sub('ɑː', 'oː')
        # /aʊ̯/ > /aː/ before labials
        word.sub('a[uʊ]̯(?=[mbpfv]|$)', 'aː', description='/au̯/ > /aː/ before labials or word-finally')
        # /ar/ > /aː/ before dental consonants
        word.sub(r'([aɑ])([rʀ])([tdʦszn])', r'\1ː\2', description='/ɑr/ > /ɑː/ before dental consonants')
    else: # North Rhine: Ripuarian
        # /aʊ̯/ > /aː/ before /m/ only
        word.sub('a[uʊ]̯(?=m)', 'aː', description='/au̯/ > /aː/ before labials')
        # /ɑː/ > /oː/
        word.sub('ɑː', 'ɔː')

        # /ar/ > /aː/ before dental consonants
        word.sub(r'([aɑ])[rʀ](?=[tdʦszn])', r'\1ː', description='/ɑr/ > /ɑː/ before dental consonants')

    word.sub('r', 'ʀ')

    # /o/ raises to /u/ before velar fricatives
    word.sub('o(?=[ɣxχɡ])', 'u', description='/o/ raises to /u/ before velar fricatives')

    # Short /u, y/ > /o, œ/
    word.sub('[ʊu](?![^ɣxχɡv]?[ː̯ɣxχv])', 'o', description='Short /u/ > /o/')
    word.sub('[yʏ](?![^rʀɣxχɡv]?[ː̯rʀɣxχv])', 'œ', description='Short /y/ > /œ/')

    # /xs/ > /ss/ > /s/
    word.sub('xs', 's', description='/xs/ > /ss/ > /s/')

    # Intervocalic /ŋɡ/ simplifies to /ŋ/
    word.sub(rf'([{vowels}][ː̯]*)ŋɡ(?=ˈ?[{vowels}])', r'\1ŋ', description='Intervocalic /ŋɡ/ simplifies to /ŋ/')
    
    # /x/ > /ɕ/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'(x|ɣ̊)(?!ˈ?[aɑoɔuʊ])'],
        repls=['ɕ'], 
        exception=[r'[aɑoɔuʊ][ː̯ə]*ɕ'],
        description='/x, ɣ̊/ > /ɕ/ except adjacent to back vowels')
    word.set_rule(
        patterns=[r'ɕ(?=ˈ?[aɑoɔuʊ])', r'([aɑoɔuʊ][ː̯ə]*)ɕ'],
        repls=['x', r'\1x'],
        description='/ɕ/ > /x/ adjacent to back vowels')

    # Schwa inserted between coronal sonorant and final fricative
    word.sub(fr'([rʀlɫn])(?=[fszʃʒxχçɕ]$)', r'\1ə', description='Schwa inserted between coronal sonorant and final fricative')

    # /ɣ/ > /j/ except after back vowels
    #word.end_rule('High German umlaut')
    word.multisub(
        patterns=[r'([^nŋ])[ɣɡ](?!$|̊)', 'j([ln])̩'],
        repls=[r'\1j', r'j\1'],
        exception=[r'[ɑɒɔouʊ][ː̯]*j(?=ˈ?[{vowels}])'],
        description='/ɣ~ɡ/ > /j/'
    )

    # Short /i/ > /e/ except before palatals
    word.sub('[ɪi](?!.?[ː̯ɕjɣ])', 'e', description='Short /i/ > /e/')
    

    return word

def toRipuarian(word, pos='', **kwargs):
    word.set_stage('Ripuarian')

    # /ɣ/ > /j/ in initial position
    word.sub('^ɣ', 'j', description='/ɣ/ > /j/ in initial position')

    # Loss of /-n/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub('n$', '', exception=['[ː̯]ə$'], description='Loss of verbal /-n/ suffix following consonantal stems')
        word.sub('(?<=[ː̯])ən$', 'n',description='Verbal /-en/ suffix > /-n/ following vowel stems')

    # elsewhere /au̯/ > /ɔʊ̯/
    word.sub('a[uʊ]̯', 'ɔʊ̯', description='/au̯/ > /ɔʊ̯/')

    # Word-final /iː, uː/ > /eɪ̯, aʊ̯/
    word.multisub(
        patterns=['iː$', 'uː$'],
        repls=['eɪ̯', 'ɔʊ̯'],
        description='Word-final /iː, uː/ > /eɪ̯, ɔʊ̯/'
    )
    # /ej/ > /eɪ̯/
    word.sub('ej', 'eɪ̯')

    # Mid vowels /ɛː, oː, øː/ raised to /iː, uː, yː/
    word.multisub(patterns=['ɛː', 'oː(?![mn])', 'øː(?!m)'],
                  repls=['iː', 'uː', 'yː'],
                  description='Mid vowels /ɛː, oː, øː/ raised to /iː, uː, yː/')

    # /aː/ > /oː/
    word.sub('aː', 'oː')

    # /yə̯/ > /øː/
    word.sub('yə̯', 'øː')
    # /uə̯, u/ > /oː, o/
    word.sub('uə̯', 'oː')
    
    # Short /e, i/ round to /ø, y/ adjacent to /v, f/
    word.multisub(
        patterns=[r'([vf]ˈ?)e(?![ːrʀ])', r'([vf]ˈ?)i(?![ːrʀ]|ə̯)'],
        repls=[r'\1œ', r'\1y'],
        description='Short /e, i/ round to /ø, y/ adjacent to /v, f/'
    )

    # /aː/ merged with /ɑː/
    word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # Clusters /xt, ʃt/ reduce to /x, ʃ/ in coda (unsure: with compensatory lengthening of previous vowel?)
    word.multisub(
        patterns=[rf'([{vowels}])ː?ʀ?([xɕʃ])([td]̥?)$', r'([xɕʃ])([td]̥?)$', '̯ː'], 
        repls=[r'\1ː\2', r'\1', '̯'], 
        description='Clusters /xt, ʃt/ reduce to /x, ʃ/ in coda with compensatory lengthening')

    # Word-final /g/ > /x/
    word.sub('ɡ̊?$', 'x', description='Word-final /g/ > /x/')
    
    # /ɛj, aj/ > /ɛː/
    word.sub('[ɛa]j', 'ɛː', description='/ɛj, aj/ > /ɛː/')

    # /iə̯/ > /eː/
    word.sub('iə̯', 'eː', description='/iə̯/ > /eː/')
    
    # /l/ > /ɫ/ in syllable coda
    word.sub_syl(rf'l(?!.*[{vowels}])', r'ɫ', description='/l/ > /ɫ/ in syllable coda')

    # /aʀ/ > /ɛʀ/ except before dental consonants (shared with Low Franconian)
    word.sub(r'aʀ(?![tdʦszn])', 'ɛʀ', description='/aʀ/ > /ɛʀ/ except before dental consonants')

    # /ɛʀ/ > /ɛː/ before dental consonants
    word.sub('ɛʀ(?=[tdʦszn])', 'ɛː', description='/ɛʀ/ > /ɛː/ before dental consonants')

    # /V(ː)ʀN/ > /VːN/
    word.sub(rf'([{vowels}])ː?ʀ(?=[n])', r'\1ː', description='/V(ː)ʀN/ > /VːN/')
    # R-vocalization
    word.sub('əʀ', 'ɐ', description='R-vocalization')

    # Syllable-final coronals /n, t, d/ become velars /ŋ, ɡ, k/
    word.multisub(
        patterns=['nt$', 'nd̥(?=[rʀ]?$)', 'nd(?=[rʀ]?$)'],
        repls=['ŋk', 'ŋɡ̊', 'ŋɡ'],
        syl_type='CLOSED',
        use_context=True,
        description='Syllable-final coronals /n, t, d/ become velars /ŋ, ɡ, k/'
    )
    # Word-final /n/ > /ŋ/ following high vowels
    word.multisub(
        patterns=['iːn', 'yːn'],
        repls=['ɪŋ', 'ʏŋ'],
        description='Word-final /n/ > /ŋ/ following high vowels with shortening of preceding vowel',
        uncertain=True
    )

    return word


def toLuxembourgish(word, pos='', **kwargs):
    word.set_stage('Luxembourgish')

    # /dl̩/ simplifies to /l/
    word.sub('dl̩', 'l', description='/dl̩/ simplifies to /l/')

    # /ʋ/ > /v/~/w/
    word.multisub(
        patterns=[fr'(?<=[{consonants}])ʋ', 'ʋ'],
        repls=[r'w', 'v'],
        description='/ʋ/ > /v/~/w/'
    )
    
    # /x/ > /χ/
    word.sub('x', 'χ')
    
    # Word-initial /ɣ/ > /ɡ/
    word.sub('^ɣ', 'ɡ', description='Word-initial /ɣ/ > /ɡ/')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Diphthongization of long vowels /iː, uː, oː/ > /æːɪ̯, ɑʊ̯~æːʊ̯, əʊ̯/
    # some only before dentals or word boundary
    word.multisub(
        patterns=['yːj?', 'iː(?=[tdʦszn]|$)', 'iː', 'uː(?=[tdʦszn]|$)', 'uː', 'oː(?=[tdʦszn]|$)', 'ɛː', 'øː'],
        repls=['ɔʏ̯', 'æːɪ̯', 'ɑɪ̯', 'æːʊ̯', 'ɑʊ̯', 'əʊ̯', 'ɜɪ̯', 'ɜɪ̯'],
        description='Diphthongization of long vowels'
    )
    # Front round vowels are unrounded
    word.multisub(
        patterns=['ø', 'œ', 'y', 'ɔʏ̯'],
        repls=['ɛ', 'e', 'i', 'ɑɪ̯'],
        description='Front round vowels are unrounded'
    )

    # /aʊ̯, aɪ̯, yə̯/ > /æːʊ̯, æːɪ̯, əɪ̯/
    word.sub(r'a(?=[ʊɪ]̯)', r'æː', description='/aʊ̯, aɪ̯/ > /æːʊ̯, æːɪ̯/')
    # /iə̯/ > /ɜɪ̯/
    word.sub('iə̯j?', 'ɜɪ̯', description='/iə̯/ > /ɜɪ̯/')
    # /uə̯/ > /u/
    word.sub('uə̯', 'u')
    
    # # /u, a/ > /uə̯/ before /x/
    # word.sub('[uaɑ][χx]', 'uə̯ɕ', description='/u, ɑ/ > /uə̯/ before /x/')

    # /ɛ, o/ raise to /i/ before /ʀ/
    word.multisub(
        patterns=['[eɛ](?=ʀ(?![td]))', 'o(?=ʀ(?![td]))'],
        repls=['i', 'u'],
        description='/ɛ~e, o/ raise to /i, u/ before /ʀ/'
    )


    # /ʀ/ lengthens preceding vowel and either undergoes vocalization or is assimilated into preceding vowel
    word.multisub(
        patterns=[
            'əʀ',
            rf'([{vowels}])ː?ʀə?',
            rf'([{vowels}]̯)ʀə?',
            r'([ɑ])ːɐə?'
                  ],
        repls=[
            r'ɐ',
            r'\1ːɐ',
            r'\1ɐ',
            r'\1ː'
               ],
        description='/ʀ/ is vocalized and/or lengthens preceding vowel')

    # /ɑː/ > /aː/
    word.sub('ɑː', 'aː')

    # Short /ɛ/ > /iə̯/
    word.sub('ɛ(?!ː)', 'iə̯', description='Short /ɛ/ > /iə̯/')
    # /ɛND, eND/ > /əND/
    word.sub('([ɛe])n(?=[tdʦsʃz])', 'ɑn', description='/ɛND, eND/ > /ɑND/')
    # /ɛD, eD, ɑɪ̯D/ > /əD/
    word.sub('([ɛe]|ɑɪ̯)(?=[tdʦsʃzn])', 'ə', description='/ɛD, eD, ɑɪ̯D/ > /əD/')
    # Intervocalic /nd/ simplifies to /n/
    word.sub(rf'([{vowels}][ː̯]*)nd(?=ˈ?[{vowels}])', r'\1n', description='Intervocalic /nd/ simplifies to /n/')

    return word

def toRhineFranconian(word, pos='', **kwargs):
    word.set_stage('Rhine Franconian')
    
    # Final /ə/ lost except after nasals
    word.sub('(?<![mnŋ])ə$', '', description='Final /ə/ lost')

    # /aʊ̯/ > /aː/
    word.sub('a[uʊ]̯', 'aː')

    # /y, ø/ unrounded and merged with /i, e/
    word.multisub(
        patterns=['y', 'ø'],
        repls=['i', 'e'],
        description='/y, ø/ unrounded and merged with /i, e/'
    )

    # /uː/ > /aʊ̯/
    word.sub('uː', 'au̯')
    # /iː/ > /ɛɪ̯/ > /aɪ̯/
    word.sub('iː', 'ei̯')
    word.sub('[ɛe](i̯|j)', 'ai̯', description='/ei̯/ > /ai̯/')

    # /iə̯, uə̯/ > /iː, uː/
    word.multisub(
        patterns=['iə̯', 'uə̯'],
        repls=['iː', 'uː'],
        description='/iə̯, uə̯/ > /iː, uː/'
    )

    # Medial /nd/ reduced to /n/
    word.sub('nd(?!̥?$)', 'n', description='') 

    # Loss of word-final /n/ after vowels
    # Stressed vowels retain nasalization
    word.multisub(
        patterns=[rf'(ˈ[{vowels}])([ː̯̃]*)n(?![ʃs])$', rf'([{vowels}][ː̯̃]*)n(?![ʃs])$'],
        repls=[r'\1̃\2', r'\1'],
        syl_type='CLOSED',
        use_context=True,
        description='Loss of coda /n/ with nasalization of stressed vowels'
    )

    # /z/ > /s/
    word.sub('z̥?', 's', description='/z/ > /s/')
    
    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # Final /ŋɡ̊/ > /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ > /ŋ/')
    
    # Initial /k/ acquires aspiration
    if not word.in_region(Pennsylvania):
        word.sub('^k(?![nʰ])', 'kʰ', description='Initial /k/ acquires aspiration')

    # Binnendeutsche Konsonantenschwächung: all plosives become lenes
    word.multisub(
        patterns=['p', 't', 'k(?!ʰ)'],
        repls=['b', 'd', 'ɡ'],
        description="Binnendeutsche Konsonantenschwächung: all plosives become lenes"
    )
    
    # /x/ > /ç/ except adjacent to back vowels or before consonants
    word.set_rule(
        patterns=[r'x(?!ˈ?[aɑoɔuʊsʃ])'],
        repls=['ç'], 
        exception=[r'[aɑɒɐoɔuʊ](ə̯|ɐ̯)?[ː̯]*ç'],
        description='/x/ > /ç/')

    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ʀ/')

    return word


def toPfaelzisch(word, pos='', **kwargs):
    word.set_stage('Palatine German (Pfälzisch)')

    # Short vowels lower/laxen
    word.set_rule(
        patterns=[rf'i(?![ː̯̃]|.̯)',
                  rf'y(?![ː̯̃]|.̯)',
                  rf'u(?![ː̯̃]|.̯)',
                  rf'o(?![ː̯̃]|.̯)',
                  rf'e(?![ː̯̃]|.̯)',
                  rf'ø(?![ː̯̃]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ', 'œ'],
        id='Germanic short vowel laxening',
        description='Short high and mid vowels laxen and/or lower'
    )

    word.sub('ɑː', 'ɔː')

    if word.in_region(Pennsylvania):
        word.set_stage('Pennsylvania German')
        # Loss of nasal vowels
        word.sub('̃', '', description='Loss of nasal vowels')

        # Vowels lengthen before r(C) in coda
        word.sub(rf'(ˈ[{vowels}])([rɐ])([{consonants}]|$)', r'\1ː\2\3', description='Vowels lengthen before r(C) in coda')

        # /aː/ merged with /ɑː/
        word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')
        
        # /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː', description='/ɑː/ > /ɔː/')
        
        # Short /ɑ/ > /a/
        word.sub('ɑ', 'a')

        # Diphthongs laxen
        word.multisub(
            patterns=['ai̯', 'au̯'],
            repls=['aɪ̯', 'aʊ̯'],
            description='Diphthongs laxen'
        )

        # /ɐ/ (from vocalized /r/) > /ɑ/
        word.sub('ɐ', 'ɑ', description='/ɐ/ (from vocalized /r/) > /ɑ/')
        
        # /r/ > /ɾ/
        word.sub('r', 'ɾ')

        return word

    # /aː/ > /ɑː/
    word.sub('aː', 'ɑː')
    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː')
    # /ʊ/ > /u/
    word.sub('ʊ', 'u', description='/ʊ/ > /u/')
    # /ʋ/ > /β/
    word.sub('ʋ', 'β')

    # All lenes become voiceless
    word.multisub(
        patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='All lenes become voiceless'
    )
    # /ʦ/ > /ʣ̥/
    word.sub('ʦ', 'ʣ̥')
    # Postvocalic /ɡ/ > /ɣ/
    word.sub(rf'([{vowels}][ː̯]?)ɡ', r'\1ɣ', description='Postvocalic /ɡ/ > /ɣ/')
    # /ç/ > /ʃ/
    word.sub('ç', 'ʃ')
    # /ɣ̊/ > /ʃ/ after non-back vowels
    word.sub(r'([^uɔoɑaː][ː̯]*)ɣ̊', r'\1ʃ', exception=['au̯ʃ'], description='/ɣ̊/ > /ʃ/ after front vowels')

    return word

def toHessian(word, pos='', **kwargs):
    word.set_stage('Hessian')

    # Postvocalic /ɡ/ > /ɣ/
    word.sub_syl(rf'([{vowels}][ː̯]?)ɡ', r'\1ɣ', syl_type='CLOSED', description='Postvocalic /ɡ/ > /ɣ/')
    # /ç/ > /ʃ/
    word.sub('ç', 'ʃ')
    # /ɣ̊/ > /ʃ/ after non-back vowels
    word.sub(r'([^uɔoɑaː][ː̯]*)ɣ̊', r'\1ʃ', exception=['au̯ʃ'], description='/ɣ̊/ > /ʃ/ after front vowels')

    # Binnendeutsche Konsonantenschwächung, part 2: intervocalic fricatives become (voiceless) lenes
    word.multisub(
        patterns=[
                  rf'([{vowels}][ː̯̃]*)s(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)ʃ(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)f(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)x(?=ˈ?[{vowels}])',
                  ],
        repls=[r'\1z̥', r'\1ʒ̊', r'\1v̥', r'\1ɣ̊'],
        description="Binnendeutsche Konsonantenschwächung: intervocalic fricatives become (voiceless) lenes"
    )

    word.sub(rf'([^{vowels}ː])ɐ', r'\1æ̆')
    # Short /ɑ/ > /a/ except before nasals
    word.sub('ɑ(?![ːmnŋ])', 'a', description='Short /ɑ/ > /a/ except before nasals')
    
    # /ʊ, ɔ/ > /o/
    word.sub('[ʊɔ](?!̯)', 'o', description='/ʊ, ɔ/ > /o/')
    # /o/ > /ɔ/ before /r/
    word.sub('o(?=[rʀɐ]|æ̆)', 'ɔ', description='/o/ > /ɔ/ before /r/')
    
    # /ai̯/ > /aː/ before labials
    word.sub('ai̯(?=[mbp])', 'aː', description='/ai̯/ > /aː/ before labials')
    
    # Stressed /ɛ/ > /æ/ before /r/
    word.sub('ˈɛ(?=ː?[rʀɐ])', 'ˈæ', description='Stressed /ɛ/ > /æ/ before /r/')
    
    word.sub('r', 'ʀ')
    word.sub('ʋ', 'v')
    
    # All lenes become voiceless
    word.multisub(
        patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='All lenes become voiceless'
    )
    
    # Before sonorants lenes are merged with fortes
    word.multisub(
        patterns=[r'b̥([rʀln]([^̩]|$))', r'd̥([rʀln]([^̩]|$))', r'ɡ̊([rʀln]([^̩]|$))'],
        repls=[r'p\1', r't\1', r'k\1'],
        syl_type='ALL',
        description='Before sonorants lenes are merged with fortes',
        uncertain=True
    )

    return word

def toBavarian(word, pos='', **kwargs):
    word.set_stage('Bavarian')
    
    # /z/ merged with /s/
    word.sub('z̥?', 's', description='/z/ merged with /s/')

    # Loss of final unstressed vowels
    word.sub(rf'(?<!ˈ)[{vowels}]$', '', description='Loss of final unstressed vowels')

    # Bavarian diphthong shifts
    word.multisub(
        patterns=['e(i̯|j+)', 'ao̯', 'u[oə]̯', '(yə̯|i[oə]̯)'],
        repls=['oɐ̯', 'ou̯', 'uɐ̯', 'iɐ̯'],
        description='Bavarian diphthong shifts: /ei̯, ao̯, uə̯, yə̯~iə̯/ - /oɐ̯, ou̯, uɐ̯, iɐ̯/'
    )

    # /x/ > /ç/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'x(?!ˈ?[aɑoɔuʊ])'],
        repls=['ç'], 
        exception=[r'[aɑɒɐoɔuʊ](ə̯|ɐ̯)?[ː̯]*ç'],
        description='/x/ > /ç/ except adjacent to back vowels')

    # /yː, ø(ː)/ unrounded and merged with /i, e~ɛ/
    word.multisub(
        patterns=['yː', 'øː', 'ø'],
        repls=['iː', 'eː', 'e'],
        description='/yː, ø(ː)/ unrounded and merged with /i, e/'
    )

    # Short /y/ merges with /i/
    word.sub('y', 'i', description='Short /y/ merges with /i/')

    # Long high vowels become diphthongs
    word.multisub(
        patterns=['iː(?![ɡ])', 'uː'],
        repls=['ai̯', 'au̯'],
        description='Long vowels become diphthongs: /iː, uː/ > /ai̯, au̯/'
    )

    # /au̯/ > /aː/ before labials
    word.sub('au̯(?=[mpbfv])', 'aː', description='/au̯/ > /aː/ before labials')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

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
    word.sub(rf'([{vowels}][ː̯̃]*)b̥?(?=ˈ?[{vowels}])', r'\1β', description='Intervocalic /b̥/ > /β/')

    # Unstressed vowels dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([{oral_obstruents}][̥̊]?)[{vowels}]([{plosives.union(nasals).union({"l"})}])', r'\1\2̩',
             description='Unstressed vowels dropped between an oral obstruent and a sonorant')
    # Final /ɡ̊n/ > /ɡ̊ŋ/ > /ŋ/
    word.sub('(?<!ŋ)ɡ̊n̩?$', 'ŋ', description='Final /ɡ̊n/ > /ɡ̊ŋ/ > /ŋ/') 
    # Final /b̥n/ > /b̥m/ > /m/
    word.sub('(b̥|β)n̩?$', 'm', description='Final /b̥n, βn̩/ > /b̥m/ > /m/') 
    word.sub(fr'([{obstruents}][̥̊]?)([{nasals.union(liquids)}])$', r'\1\2̩', description='Final sonorant after obstruent becomes syllabic')
    # /nf/ > /mf/
    word.sub('nf', 'mf')
    # Syllabic /n̩/ vocalized to /a/ after velars and word-medially
    word.sub(fr'([kɡ]̊?)n̩', r'\1a', 'Syllabic /n̩/ vocalized to /a/ after velars')
    word.sub(fr'n̩(?!$)', r'a', 'Syllabic /n̩/ vocalized to /a/ word-medially')
    # Loss of gemination except intervocalically
    word.sub(rf'([pbtdkɡfvszx][̥̊]?)\1(?!ˈ?[{vowels}])', r'\1', description='Loss of gemination except intervocalically')

    # Loss of word-final /n/ after vowels
    word.sub(rf'([{vowels}][ː̯̃]*)n$', r'\1', description='Loss of word-final /n/ after vowels')
    
    # Loss of final post-vocalic /ç/
    word.sub(rf'([{vowels}][ː̯̃]*)ç$', r'\1', description='Loss of final post-vocalic /ç/')

    # Postvocalic (but not intervocalic) /r/ is vocalized to /a/
    word.transform(GermanRVocalization, target='ɐ', description='Postvocalic /r/ is vocalized to /ɐ/')
    word.sub('ɐ̯ɐ', 'ɐ̯', description='Postvocalic /r/ is vocalized to /ɐ/')
    word.sub('ɑɐ', 'ɐ', description='Postvocalic /r/ is vocalized to /ɐ/')

    # /l/ > /j/ in syllable coda
    word.sub_syl(rf'([{vowels}][ː̯]?)l+', r'\1j', syl_type='CLOSED', description='/l/ > /j/ in syllable coda')

    # /ɒj/ > /oj/
    word.sub('ɒj', 'oj')

    return word

def toAlemannic(word, pos='', **kwargs):
    word.set_stage('Alemannic')

    # /z/ merged with /s/
    word.sub('z̥?', 's', description='/z/ merged with /s/')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    # /mb/ simplifies to /mm/
    word.sub(r'mb[̥̊]?', 'mm', description='/mb/ simplifies to /mm/')

    # /lp͡f/ simplifies to /lf/
    word.sub('lp͡f', 'lf', description='/lp͡f/ simplifies to /lf/')


    return word

def toSwabian(word, pos='', **kwargs):
    word.set_stage('Swabian')
    # /ɑ/ > /a/
    word.sub('ɑ', 'a')
    # /au̯/ > /ao̯/
    word.sub('au̯', 'ao̯')

    # /io̯/ > /iə̯/
    word.multisub(
        patterns=['io̯'],
        repls=['iə̯'],
        description='/io̯/ reduced to /iə̯/'
    )

    # /ei̯/ > /ɔe̯/ # TODO skip /ei̯/ ? makes more sense that it went directly from /ɑi̯/ to /ɔe̯/
    word.sub('ei̯', 'ɔe̯')
    
    # /y/ unrounds to /i/
    word.sub('y', 'i', description='/y/ unrounds to /i/')
    # /iː/ > /ae̯/
    word.sub(rf'iː(?![{vowels}]|[ɡ])', 'ae̯', description='/iː/ > /ae̯/')
    # /ø/ unrounds to /e/
    word.sub('ø', 'e', description='/ø/ unrounds to /e/')

    # Initial /k/ acquires aspiration
    word.sub('^k(?!ʰ)', 'kʰ', description='Initial /k/ acquires aspiration')

    # Voicing distinction lost on stops; all become voiced/lenis
    # except initial /k/, which is aspirated
    word.multisub(
        patterns=['p|b̥', 'b̥?͡f', 't|d̥', 'k(?!ʰ)|ɡ̊'],
        repls=['b', 'b̥͡f', 'd', 'ɡ'],
        description='Voicing distinction lost on stops'
    )

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # /-ən/ suffix > /-a/
    word.sub('ən$', 'a', description='/-ən/ suffix > /-a/')

    # /r/ > /ʁ/
    word.sub('r', 'ʁ')
    # /əʁ/ > /ʌ/
    word.sub('ə[ʀrʁ]', 'ʌ', description='/əʁ/ > /ʌ/')
    # Post-vocalic /ʁ/ > /ʕ/
    word.transform(GermanRVocalization, target='ʕ', description='Post-vocalic /ʁ/ > /ʕ/')
    # /iʕ/ > /ʌ/
    word.sub('iʕ', 'ʌ')

    return word

def toAlsatian(word, pos='', **kwargs):
    word.set_stage('Alsatian')
    
    # /xs/ > /ks/ (later: /ɡ̊s/)
    word.sub('xs', 'ks')

    # Voicing distinction lost on stops; all become voiceless lenis
    # except initial /k/, which is aspirated
    word.multisub(
        patterns=['p(?!ʰ)|b̥?', 't(?!ʰ)|d̥?', 'k(?!ʰ)|ɡ̊?'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='Voicing distinction lost on stops; all become voiceless lenes'
    )

    # Loss of /-n/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub('n$', '', description='Loss of /-n/ on verbal infinitives')
    
    # /ɛː/ > /æː/
    word.sub('ɛː', 'æː')

    # /ɒː/ > /oː/
    word.sub('ɒː', 'oː')
    
    # /y/ unrounds to /i/
    word.sub('y', 'i', description='/y/ unrounds to /i/')

    # /uː, uə̯/ > /yː, yə̯/
    word.sub('uː', 'yː')
    word.sub('uə̯', 'yə̯')
    
    # /ei̯/ > /ai̯/
    word.sub('ei̯', 'ai̯')
    
    # /x/ > /ʃ/ after high front vowels
    word.sub(r'([iy](ə?̯)?)x', r'\1ʃ', description='/x/ > /ʃ/ after high front vowels')

    # /yə̯/ > /ʊː/
    word.sub('yə̯', 'ʊː')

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
    word.sub('e(i̯|j+)', 'ɛi̯', description='/ei̯/ > /ɛi̯/')
    word.sub_syl('e(?![ː̯])', 'ɛ', syl_type='CLOSED', description='/e/ > /ɛ/ in closed syllables')
    word.sub('ɛ', 'æ')

    # Low vowels lengthened in monosyllabic words ending in a lenis consonant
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


# Define lects
OldHighGerman = Lect(
    name = "Old High German",
    ancestor = ProtoWestGermanic,
    innovations = [toOldHighGerman],
)

MiddleHighGerman = Lect(
    name = "Middle High German",
    ancestor = OldHighGerman,
    innovations = [toMiddleHighGerman]
)


EarlyNewHighGerman = Lect(
    name = "Early New High German",
    ancestor = MiddleHighGerman,
    innovations = [toEarlyNewHighGerman]
)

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
    regions = [UpperGermany]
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
    innovations = [toBavarian],
    regions = [Bavaria]
)

EastFranconian = Lect(
    name = "East Franconian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toHighFranconian, toEastFranconian],
    regions = [UpperGermany]
)

StandardGerman = Lect(
    name = "Standard German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toHighFranconian, toStandardGerman],
    regions = [EastCentralGermany, UpperGermany],
)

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

Luxembourgish = Lect(
    name = "Luxembourgish",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toLuxembourgish],
    regions = [CentralRhine]
)

Ripuarian = Lect(
    name = "Ripuarian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toRipuarian],
    regions = [NorthRhine]
)

PennsylvaniaGerman = Lect(
    name = "Pennsylvania German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toRhineFranconian, toPfaelzisch],
    regions = [Pennsylvania]
)

PalatineGerman = Lect(
    name = "Palatine German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toRhineFranconian, toPfaelzisch],
    regions = [SouthRhine]
)

Hessian = Lect(
    name = "Hessian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toRhineFranconian, toHessian],
    regions = [SouthRhine]
)
