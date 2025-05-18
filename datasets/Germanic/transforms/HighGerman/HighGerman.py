from collections import defaultdict
import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, fricatives
from phonUtils.phonTransforms import finalDevoicing, regressiveVoicingAssimilation
from histphon.reconstruction import Lect
from histphon.constants import vowels, consonants
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import ProtoWestGermanic
from datasets.Germanic.transforms.regions import UpperGermany, Swabia, Switzerland, Bavaria, CentralGermany, SouthRhine, NorthRhine, WestCentralGermany, EastCentralGermany, EasternEurope, Poland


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

    # Verbal /-jɑn/ suffix (infinitive, plural conjugations) reduces to /-en/
    if word.pos in 'VERB':
        word.sub('jɑn$', 'en', description='Verbal /-jɑn/ suffix reduces to /-en/')

    # Final short /ɔ/ becomes /ɑ/
    word.sub('ɔ$', 'ɑ', description='Final short /ɔ/ becomes /ɑ/')

    # High German consonant shift: Phase 2 (by 8th century)
    # /p/ > /pf/ does not occur fully throughout Central German, fully only in Upper German
    # Exception: /upp/ > /up͡f/~/uff/ in many varieties where otherwise unexpected
    if word.in_region(CentralGermany) and not word.in_region(UpperGermany):
        word.multisub(
            patterns=['ttʰ?', '^tʰ?', '(?<=[lrmnŋ])tʰ?'],
            repls=['ʦ', 'ʦ', 'ʦ'],
            exception=['ʦr'],
            description='High German consonant shift: /t/ > /ʦ/ when word-initial, geminate, or post-sonorant'
        )
        if word.in_region(EastCentralGermany):
            # Yiddish and Wymysorys do not shift /pp/ but Upper Saxon does
            shift_p_patterns = [r'(^|[lrmnŋ])pʰ?', '(?<!p)pʰ?$', '^ˈupp$']
            shift_p_repls = [r'\1p͡f', 'p͡f', 'ˈup͡f']
            if not word.in_region(EasternEurope):
                shift_p_patterns.append('pp(?!$)')
                shift_p_repls.append('p͡f')
            word.multisub(
                patterns=shift_p_patterns,
                repls=shift_p_repls,
                description='High German consonant shift: /(p)p/ > /p͡f/'
            )
        elif word.in_region(SouthRhine):
            word.multisub(
                patterns=[r'([lrmnŋ])pʰ?', '^ˈupp$'],
                repls=[r'\1p͡f', 'ˈup͡f'],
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
    # /β, ɣ/ > /b, ɡ/ in all positions
    if not word.in_region(NorthRhine):
        if word.in_region(EastCentralGermany) and not word.in_region(UpperGermany):
            # East Central German: only /ɣ/ > /ɡ/ in all positions
            word.sub('ɣ', 'ɡ', description='East Central German: /ɣ/ > /ɡ/')
            # /β/ > /b/ intervocalically and after /l/
            word.sub(f'β', r'b', description='/β/ > /b/ intervocalically and after /l/')
        else:
            word.multisub(patterns=['ɣ', 'β'], repls=['ɡ', 'b'], description='/β, ɣ/ > /b, ɡ/ in all positions')

    # /gg/ > /g/ in verbal infinitives by analogy with third person singular form
    # /liggen/ > /ligen/
    if not word.in_region(Switzerland):
        if word.pos == 'VERB':
            word.sub('ɡɡ(?=.n$)', 'ɡ', description='/gg/ > /g/ in verbal infinitives by analogy with third person singular form')

    # High German consonant shift: Phase 3 (~8-9th century)
    # /d/ > /(t)t/ 
    # Blocked if followed by /l/
    # Does not occur in West Central German
    # In East Central German, not following /n, l/
    if not word.in_region(WestCentralGermany):
        phase3_HGCS_patterns = [fr'([{vowels}])d+(?!d?l|$)']
        phase3_HGCS_repls = [r'\1tt', 't']
        if word.in_region(Poland):
            # East Central German but not Yiddish? e.g. Yiddish <אַלט> (alt), <קאַלט> (kalt), <אונטער> (unter)
            phase3_HGCS_patterns.append('(?<![nl])d(?!l)')
        else:
            phase3_HGCS_patterns.append('d(?!l)')
        word.multisub(
            patterns=phase3_HGCS_patterns,
            repls=phase3_HGCS_repls,
            description='High German consonant shift: /d/ > /t(t)/'
        )
    # Geminates /bb, ɡɡ/ > /pp, kk/
    word.multisub(
        patterns=['bb', 'ɡɡ'],
        repls=['pp', 'kk'],
        description='High German consonant shift: /bb, ɡɡ/ > /pp, kk/')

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
        # Originally long /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː')
        # only /ɑ/ lengthens
        word.sub_syl(rf'(ˈɑ)(?!.̯)(?=([{consonants}][̥̊ʰʲː̻]*)?([{consonants}̻]̩)?($|[{vowels}]))',
                r'\1ː',
                exception=[r'(ː([ʦŋ]|.͡))'],
                syl_type='ALL',
                use_context=True,
                description='Stressed short vowels lengthen in open syllables or when followed by a single consonant')
    elif word.in_region(EastCentralGermany) \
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

    # /ou̯/ > /au̯/
    # Not in East Central German (except Standard German)
    if (not word.in_region(EastCentralGermany)) or word.in_region(UpperGermany):
        word.sub('ou̯', 'au̯')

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
        # Lost in Yiddish but not in Upper Saxon
        if not word.in_region(EastCentralGermany) or (word.in_region(EastCentralGermany) and word.in_region(EasternEurope, UpperGermany)):
            word.sub('ə$', '', description='Loss of /-ə/ suffix on adjectives')

    return word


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
