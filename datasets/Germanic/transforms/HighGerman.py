from collections import defaultdict
import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, fricatives, liquids, nasals
from phonUtils.phonTransforms import finalDevoicing, regressiveVoicingAssimilation, degeminate, devoice_dict
from histphon.reconstruction import Lect, Region
from histphon.constants import vowels, consonants, obstruents, sonorants
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import ProtoWestGermanic

def GermanRVocalization(word, target='ɐ'):
    word = re.sub(fr'ə[rʁʀɾ](?!ˈ?[{vowels}])', target, word)
    word = re.sub(rf'([{vowels}][ː̯]?)[rʁʀɾ](?!ˈ?[{vowels}])', rf'\1{target}', word)
    return word

def toHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Old High German', add_regions=regions)

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # /a/ inserted to break up illegal clusters
    word.sub(r'([pbtdkɡmnŋ])(?!\1)([rlnm])$', r'\1a\2', description='/a/ inserted to break up illegal clusters')
    # Metathesis
    word.sub(r'(?<![lr])([lr])([uoɔ])$', r'\2\1', description='Liquid metathesis')
    # Stressed /i/ lowers to /e/ when /o, ɔ/ follow in next syllable
    word.sub(rf'ˈi(?=ː?[^ː{vowels}]+[oɔ])', 'ˈe', description='Stressed /i/ lowers to /e/ when /o, ɔ/ follow in next syllable', uncertain=True)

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

    # High German consonant shift: Phase 1
    # /p/, /t/ and /k/ in intervocalic and word-final position became geminated fricatives
    # except in word-final position where they were shortened and merged with the existing single consonants
    word.multisub(
        patterns=[
        rf'([{vowels}]̯?ː?)p(?=ˈ?[{vowels}])',
        rf'([{vowels}]̯?ː?)p(?=$)',
        rf'([{vowels}]̯?ː?)t(?=ˈ?[{vowels}])',
        rf'([{vowels}]̯?ː?)t(?=$)',
        rf'([{vowels}]̯?ː?)k(?=ˈ?[{vowels}])',
        rf'([{vowels}]̯?ː?)k(?=$)'],
        repls=[r'\1ff', r'\1ff', r'\1s̻s̻', r'\1s̻s̻', r'\1xx', r'\1xx'],
        description='High German consonant shift: /p, t, k/ > /(f)f, (s̻)s̻, (x)x/'
    )

    # Loss of /-i, -u/ suffix (seemingly only after coronals/dentals?)
    # not when plural suffix
    if not re.search('PL', word.pos):
        word.sub(rf'([{vowels}].*[tdθð])[ui]$', r'\1', description='Loss of /-u, -i/ suffixes')

    # /hh(j)/ > /x/
    word.sub('hhj?', 'xx', description='/hh(j)/ > /xx/')

    # High German umlaut: /ɑ, o, u, ɑu̯/ > [ɛ, ø, y, øy̯] when /i~j/ follow in the next syllable
    # /eu̯/ merges with /iu̯/ under i-umlaut and u-umlaut
    # unsure if /ɑ/ > /ɛ/ or /æ/, TBD # TODO
    word.set_rule(
        patterns=[rf'ɑ(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  rf'ɔ(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  rf'u(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  rf'(eu̯|io̯)(?=[{consonants}̻]*([iu](?!.?̯)|j))',
                  rf'(uo̯)(?=[{consonants}̻]*([iu](?!.?̯)|j))',
                  rf'(ɑu̯)(?=ː?[{consonants}̻]*(i(?!̯)|j))',
                  ],
        repls=['ɛ', 'ø', 'y', 'iu̯', 'yə̯', 'øy̯'],
        id='High German umlaut',
        description='High German umlaut: /ɑ, o, u, uo̯, ɑu̯/ > /ɛ, ø, y, yə̯, øy̯/ when /i/ or /j/ follow in the next syllable'
    )
    # /eu̯/ > /io̯/ when not umlauted
    word.sub('e(u̯|w+)[oɔ]?', 'io̯', description='/eu̯~ew/ > /io̯/ when not umlauted')

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    # Verbal /-jɑn/ suffix (infinitive, plural conjugations) reduces to /-ɑn/
    if word.pos in 'VERB':
        word.sub('jɑn$', 'ɑn', description='Verbal /-jɑn/ suffix reduces to /-ɑn/')

    # Final short /ɔ/ becomes /ɑ/
    word.sub('ɔ$', 'ɑ', description='Final short /ɔ/ becomes /ɑ/')

    # Long mid vowels diphthongize: /eː, oː~ɔː/ > /ie̯, uo̯/
    word.multisub(
        patterns=['ˈeː', 'ˈ[oɔ]ː'],
        repls=['ˈie̯', 'ˈuo̯'],
        description='Stressed long mid vowels diphthongize: /eː, oː~ɔː/ > /ie̯, uo̯/',
    )

    # /ɑi̯, ɑu̯/ > /eː, oː/ before /r/, /h/, /w/ and word-finally (and also before dentals for ɑu̯ > oː)
    # /ɑi̯, ɑu̯/ > /ei̯, ou̯/ elsewhere
    word.multisub(
        patterns=['ɑi̯w', 'ɑi̯(?=[rh])', 'ɑi̯', 'ɑu̯(?=[rhxwθðtds]|$)', 'ɑ(u̯|w)'],
        repls=['eː', 'eː', 'ei̯', 'oː', 'ou̯'],
        description='/ɑi̯(w), ɑu̯/ > /ei̯~eː, ou̯~oː/')

    # High German consonant shift: Phase 2 (by 8th century)
    # /p/ > /pf/ does not occur in Central German
    if word.in_region('Central Germany') and not word.in_region('Upper Germany'):
        word.multisub(
            patterns=['tt', '^t', '(?<=[lrmnŋ])t'],
            repls=['ʦ', 'ʦ', 'ʦ'],
            exception=['ʦr'],
            description='High German consonant shift: /t/ > /ʦ/ when word-initial, geminate, or post-sonorant'
        )
        if word.in_region('East Central Germany'):
            word.multisub(
                patterns=[r'(^|[lrmnŋ])p', '(?<!p)p$'],
                repls=[r'\1p͡f', 'p͡f'],
                description='High German consonant shift: /p/ > /p͡f/ when word-initial or post-sonorant'
            )
        elif word.in_region('South Rhine'):
            word.multisub(
                patterns=[r'([lrmnŋ])p', '(?<!p)p$'],
                repls=[r'\1p͡f', 'p͡f'],
                description='High German consonant shift: /p/ > /p͡f/ when post-sonorant'
            )
    else:
        word.multisub(
            patterns=['pp', '^p', '(?<=[lrmnŋ])p', 'tt', '^t', '(?<=[lrmnŋ])t'],
            repls=['p͡f', 'p͡f', 'p͡f', 'ʦ', 'ʦ', 'ʦ'],
            exception=['(ʦ|p͡f)r'],
            description='(Upper) High German consonant shift: /p, t/ > /p͡f, ʦ/ when word-initial, geminate, or post-sonorant'
        )
    if word.in_region('Switzerland'):
        word.multisub(
            patterns=['kk', '^k', '(?<=[lrmnŋ])k'],
            repls=['k͡x', 'k͡x', 'k͡x'],
            description='Upper High consonant shift: /k/ > /k͡x/ when word-initial, geminate, or post-sonorant'
        )

    # North Central German: geminate /ɣɣ/ > /ɡɡ/
    if word.in_region('North Rhine'):
        word.sub('ɣɣ', 'ɡɡ', description='/ɣɣ/ > /ɡɡ/')
        word.sub('β', 'v')
    if word.in_region("South Rhine"): # /β/ > /v/ medially
        word.sub(rf'β(?=ˈ?[{vowels}])', 'v')
    # /β, ɣ/ > /b, ɡ/ in all positions
    if not word.in_region('North Rhine'):
        word.multisub(patterns=['ɣ', 'β'], repls=['ɡ', 'b'], description='/β, ɣ/ > /b, ɡ/ in all positions')

    # /gg/ > /g/ in verbal infinitives by analogy with third person singular form
    # /liggen/ > /ligen/
    if not word.in_region('Switzerland'):
        if word.pos == 'VERB':
            word.sub('ɡɡ(?=.n$)', 'ɡ', description='/gg/ > /g/ in verbal infinitives by analogy with third person singular form')

    # High German consonant shift: Phase 3 (~8-9th century)
    # Not in Central German
    if not word.in_region('West Central Germany'):
        word.multisub(
            patterns=[fr'([{vowels}])d+(?!d?l)', 'd(?!l)'], # blocked if followed by /l/
            repls=[r'\1tt', 't'],
            description='High German consonant shift: /d/ > /t(t)/'
        )
    # /b, ɡ/ > /p~b̥, k~ɡ̊/ occurs only in geminates except in Upper German
    if word.in_region('Upper Germany') and not word.in_region('East Central Germany'):
        word.multisub(
            patterns=['b', 'ɡ'],
            repls=['b̥', 'ɡ̊'],
            description='Upper High German consonant shift: /b, ɡ/ > /b̥, ɡ̊/')
    else:
        word.multisub(
            patterns=['bb', 'ɡɡ'],
            repls=['pp', 'kk'],
            description='High German consonant shift: /bb, ɡɡ/ > /pp, kk/')


    # /β/ > /b/ intervocalically and after /l/
    word.sub(f'([{vowels}l]ː̯?)β', r'\1b', description='/β/ > /b/ intervocalically and after /l/')

    # /sk/ > /ʃʃ/ in all positions
    word.multisub(
        patterns=['ski?j?', '^ʃʃ'],
        repls=['ʃʃ', 'ʃ'],
        description='/sk/ > /ʃʃ/'
    )

    # /s/ > /ʃ/ before another consonant (not before another /s/)
    if word.in_region('West Central Germany', 'Upper Germany') and not word.in_region('East Central Germany'):
        word.sub(rf's(?=[{consonants}])', 'ʃ', exception=['ʃs'], description='/s/ > /ʃ/ before another consonant')
    else: # Standard German: only in syllable onset
        word.sub_syl(rf'^s(?=[{consonants}])', 'ʃ', exception=['ʃs'], syl_type='ALL', description='/s/ > /ʃ/ before another consonant in syllable onset')

    # /θ/ > /d/
    word.sub('θ', 'd')

    # Initial /w, h/ are dropped before another consonant
    word.sub(rf'^[wh](?=[{consonants}])', '', description='Initial /w, h/ are dropped before another consonant')

    # /e/ > /ɪ/ before /l/ (not when labials follow) (unsure when?)
    word.sub('e(?=l[^pbfvʋmw])', 'ɪ', description='/e/ > /ɪ/ before /l/')
    # /e/ > /ɪ/ before /x/ (unless a coronal or labial follows) (unsure when?)
    word.sub('e(?=[çx][^pbfvʋmwtdszʦ])', 'ɪ', description='/e/ > /ɪ/ before /x/')

    return word

def toMiddleHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Middle High German')

    # /iɔ/ > /iu̯/
    word.sub(r'i(ː)?ɔ', r'i\1u̯', description='/iɔ/ > /iu̯/')

    # /iu̯/ > /yː/
    word.sub('iː?u̯u?', 'yː', description='/iu̯/ > /yː/')

    # /øy̯/ > /øː/
    word.sub('øy̯', 'øː', description='/øy̯/ > /øː/')

    # Unstressed vowels reduce to /ə/
    if not word.in_region('West Central Germany'):
        word.multisub(
            patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.̯)|[̯̃])', 'ə+'],
            repls=[r'ə', 'ə'],
            exception=['ləx+$'], # -lich/-lig suffix does not reduce (better explanation?)
            description='Unstressed vowels reduce to schwa')
    else:
        word.multisub(
            patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.̯)|[̯̃])', 'ə+'],
            repls=[r'ə', 'ə'],
            description='Unstressed vowels reduce to schwa')

    # Word-final /ə/ drops after /r/
    word.sub('rə$', 'r', description='Word-final /ə/ drops after /r/')

    # /ə/ > /i/ adjacent to velars
    word.sub(r'ə(?=[kɡŋ]̊?$)', 'i', description='/ə/ > /i/ adjacent to velars', uncertain=True)

    # /s̻/ merged with /s/
    word.sub('s̻', 's', description='/s̻/ merged with /s/')

    # Initial and intervocalic /s/ > /z/
    word.sub(rf'(^|[{vowels}][ː̯]?)s(?=ˈ?[{vowels}])', r'\1z', description='Initial and intervocalic /s/ > /z/')

    # /ŋɡ/ > /ŋ/ within syllables
    word.sub_syl('ŋ[ɡk]$', 'ŋ', syl_type='ALL', description='/ŋɡ/ > /ŋ/')

    # Final devoicing (not in Upper German nor in East Central German, except Standard German)
    devoice_map = defaultdict(lambda x: x+'̥')
    devoice_map['ɡ'] = 'ɡ̊'
    devoice_map['ɣ'] = 'ɣ̊'
    if not word.in_region('Upper Germany') or (word.in_region('Upper Germany') and word.in_region('East Central Germany')):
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

def toEarlyNewHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Early New High German')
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
    if not word.in_region('West Central Germany'):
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
    word.sub_syl(rf'([{vowels}ˌ].*)m(?!$)', r'\1n', syl_type='CLOSED', description='/m/ > /n/ in syllable coda before another consonant')

    # Exception: DE schlagen
    # /ɡ/ instead of /h/ in infinitive and present tense forms due to analogy with past tense forms
    if not word.in_region('West Central Germany'):
        word.add_irregularity(
            etymons=['slˈɑxɑnɑ̃'],
            patterns=['h'],
            repls=['ɡ'],
            description='/ɡ/ > /h/ in infinitive and present tense forms due to analogy with past tense forms'
        )

    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{vowels}])ː?h', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')

    # /e/ lowers to /ɛ/ before /r/ in closed syllables
    word.sub_syl(r'e(ː?)r', r'ɛ\1r', syl_type='CLOSED', description='/e/ lowers to /ɛ/ before /r/ in closed syllables')

    # Stressed vowels lengthen if followed by only a single consonant (other than nasals)
    # affricates count like two consonants
    if word.in_region('East Central Germany') and not word.in_region('Upper Germany'):  # Yiddish but not Standard German
        # only /ɑ/ lengthens
        word.sub_syl(rf'(ˈɑ)(?!.̯)(?=([{consonants}][̥̊ʰʲː]*)?([{consonants}]̩)?($|[{vowels}]))',
                r'\1ː',
                exception=[r'(ː([ʦŋ]|.͡))'],
                syl_type='ALL',
                use_context=True,
                description='Stressed short vowels lengthen in open syllables or when followed by a single consonant')
    elif not word.in_region('West Central Germany'):
        word.sub_syl(rf'(ˈ[{vowels}])(?!.̯)(?=([{consonants}][̥̊ʰʲː]*)?([{consonants}]̩)?($|[{vowels}]))',
                r'\1ː',
                exception=[r'(ː([ʦŋ]|.͡))'],
                syl_type='ALL',
                use_context=True,
                description='Stressed short vowels lengthen in open syllables or when followed by a single consonant')


    # Upper German
    if word.in_region('Upper Germany') and not word.in_region('East Central Germany'):
        word.set_stage('Upper German')

        word.sub('w', 'ʋ')

        word.sub('ao̯', 'ou̯')

        # /ɑ/ > /ɒ/
        word.sub('ɑ', 'ɒ')

        word.sub('ʃʃ', 'ʃ')

        # Loss of voicing distinction on stops and fricatives
        word.multisub(
            patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])', 'v', 'z̥?'],
            repls=['b̥', 'd̥', 'ɡ̊', 'f', 's'],
            description='Loss of voicing distinction on stops'
        )

    return word

def toNewHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Early New High German')

    # /mb/ simplifies to /mm/
    word.sub('mb', 'mm', description='/mb/ simplifies to /mm/')

    # Loss of gemination
    word.sub(rf'([{consonants}][̥̊]*)\1', r'\1', description='Loss of gemination')

    # /ou̯/ > /au̯/
    word.sub('ou̯', 'aʊ̯')

    # /uo̯, io̯/ > /uə̯, iə̯/
    word.multisub(
        patterns=['uo̯', 'io̯'],
        repls=['uə̯', 'iə̯'],
        description='/uo̯, io̯/ reduced to /uə̯, iə̯/'
    )

    if word.in_region('West Central Germany'):
        # /ei̯/ > /eː/
        word.sub('ei̯', 'eː', description='/ei̯/ > /eː/')

    # /r/ > /ʀ/ (unsure of when, perhaps an areal feature affecting German, Yiddish, Luxembourgish but not Swiss German)
    if word.in_region("East Central Germany"):
        word.sub('r', 'ʀ')
    # /w/ > /ʋ/
    word.sub('w', 'ʋ')

    # Word-final /ɪɡ/ [ɪk] > /ɪç/
    word.sub(r'(?<=[iɪ])[ɡk]$', 'ç', description='Word-final /iɡ/ [ik] > /iç/')

    # /t/ > /ʦ/ before /v~ʋ/
    word.sub('tʰ?(?=[vʋ])', 'ʦ', description='/t/ > /ʦ/ before /ʋ/', uncertain=True)

    # Unstressed /e/ reduces to /ə/
    word.sub('(?<!ˈ)e', 'ə', description='Unstressed /e/ reduces to /ə/')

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

    # Loss of /-ə/ suffix on adjectives
    if word.pos == 'ADJ':
        word.sub('ə$', '', description='Loss of /-ə/ suffix on adjectives')

    return word

def toEastFranconian(word, pos='', regions=[], **kwargs):
    word.set_stage("East Franconian")

    # Loss of final schwa after vowels, fricatives, and all coronal obstruents except /n/
    word.set_rule(
        patterns=[fr'([tdszʃfvxɣ{vowels}][̥̊ː]*)ə$'],
        repls=[r'\1'],
        description='Loss of final schwa after vowels, fricatives and coronal obstruents'
    )

    # /ʋ/ > /v/ [unsure of exact articulation of <w> in East Franconian]
    word.sub('ʋ', 'v', uncertain=True)

    # /x/ > /ç/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'x(?!ˈ?[aɑoɔuʊ])'],
        repls=['ç'], 
        exception=[r'[aɑɒoɔuʊ](ə̯)?[ː̯]*ç'],
        description='/x/ > /ç/ except adjacent to back vowels')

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
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'kʰ?(?![ˈ{vowels}])', 'k', 'ɡ̊?',
                  rf'([{vowels}][ː̯̃]*)s(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)f(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)x(?=ˈ?[{vowels}])',
                  ],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊', r'\1z̥', r'\1v̥', r'\1ɣ̊'],
        description="Binnendeutsche Konsonantenschwächung: obstruents undergo lenition"
    )
    
    # Intervocalic /b̥/ > /β/
    word.sub(rf'([{vowels}][ː̯̃]*)b̥?(?=ˈ?[{vowels}])', r'\1β', description='Intervocalic /b̥/ > /β/')
    # Postvocalic /ɡ̊/ > /x/ after long front vowels
    word.sub(fr'([eɛiɪʏya]ː)ɡ̊(?!ɡ)', r'\1x', description='Postvocalic /ɡ̊/ > /x/ after long front vowels')
    # Final /ç/ is dropped after /i/
    word.sub('(?<=[ɪi])ç$', '', description='Final /ç/ is dropped after /i, ɪ/')

    # (copied from Bavarian)
    # /ə/ dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([{oral_obstruents}][̥̊]?)ə(?=[{plosives.union(nasals).union({"l"})}])', r'\1',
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
    word.sub('(ɡ̊|x|ç)n̩?$', 'ŋ', description='Final /ɡ̊n, xn, çn/ > /ɡ̊ŋ, xŋ, çŋ/ > /ŋ/') 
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
    word.sub('ə$', 'n̩', description='Remaining final schwa merged with syllabic /n/')

    # Intervocalic /d/ > /ɾ/
    word.sub(rf'([{vowels}][ː̯̃]*)d̥?(?=ˈ?[{vowels}])', r'\1ɾ', description='Intervocalic /d/ > /ɾ/')
    
    
    return word

def toStandardGerman(word, pos='', regions=[], **kwargs):

    word.set_stage('Standard German')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/
    word.multisub(
        patterns=['iː(?![ɡ])', 'yːj?', 'uː'],
        repls=['aɪ̯', 'ɔʏ̯', 'aʊ̯'],
        description='Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/'
    )
    word.sub('[eɛ](i̯|j)', 'aɪ̯', description='/ei̯, ɛi̯/ > /aɪ̯/')

    # Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/
    word.sub(r'(?<=[iyu])ə̯', r'ː', description='Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ŋɡ/ simplified to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplified to /ŋ/')

    # /ʋ/ > /v/
    word.sub('ʋ', 'v')

    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # /x/ > /ç/ except adjacent to back vowels
    word.sub(r'x(?!ˈ?[aɑoɔuʊ])', 'ç', exception=[r'[aɑoɔuʊ][ː̯]*ç'], description='/x/ > /ç/ except adjacent to back vowels')

    # Central and northern dialects: /ɡ̊/ merged with /ç/
    word.sub('(?<=[iɪyʏeɛøœ])ɡ̊$', 'ç', description='Non-southern German: /ɡ̊/ merged with /ç/')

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
        exception=['ʁn'],
        description='/ə/ dropped between an oral obstruent and a nasal')
    word.sub(fr'(?<=[{obstruents}])([{nasals.union(liquids)}])$', r'\1̩', description='Final sonorant after obstruent becomes syllabic')

    return word

def toYiddish(word, pos='', regions=[], **kwargs):
    word.set_stage('Yiddish')

    # /ʋ/ > /v/
    word.sub('ʋ', 'v')

    # Loss of final obstruent devoicing
    word.end_rule('final obstruent devoicing')
    word.end_rule('/z/ final devoicing')
    word.sub('[̥̊]', '', description='Loss of final obstruent devoicing')

    # Development of regressive voicing assimilation
    word.set_rule(func=regressiveVoicingAssimilation, exception=[r'[bdɡʣvzʒɣʁɦ][vmnlɫrʀ]'], description='Regressive voicing assimilation')

    # /œ, øː/ and /ʏ, yː/ merged with /ɛ, e:/ and /ɪ, i:/
    word.multisub(
        patterns=['œ', 'øː', 'ʏ', 'yː'],
        repls=['ɛ', 'eː', 'ɪ', 'iː'],
        description='Front rounded vowels /œ, øː/ and /ʏ, yː/ merged with /ɛ, eː/ and /ɪ, iː/'
    )
    
    # /eː/ > /ɛɪ̯/
    word.sub('eː', 'ɛɪ̯')

    # Diphthongization of certain long vowels /iː, uː/ > /aɪ̯, aʊ̯/
    word.multisub(
        patterns=['iː(?![ɡ])', '[uo]ː'],
        repls=['aɪ̯', 'aʊ̯'],
        description='Diphthongization of certain long vowels /iː, uː~oː/ > /aɪ̯, aʊ̯/'
    )

    # /aʊ̯/ > /ɔɪ̯/
    word.sub('aʊ̯', 'ɔɪ̯')

    # Long /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː')

    # Short /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # Final /ə/ is dropped
    word.sub('ə$', '', description='Final /ə/ is dropped')
    # /ə/ dropped between a fricative and stop or nasal
    #word.sub(fr'(?<=[^mnŋ][{obstruents}])ə(?=[{plosives.union(nasals).union({"l"})}])', '', description='/ə/ dropped between a fricative and stop or nasal')
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([^{nasals}][{oral_obstruents}])ə(?=[{plosives.union(nasals).union({"l"})}])', r'\1',
             description='/ə/ dropped between an oral obstruent and a nasal')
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

def toEastCentralGerman(word, pos='', regions=[], **kwargs):
    word.set_stage("East Central German")

    # Centralizing diphthongs simplified to monophthongs
    word.sub('ə̯', '', description='Centralizing diphthongs simplified to monophthongs')

    # /p͡f/ simplified to /f/
    word.sub('p͡f', 'f', description='/p͡f/ simplified to /f/')

    # /l/ darkens to /ɫ/
    word.sub('l', 'ɫ', description='/l/ darkens to /ɫ/')

    return word

def toWymysorys(word, pos='', regions=[], **kwargs):
    word.set_stage("Wymysorys")

    # /ʊ/ > /ʏ/
    word.sub('ʊ', 'ʏ')
    
    # /ɫ/ > /w/
    word.sub('ɫ', 'w')
    
    return word

def toCentralFranconian(word, pos='', regions=[], **kwargs):
    word.set_stage('Central Franconian')

    word.sub('r', 'ʀ')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    # /xs/ becomes geminate /ss/
    word.sub('xs', 'ss', description='/xs/ becomes geminate /ss/')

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

    return word

def toRipuarian(word, pos='', regions=[], **kwargs):
    word.set_stage('Ripuarian')

    word.end_rule('Germanic short vowel laxening')

    # Loss of /-n/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub('n$', '', description='Loss of /-n/ on verbal infinitives')

    # /aʊ̯/ > /aː/ before /m/ (labials?)
    word.sub('aʊ̯(?=m)', 'aː', description='/aʊ̯/ > /aː/ before /m/')
    # elsewhere /aʊ̯/ > /ɔʊ̯/ # TODO really it would have been originally /ɔʊ̯/ before /aʊ̯/; should change in New High German
    word.sub('aʊ̯', 'ɔʊ̯')

    # Word-final /iː, uː/ > /eɪ̯, aʊ̯/
    word.multisub(
        patterns=['iː$', 'uː$'],
        repls=['eɪ̯', 'ɔʊ̯'],
        description='Word-final /iː, uː/ > /eɪ̯, ɔʊ̯/'
    )

    # Mid vowels /ɛː, oː, øː/ raised to /iː, uː, yː/
    word.multisub(patterns=['ɛː', 'oː', 'øː'],
                  repls=['iː', 'uː', 'yː'],
                  description='Mid vowels /ɛː, oː, øː/ raised to /iː, uː, yː/')

    # /yə̯/ > /øː/
    word.sub('yə̯', 'øː')
    # /uə̯, ʊ/ > /oː, o/
    word.sub('uə̯', 'oː')
    word.sub('ʊ(?!̯)', 'o', description='/ʊ/ > /o/')

    # /aː/ merged with /ɑː/
    word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')

    # /ɑː/ > /oː/
    word.sub('ɑː', 'oː')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # Clusters /xt, ʃt/ reduce to /x, ʃ/ in coda (unsure: with compensatory lengthening of previous vowel?)
    word.multisub(
        patterns=[rf'([{vowels}])ː?([xɕʃ])([td]̥?)$', r'([xɕʃ])([td]̥?)$', '̯ː'], 
        repls=[r'\1ː\2', r'\1', '̯'], 
        description='Clusters /xt, ʃt/ reduce to /x, ʃ/ in coda with compensatory lengthening')

    # /ɣ/ > /j/ except after back vowels
    word.multisub(
        patterns=['(?<![nŋ])ɣ(?!$|̊)', 'j([ln])̩'],
        repls=['j', r'j\1'],
        exception=[r'[ɑɒɔouʊ][ː̯]*j(?=ˈ?[{vowels}])'],
        description='/ɣ/ > /j/'
    )
    # Word-final /g/ > /x/
    word.sub('ɡ̊?$', 'x', description='Word-final /g/ > /x/')
    
    # /ɛj, aj/ > /ɛː/
    word.sub('[ɛa]j', 'ɛː', description='/ɛj, aj/ > /ɛː/')

    # /ɪ/ > /e/ except before palatals
    word.sub('ɪ(?![̯ɕj])', 'e', description='/ɪ/ > /e/')

    # /ʏ/ > /œ/
    word.sub('ʏ', 'œ')

    # /iə̯/ > /eː/
    word.sub('iə̯', 'eː', description='/iə̯/ > /eː/')
    
    # /l/ > /ɫ/ in syllable coda
    word.sub_syl(rf'l(?!.*[{vowels}])', r'ɫ', description='/l/ > /ɫ/ in syllable coda')

    # R-vocalization
    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')
    # /aɐ, ɔɐ/ > /aː, ɔː/
    word.sub(r'([aɔo])ɐ', r'\1ː', description='/aɐ, ɔɐ, oɐ/ > /aː, ɔː, oː/')

    # Syllable-final coronals /n, t, d/ become velars /ŋ, ɡ, k/
    word.multisub(
        patterns=['nt$', 'nd̥$'],
        repls=['ŋk', 'ŋɡ̊'],
        syl_type='CLOSED',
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


def toLuxembourgish(word, pos='', regions=[], **kwargs):
    word.set_stage('Luxembourgish')

    # /aʊ̯/ > /aː/
    word.sub('aʊ̯', 'aː')

    # /ʋ/ > /v/~/w/
    word.multisub(
        patterns=[fr'(?<=[{consonants}])ʋ', 'ʋ'],
        repls=[r'w', 'v'],
        description='/ʋ/ > /v/~/w/'
    )

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # /y/ merged with /i/
    word.sub('y', 'i', description='/y/ merged with /i/')

    # Diphthongization of long vowels /iː, uː, oː/ > /æːɪ̯, ɑʊ̯~æːʊ̯, əʊ̯/
    # Unsure, but /uː/ > /æːʊ̯/ seems to occur only before /s/ or word boundary
    word.multisub(
        patterns=['iː', 'uː(?=s|$)', 'uː', 'oː', '[ɛø]ː'],
        repls=['æːɪ̯', 'æːʊ̯', 'ɑʊ̯', 'əʊ̯', 'ɜɪ̯'],
        description='Diphthongization of long vowels /iː, uː, oː, ɛː~øː/ > /æːɪ̯, ɑʊ̯~æːʊ̯, əʊ̯, ɜɪ̯/'
    )

    # /aʊ̯, aɪ̯, yə̯/ > /æːʊ̯, æːɪ̯, əɪ̯/
    word.sub(r'a(?=[ʊɪ]̯)', r'æː', description='/aʊ̯, aɪ̯/ > /æːʊ̯, æːɪ̯/')
    # /iə̯/ > /ɜɪ̯/
    word.sub('iə̯', 'ɜɪ̯', description='/iə̯/ > /ɜɪ̯/')

    # Postvocalic /ʀ/ is lost, lengthens preceding vowel
    word.multisub(
        patterns=[rf'([{vowels}])ː?ʀ', rf'([{vowels}]̯)ʀ'],
        repls=[r'\1ː', r'\1'],
        description='Postvocalic /ʀ/ is lost, lengthens preceding vowel')


    return word

def toRhineFranconian(word, pos='', regions=[], **kwargs):
    word.set_stage('Rhine Franconian')
    
    word.end_rule(id='Germanic short vowel laxening')
    
    # Final /ə/ lost except after nasals
    word.sub('(?<![mnŋ])ə$', '', description='Final /ə/ lost')

    # /aʊ̯/ > /aː/
    word.sub('aʊ̯', 'aː')

    # /y, ʏ, ø, œ/ unrounded and merged with /i, ɪ, e, ɛ/
    word.multisub(
        patterns=['y', 'ʏ', 'ø', 'œ'],
        repls=['i', 'ɪ', 'e', 'ɛ'],
        description='/y, ʏ, ø, œ/ unrounded and merged with /i, ɪ, e, ɛ/'
    )

    # /uː/ > /aʊ̯/
    word.sub('uː', 'aʊ̯')
    # /iː/ > /ɛɪ̯/ > /aɪ̯/
    word.sub('iː', 'ɛɪ̯')
    word.sub('ɛ(ɪ̯|j)', 'aɪ̯', description='/ɛɪ̯/ > /aɪ̯/')

    # /iə̯, uə̯/ > /iː, uː/
    word.multisub(
        patterns=['iə̯', 'uə̯'],
        repls=['iː', 'uː'],
        description='/iə̯, uə̯/ > /iː, uː/'
    )

    # Loss of word-final /n/ after vowels
    word.sub(rf'([{vowels}][ː̯̃]*)n$', r'\1', description='Loss of word-final /n/ after vowels')
    
    # Medial /nd/ reduced to /n/
    word.sub('nd(?!̥?$)', 'n', description='') 

    # /z/ > /s/
    word.sub('z̥?', 's', description='/z/ > /s/')

    # Final /ŋɡ̊/ > /ŋ/
    word.sub('ŋɡ̊?$', 'ŋ', description='Final /ŋɡ/ > /ŋ/')
    
    # Initial /k/ acquires aspiration
    if not word.in_region('Pennsylvania'):
        word.sub('^k(?!n)', 'kʰ', description='Initial /k/ acquires aspiration')

    # Binnendeutsche Konsonantenschwächung: all plosives become (voiceless) lenes
    word.multisub(
        patterns=['p', 't', 'k(?!ʰ)',
                  rf'([{vowels}][ː̯̃]*)s(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)f(?=ˈ?[{vowels}])',
                  rf'([{vowels}][ː̯̃]*)x(?=ˈ?[{vowels}])',
                  ],
        repls=['b', 'd', 'ɡ', r'\1z̥', r'\1v̥', r'\1ɣ̊'],
        description="Binnendeutsche Konsonantenschwächung: obstruents undergo lenition"
    )

    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ʀ/')

    return word


def toPfaelzisch(word, pos='', regions=[], **kwargs):
    word.set_stage('Palatine German (Pfälzisch)')
    
    word.sub('ɑː', 'ɔː')

    if word.in_region('Pennsylvania'):
        word.set_stage('Pennsylvania German')
        # /aː/ merged with /ɑː/
        word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')
        
        # /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː', description='/ɑː/ > /ɔː/')
        
        # Short /ɑ/ > /a/
        word.sub('ɑ', 'a')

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
    word.sub('ʊ(?!̯)', 'u', description='/ʊ/ > /u/')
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

    return word

def toHessian(word, pos='', regions=[], **kwargs):
    word.set_stage('Hessian')

    word.sub('aʊ̯', 'au̯')
    #word.sub('aɪ̯', 'oi̯')
    #word.sub('aɪ̯', 'ai̯')
    word.sub('ɪ', 'i') # TODO should maybe have never become lax in the first place, same with ʊ
    word.sub(rf'([^{vowels}ː])ɐ', r'\1æ̆')
    # Short /ɑ/ > /a/ except before nasals
    word.sub('ɑ(?![ːmnŋ])', 'a', description='Short /ɑ/ > /a/ except before nasals')
    
    # /ʊ, ɔ/ > /o/
    word.sub('[ʊɔ](?!̯)', 'o', description='/ʊ, ɔ/ > /o/')
    # /o/ > /ɔ/ before /r/
    word.sub('o(?=[rʀɐ]|æ̆)', 'ɔ', description='/o/ > /ɔ/ before /r/')
    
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

def toBavarian(word, pos='', regions=[], **kwargs):
    word.set_stage('Bavarian')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    # Bavarian diphthong shifts
    word.multisub(
        patterns=['ei̯', 'ao̯', 'uo̯', 'yə̯|io̯'],
        repls=['oɐ̯', 'ou̯', 'uɐ̯', 'iɐ̯'],
        description='Bavarian diphthong shifts: /ei̯, ao̯, uo̯, yə̯~io̯/ - /oɐ̯, ou̯, uɐ̯, iɐ̯/'
    )

    # /yː, ø(ː)/ unrounded and merged with /i, e~ɛ/
    word.multisub(
        patterns=['yː', 'øː', 'ø'],
        repls=['iː', 'eː', 'e'],
        description='/yː, ø(ː)/ unrounded and merged with /i, e/'
    )
    
    # /ɛ/ merged with /e/
    word.sub('ɛ', 'e', description='/ɛ/ merged with /e/')

    # Short /y/ merges with /i/
    word.sub('y', 'i', description='Short /y/ merges with /i/')

    # Long high vowels become diphthongs
    word.multisub(
        patterns=['iː(?![ɡ])', 'uː'],
        repls=['ai̯', 'au̯'],
        description='Long vowels become diphthongs: /iː, uː/ > /ai̯, au̯/'
    )

    # Voiceless (fortis) /p, t, k/ and voiced (lenis) plosives /b, d, g/ merged as /b̥, d̥, ɡ̊/
    # Exception is word-initial /k/ when a vowel follows
    word.multisub(
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'^kʰ?(?![ˈ{vowels}])', '(?<!^)k', 'ɡ̊?'],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊'],
        description="Voiceless (fortis) /p, t, k/ and voiced (lenis) plosives /b, d, g/ merged as /b̥, d̥, ɡ̊/"
    )
    # Initial /k/ is aspirated
    word.sub('^kʰ?', 'kʰ', description='Initial /k/ is aspirated')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants)+['b̥', 'd̥', 'ɡ̊'], description='Loss of gemination')


    # /ə/ dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(obstruents) - set(nasals))
    word.sub(fr'([{oral_obstruents}][̥̊]?)ə(?=[{plosives.union(nasals).union({"l"})}])', r'\1',
             description='/ə/ dropped between an oral obstruent and a sonorant')
    # Final /ɡ̊n/ > /ɡ̊ŋ/ > /ŋ/
    word.sub('ɡ̊n̩?$', 'ŋ', description='Final /ɡ̊n/ > /ɡ̊ŋ/ > /ŋ/') 
    # Final /b̥n/ > /b̥m/ > /m/
    word.sub('b̥n̩?$', 'm', description='Final /b̥n/ > /b̥m/ > /m/') 
    word.sub(fr'([{obstruents}][̥̊]?)([{nasals.union(liquids)}])$', r'\1\2̩', description='Final sonorant after obstruent becomes syllabic')
    # /nf/ > /mf/
    word.sub('nf', 'mf')

    # Loss of word-final /n/ after vowels
    word.sub(rf'([{vowels}][ː̯̃]*)n$', r'\1', description='Loss of word-final /n/ after vowels')

    # Postvocalic (but not intervocalic) /r/ is vocalized to /a/
    word.transform(GermanRVocalization, target='a', description=f'Postvocalic /r/ is vocalized to /a/')

    # /l/ > /j/ in syllable coda
    word.sub_syl(rf'([{vowels}][ː̯]?)l+', r'\1j', syl_type='CLOSED', description='/l/ > /j/ in syllable coda')

    # /ɒj/ > /oj/
    word.sub('ɒj', 'oj')

    return word

def toAlemannic(word, pos='', regions=[], **kwargs):
    word.set_stage('Alemannic')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    # /mb/ simplifies to /mm/
    word.sub(r'mb[̥̊]?', 'mm', description='/mb/ simplifies to /mm/')

    # /uo̯/ > /uə̯/
    word.multisub(
        patterns=['uo̯'],
        repls=['uə̯'],
        description='/uo̯/ reduced to /uə̯/'
    )

    # /ou̯/ > /au̯/
    word.sub('ou̯', 'au̯')

    return word

def toSwabian(word, pos='', regions=[], **kwargs):
    word.set_stage('Swabian')

    # /ɒ/ > /a/ # TODO would be better if it had never become /ɒ/ in Swabian in the first place
    word.sub('ɒ', 'a')

    # /io̯/ > /iə̯/
    word.multisub(
        patterns=['io̯'],
        repls=['iə̯'],
        description='/io̯/ reduced to /iə̯/'
    )

    # /ei̯/ > /ɔe̯/ # TODO skip /ei̯/ ? makes more sense that it went directly from /ɑi̯/ to /ɔe̯/
    word.sub('ei̯', 'ɔe̯')


    # /œ, øː/ and /ʏ, yː/ merged with /ɛ, e:/ and /ɪ, i:/ (shared with Yiddish)
    word.multisub(
        patterns=['œ', 'øː', 'ʏ', 'yː'],
        repls=['ɛ', 'eː', 'ɪ', 'iː'],
        description='Front rounded vowels /œ, øː/ and /ʏ, yː/ merged with /ɛ, eː/ and /ɪ, iː/'
    )

    # /iː, eː/ > /ae̯/
    word.sub(rf'[ie]ː(?![{vowels}]|[ɡ])', 'ae̯', description='/iː, eː/ > /ae̯/')

    # Voicing distinction lost on stops; all become voiced/lenis
    word.multisub(
        patterns=['p|b̥', 't|d̥', 'k|ɡ̊'],
        repls=['b', 'd', 'ɡ'],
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

    return word

def toAlsatian(word, pos='', regions=[], **kwargs):
    word.set_stage('Alsatian')

    # Loss of /-n/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub('n$', '', description='Loss of /-n/ on verbal infinitives')

    # /ɒː/ > /oː/
    word.sub('ɒː', 'oː')

    # /uː/ > /yː/
    word.sub('uː', 'yː')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # /r/ > /ʁ/
    word.sub('r', 'ʁ')

    return word

def toSwissGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Swiss German')

    # /io̯, iu̯/ > /yː/
    word.sub('i[ou]̯', 'yː')

    # Short /e, i/ round to /ø, y/ adjacent to /ʋ/
    word.multisub(
        patterns=[r'(ʋˈ?)e(?!ː|r)', r'(ʋˈ?)i(?!ː|r)'],
        repls=[r'\1ø', r'\1y'],
        description='Short /e, i/ round to /ø, y/ adjacent to /ʋ/'
    )

    # /k͡x~x/ > /χ/
    word.sub('(k͡)?x+', 'χ', description='/k͡x~x/ > /χ/')

    # All initial fricatives become lenis
    word.multisub(
        patterns=['^f', '^s', '^ʃ', '^χ',],
        repls=['v̥', 'z̥', 'ʒ̊', 'ɣ̊'],
        description='All initial fricatives become lenis'
    )

    # Fortis-lenis distinction surfaces as geminate-singleton distinction
    # Except word-initial fricatives, which are always lenes (singletons)
    word.multisub(
        patterns=[
            rf'([^{vowels}̯])ː',
            rf'([^{vowels}̯])\1',
            rf'([ptk])(?![ː͡])',
            rf'([^͡])([fsʃχ])(?!ː)',
            ],
        repls=[r'\1', r'\1', r'\1ː', r'\1\2ː'],
        description='Fortis-lenis distinction surfaces as geminate-singleton distinction'
    )

    # /ɛ/ > /æ/
    word.sub('ɛ', 'æ')
    # /ei̯/ > /æi̯/
    word.sub('ei̯', 'æi̯')

    # Loss of /-n/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub('n$', '', description='Loss of /-n/ on verbal infinitives')

    return word

# Define regions
UpperGermany = Region(name='Upper Germany')
Switzerland = Region(name='Switzerland', macroregion=UpperGermany)
CentralGermany = Region(name='Central Germany')
EastCentralGermany = Region(name='East Central Germany', macroregion=CentralGermany)
WestCentralGermany = Region(name='West Central Germany', macroregion=CentralGermany)
NorthRhine = Region(name='North Rhine', macroregion=WestCentralGermany)
SouthRhine = Region(name='South Rhine', macroregion=WestCentralGermany)
Pennsylvania = Region(name='Pennsylvania', macroregion=SouthRhine)

# Define lects
OldHighGerman = Lect(
    name = "Old High German",
    ancestor = ProtoWestGermanic,
    innovations = [toHighGerman],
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
    regions = [UpperGermany]
)

Bavarian = Lect(
    name = "Bavarian",
    ancestor = EarlyNewHighGerman,
    innovations = [toBavarian],
    regions = [UpperGermany]
)

EastFranconian = Lect(
    name = "East Franconian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toEastFranconian],
    regions = [UpperGermany]
)

StandardGerman = Lect(
    name = "Standard German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toStandardGerman],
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
    innovations = [toWymysorys]
)

Luxembourgish = Lect(
    name = "Luxembourgish",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toLuxembourgish],
    regions = [NorthRhine]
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
