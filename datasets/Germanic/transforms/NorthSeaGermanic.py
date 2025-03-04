from collections import defaultdict
import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from phonUtils.initPhoneData import fricatives, nasals, obstruents, liquids
from phonUtils.phonTransforms import finalDevoicing, degeminate
from histphon.reconstruction import Lect, Region
from histphon.constants import vowels, consonants
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import ProtoWestGermanic

def toIngvaeonic(word, pos='', regions=[], **kwargs):
    word.set_stage('North Sea Germanic')

    # TODO this is copied from where it originally was within West Germanic stage, need to adapt to specific Ingvaeonic or Anglo-Frisian + Low German umlaut
    # Germanic allophonic umlaut: /ɑ, o, u, ɑu̯/ > [æ, ø, y, øy̯] when /i~j/ follow in the next syllable'
    word.set_rule(
        patterns=[
            rf'ɑ(?=ː?[{consonants}]*(i(?!̯)|j))',
            rf'ɔ(?=ː?[{consonants}]*(i(?!̯)|j))',
            rf'u(?=ː?[{consonants}]*(i(?!̯)|j))',
            rf'ɑu̯(?=[{consonants}]*(i(?!̯)|j))'
            ],
        repls=['e', 'ø', 'y', 'øy̯'],
        id='Germanic umlaut',
        immediate=True,
        description='Germanic allophonic umlaut: /ɑ, o, u/ > [æ, ø, y] when /i~j/ follow in the next syllable'
    )

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    # /o/ > /u/ adjacent to /w/
    word.multisub(
        patterns=[r'w(ˈ?)o(?!r)', 'ow'],
        repls=[r'w\1u', 'uw'],
        description='/o/ > /u/ adjacent to /w/'
    )

    return word

def toLowGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Old Saxon')

    # Loss of /-u/ suffix (seemingly only after coronals/dentals?)
    word.sub(rf'([{vowels}].*[tdθð])uː?$', r'\1', description='Loss of /-u/ suffix')

    # Diphthongs monophthongize /ɑi̯, ɑu̯, iu̯, eu̯/ > /eː, oː, yː, eː/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯', 'iu̯', 'eu̯', 'øy̯'],
        repls=['eː', 'oː', 'yː', 'eː', 'øː'],
        description='/ɑi̯, ɑu̯, iu̯, eu̯, øy̯/ > /eː, oː, yː, eː, øː/'
    )

    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː')

    # /θ/ > /d/
    word.sub('θ', 'd')

    # /β/ > /v/
    word.sub('β', 'v')

    # Final obstruent devoicing (fricatives first, later stops)
    devoice_map = defaultdict(lambda x: x+'̥')
    devoice_map['ɡ'] = 'ɡ̊'
    devoice_map['ɣ'] = 'ɣ̊'
    word.set_rule(finalDevoicing,
                  phones=['v', 'z', 'ɣ'],
                  devoice_dict=devoice_map,
                  id='final devoicing stage 1',
                  description='Final obstruent devoicing (first stage: fricatives)')

    # MIDDLE LOW GERMAN
    word.set_stage('Middle Low German')

    # /hw/ > /w/
    word.sub('hw', 'w')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{consonants}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # Voiceless sonorants merge with voiced equivalents
    word.sub(r'(?<=[lrn])̥', '', description='Voiceless sonorants merge with voiced equivalents')

    # /sk, sʧ(i)/ > /ʃ/
    if word.in_region('Westphalia'):
        # Westphalia: syllable onset > /ʃ/, /ʃk/ elsewhere
        word.sub_syl(rf'^sk', 'ʃ', syl_type='ALL', description='/sk/ > /ʃ/ in syllable onset')
        word.sub(rf'sk', 'ʃk', description='/sk/ > /ʃk/ in syllable coda')

        # Westphalia: /w/ > /v/ except as non-initial component of clusters, where it becomes /ʋ/
        word.sub_syl(rf'(?<=[{consonants}])w', 'ʋ', syl_type='ALL', description='Westphalia: /w/ > /ʋ/ within clusters')
        word.sub('w', 'v')

    # East Frisian: /sk/ remains unchanged
    # /w/ after consonants remains unchanged
    elif word.in_region('East Frisia'):
        word.sub(rf'(?<![{consonants}])w', 'v', description='/w/ > /v/')

    else:
        word.sub(rf'sk(i(ˈ?[{vowels}]|$))?', 'ʃ', description='/sk/ > /ʃ/')

        # /w/ > /v/
        word.sub('w', 'v')

    # Unstressed vowels reduce to /ə/ (copied from Dutch)
    word.multisub(
        patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    # Double /ɣɣ/ undergoes fortition to /ɡɡ/
    word.sub('ɣɣ', 'ɡɡ', description='Fortition: /ɣɣ/ > /ɡɡ/')

    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{vowels}])ː?hə?', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')

    # Schwa deletes between two consonants
    word.sub(fr'([{consonants}])ə(?=[{consonants}])', r'\1',
             exception=[rf'[{consonants}]r$'],
             description='Schwa deletes between two consonants')
    # Contrarily, schwa inserted between a consonant and word-final /r/
    word.set_rule(patterns=[fr'([{consonants}])r$'], repls=[r'\1ər'], description='Schwa inserted between a consonant and word-final /r/')
    # Sonorant consonant then becomes syllabic
    sonorant_consonants = nasals.union(liquids)
    word.set_rule(
        patterns=[fr'(?<=[{obstruents}mnŋ])([{sonorant_consonants}])$'],
        repls=[r'\1̩'],
        description='Final sonorant after an obstruent becomes syllabic'
        )

    if not word.in_region('Schleswig'): # 'Westphalia'
        word.set_rule(finalDevoicing,
                    phones=['b', 'd', 'ɡ'],
                    devoice_dict=devoice_map,
                    id='final devoicing stage 2',
                    description='Final obstruent devoicing (second stage: stops)')

    # MODERN LOW GERMAN
    word.set_stage('Modern Low German')


    if not word.in_region('Eastphalia'):
        # Final /ə/ is dropped and blocks final devoicing from occurring, as if the /ə/ were still present
        # Lengthens preceding vowel
        word.end_rule('/z/ final devoicing')
        word.end_rule('final devoicing stage 1')
        if word.in_region('Westphalia'):
            # Final /ə/ is dropped in nouns whose stem ends in a voiceless consonant
            if 'NOUN' in pos:
                word.sub(rf'([{vowels}]ː?[bdɡvðzɣ])ə$', r'\1',
                         uncertain=True,
                         description='Final /ə/ is dropped in nouns whose stem ends in a voiced consonant')
            else:
                # on non-nouns (adjectives, numerals) final /ə/ is dropped across the board (unsure)
                word.sub('ə$', '', 'Final /ə/ is dropped', uncertain=True)
        else:
            if not word.in_region('Schleswig'): # Northern Low Saxon never had stage 2
                word.end_rule('final devoicing stage 2')
            word.multisub( #
                patterns=[
                    rf'([{vowels}])(.̯)?([ptkfθsxχmnŋlr]+)ə$',
                    rf'([{vowels}])(.̯)?([bdɡvðzɣ]+)ə$',
                ],
                repls=[r'\1ː\2\3', r'\1ː\2\3'],
                description='Final /ə/ is dropped with compensatory lengthening of preceding vowel'
            )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', illegal_onset=['ŋ'], description='Short vowels in stressed open syllables become long')

    # Intervocalic /nd/ > /nn/
    word.sub(fr'nd(?=[{vowels}n])', 'nn')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # Lengthening of vowels before /r/ + dental consonant (shared with Dutch)
    word.sub(rf'([{vowels}])r([tdn])', r'\1ːr\2', description='Lengthening of vowels before /r/ + dental consonant')

    # /ŋɡ/ > /ŋ/ (when?)
    word.sub(fr'ŋ[ɡk]̊?(?=$|[{vowels}r])', 'ŋ', description='/ŋɡ, ŋk/ > /ŋ/')

    # Northern Low Saxon and East Low German
    if not word.in_region('Westphalia', 'Eastphalia', 'East Frisia'):
        # Allophonic aspiration of voiceless stops before stressed syllables
        # No aspiration in Westphalian or Eastphalian or East Frisian
        word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    if not word.in_region('Westphalia', 'Eastphalia'):
        # /s/ > /z/ in syllable onset unless followed by another consonant
        word.sub_syl(f'^s(?!{[consonants]})', 'z', syl_type='ALL', description='/s/ > /z/ in syllable onset')

        # /ɣ/ > /ɡ/ in syllable onset
        word.sub_syl('^ɣ', 'ɡ', syl_type='ALL', description='/ɣ/ > /ɡ/ in syllable onset')

    # /ɣ/ palatalizes to /ç/ following front vowels
    word.sub(r'([iyɪʏeɛøœ][̯ː]?)ɣ̊?', r'\1ç', description='/ɣ/ palatalizes to /ç/ following front vowels')

    # Northern Low Saxon: voiceless consonants following stressed vowels become voiced (as in Danish)
    if word.in_region('Schleswig'):
        word.multisub(
                patterns=[
                        rf'([{vowels}]ː?([{vowels}]̯)?)p',
                        rf'([{vowels}]ː?([{vowels}]̯)?x?)t',
                        rf'([{vowels}]ː?([{vowels}]̯)?)k',
                        ],
                repls=[r'\1b', r'\1d', r'\1ɡ'],
                description='Lenition: /p, t, k/ following stressed vowels > /b, d, ɡ/'
            )

    # Westphalian
    if word.in_region('Westphalia'):
        # /ɣ/ > /x/ in syllable onset
        word.sub_syl('^ɣ|ɣ̊', 'x', syl_type='ALL', description='Westphalia: /ɣ/ merged with /x/')

        # /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː')

    # Diphthongization of long mid vowels
    elif word.in_region('East Frisia'):
        # /øː/ > /œy̯/
        word.sub('øː', 'œy̯')

    else:
        # /øː/ > /ɔʏ̯/
        word.sub('øː', 'ɔʏ̯')

    # Eastphalian
    if word.in_region('Eastphalia'):
        # /oː, eː/ > /eo̯, ɛɪ̯/
        word.multisub(
            patterns=['oː', 'eː'],
            repls=['eo̯', 'ɛɪ̯'],
            description='/oː, eː/ > /eo̯, ɛɪ̯/'
        )
        # /ɑː/ > /ɒː/
        word.sub('ɑː', 'ɒː')

    else:
        # /oː, eː/ > /aʊ̯, aɪ̯/
        word.multisub(
            patterns=['oː', 'eː'],
            repls=['aʊ̯', 'aɪ̯'],
            description='/oː, eː/ > /aʊ̯, aɪ̯/'
        )

        if word.in_region('East Frisia'):
            # /ɑː/ > /ɒː/
            word.sub('ɑː', 'ɒː')
            # Final /iː/ > /eɪ̯/
            word.sub('iː$', 'eɪ̯')

        else:
            # /ɑː/ > /oː/
            word.sub('ɑː', 'oː')

            # /s/ > /ʃ/ in syllable onset when followed by another consonant
            word.sub_syl(f'^s(?={[consonants]})', 'ʃ', syl_type='ALL', description='/s/ > /ʃ/ in syllable onset before another consonant')

    # East Low German: /aɪ̯/ > /ae̯/
    if word.in_region('NortheastGermany'):
        word.sub('aɪ̯', 'ae̯')
    # East Frisian: /aɪ̯/ > /æɪ̯/
    elif word.in_region('East Frisia'):
        word.sub('aɪ̯', 'æɪ̯')

    # Short vowels lower/laxen
    word.set_rule(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'ɑ(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ', 'a'],
        id='Germanic short vowel laxening',
        description='Short vowels laxen and/or lower'
    )

    # Postvocalic /r/ is vocalized to /ɐ̯/ (/æ/ in East Low German)
    if word.in_region('NortheastGermany'):
        target = 'æ'
    else:
        target = 'ɐ'
    word.multisub(
        patterns=['ərə?', rf'([{vowels}][ː̯]?)rə?'],
        repls=[target, rf'\1{target}'],
        description=f'Postvocalic /r/ is vocalized to /{target}/')

    return word

def toAngloFrisian(word, pos='', regions=[], **kwargs):
    word.set_stage('Anglo-Frisian')

    # Ingvaeonic nasal spirant law: Loss of nasals before fricatives
    # with nasalization and compensatory lengthening of the preceding vowel
    word.sub(fr'ː?[{nasals}]([{fricatives}])', r'̃ː\1', description='Ingvaeonic nasal spirant law: Loss of nasals before fricatives with nasalization and compensatory lengthening of the preceding vowel')

    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # First Anglo-Frisian /ɑ/-fronting
    # <ā> /ɑː/ fronted to /æː/ unless followed by /m, n/
    word.sub('ɑː(?![mn])', 'æː', description='First Anglo-Frisian /ɑ/-fronting: /ɑː/ > /æː/')

    # Anglo-Frisian "brightening" of /ɑ/ > /æ/
    # unless followed by a geminate, by a back vowel in the next syllable, or a nasal
    # NB: needs to apply at least twice (for "ash")
    for i in range(2):
        word.multisub(
            patterns=[rf'ɑ(?!$|ː?([{consonants}]*([ɑoɔuʊ]))|.̯|[̃mnŋ])'],
            repls=['æ'],
            exception=[rf'(æː?([{consonants}])\2)', 'æː?[mnŋ]'],
            description='Anglo-Frisian brightening: /ɑ, ɑː/ > /æ, æː/')

    # /ɑ̃ː, ɑːN/ merged with /õː, oːN/
    word.multisub(
        patterns=['ɑ̃ː', r'ɑː([mnŋ])'],
        repls=['õː', r'oː\1'],
        description='/ɑ̃ː, ɑːN/ merged with /õː, oːN/')

    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{vowels}]+̃?)ː(?!̯)', r'\1', description='Long vowels are shortened in unstressed syllables')

    # # Subsequent loss of word-final /æ/, /ɑ/ and /ɑ̃/
    # # This must follow Anglo-Frisian brightening because these vowels condition it in some words
    # word.sub('(æ|ɑ̃?)$', '',
    #          #exception=[rf'[{consonants}wj]{3,}$'], # blocked where it would produce an illegal final consonant cluster
    #          exception=[rf'[wŋ][lɡ]$'], # blocked where it would produce an illegal final consonant cluster
    #          description='Loss of word-final /æ/, /ɑ/ and /ɑ̃/')

    # /uw/ > /uː/
    word.sub_syl('uw+', 'uː', syl_type='ALL', description='/uw/ > /uː/')

    # /ɔː/ > /oː/
    word.sub('ˈɔː', 'ˈoː', description='/ɔː/ > /oː/')

    # Intervocalic /θ, s/ > /ð, z/
    word.set_rule(
        patterns=[rf'([{vowels}][̯̃ː]*r?)θ(?=ˈ?[{vowels}])', rf'([{vowels}][̯̃ː]*r?)s(?=ˈ?[{vowels}])', 'z̥'],
        repls=[r'\1ð', r'\1z', 's'],
        exception=['rz'],
        id='Intervocalic fricative voicing',
        description='Intervocalic /θ, s/ > /ð, z/'
    )

    # /lθ, θl/ > /ld, dl/
    word.multisub(
        patterns=['lθ', 'θl'],
        repls=['ld', 'dl'],
        description='/lθ, θl/ > /ld, dl/'
    )

    # /jj/ > /j/
    word.sub('jj', 'j')

    return word

def toOldFrisian(word, pos='', **kwargs):
    word.set_stage('Old Frisian')
    word.end_rule('Germanic umlaut')
    word.end_rule('/z/ final devoicing')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # Loss of final /-n/ in verbal infinitives
    if 'VERB' in word.pos:
        word.sub(r'(?<!t)j([ɑa])n', r'\1n', 'Infinitival /-jan/ suffix simplifies to /-an/') # except after /t/ ? hatian
        word.sub('(?<!ː)n$', '', description='Loss of final /-n/ in verbal infinitives')

    # Loss of voiceless sonorants
    word.sub('(?<=[lrn])̥', '', description='Loss of voiceless sonorants')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ær/ > /ar/
    word.sub('ær(?![mn])', 'ar')

    # /æ/ > /e/
    word.sub('æ', 'e', description='/æ/ > /e/')

    # /eu̯/ > /i̯aː/
    word.sub('eu̯', 'i̯aː')
    # /ew/ > /i̯uː/
    word.sub('ew', 'i̯uː')
    # /ɑu̯/ > /ɑː/
    word.sub('[ɑa]u̯', 'aː')
    # /ɑi̯/ > /ɛː/
    word.sub('[ɑa]i̯', 'ɛː')
    # Front rounded vowels are unrounded /øː, yː/ > /eː, iː/
    word.multisub(
        patterns=['øː', 'yː', 'øy̯', 'y',],
        repls=['eː', 'iː', 'ɛi̯', 'e',],
        description='Front rounded vowels are unrounded /øː, yː, øy̯, y/ > /eː, iː, ɛi̯, e/'
    )
    word.sub('ɛi̯', 'ɛː')

    # Short /e/ and /i/ undergo "breaking" to /iu/ before /xx/, /xs/, /xt/
    word.sub(r'(ˈ?)[ei](?=x[xst])', r'j\1u', description='Short /e/ and /i/ undergo "breaking" to /iu/ before /xx/, /xs/, /xt/')

    # /ββ, ɣɣ/ > /bb, ɡɡ/
    word.sub('ββ', 'bb')
    word.sub('ɣɣ', 'ɡɡ')

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{vowels}][̯̃ː]*)[fβv](?=ˈ?[{vowels}])', r'^[fβv]', rf'[fβv](?=$|[{consonants}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # /k, ɣ/ palatalize to /ʦ, j/ adjacent to (stressed) front vowels
    word.set_rule(
        patterns=[r'ɣ+(?=ˈ[eɛiɪyʏj])',
                  r'(?<!s)k+(?=ˈ[iɪyj])',
                  r'([eɛiɪyʏj]̯?ː?)ɣ+(?=$)',
                  r'([eɛiɪyʏj]̯?ː?)ɣ+(?!̥)',
                  ],
        repls=['j', 'ʦ', r'\1j', r'\1j'],
        description='/k, ɣ/ palatalize to /ʦ, j/ adjacent to front vowels'
    )

    # Loss of /-i/ suffix on nouns
    if 'NOUN' in word.pos:
        word.sub('(?<!ˈ)i$', '', description='Loss of /-i/ suffix')

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{vowels}](?!ː|(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    # Initial /ɣ/ > /ɡ/ (not in East Frisian)
    if not word.in_region('East Frisia'):
        word.sub('^ɣ', 'ɡ', description='Initial /ɣ/ > /ɡ/')
    # Final /ɣ/ > [ɣ̥]
    word.set_rule(patterns=['ɣ$'], repls=['ɣ̥'], description='Final /ɣ/ > [ɣ̥]')

    # /e, ɔ/ lengthen before /r, l/ plus /n, d, ð/
    word.sub(fr'([eɔ])(?=[lr][ndð])', r'\1ː', description='/e, ɔ/ lengthen before /r, l/ plus dental consonant')

    # Late Old Frisian
    word.set_stage("Late Old Frisian")

    # /o, e/ > /ɔː, eː/ before /r, l/ plus dental
    word.multisub(
        patterns=["o(?=[rl]s?[tdðθn])", "e(?=[rl]s?[tdðθn])"],
        repls=['ɔː', 'eː'],
        syl_type='ALL',
        description='/o, e/ > /ɔː, eː/ before /r, l/ plus dental'
    )

    return word

def toMiddleFrisian(word, pos='', **kwargs):
    word.set_stage('Middle Frisian')
    # Initial /h/ lost before sonorants
    word.sub('h(?=[nrlw])', '', description='Initial /h/ lost before sonorants')

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if word.pos in 'VERB':
        word.sub('ən$', 'ə', description='Verbal /-ən/ suffix reduces to /-ə/')

    # Stressed vowels lengthen in open syllables (East Frisia only?)
    if word.in_region('East Frisia'):
        word.sub_syl(
            rf'(ˈ[{vowels}])(?!ː|.?̯)',
            r'\1ː',
            syl_type='OPEN',
            g_open=False,
            description='Stressed vowels lengthen in open syllables')


    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')
    # Non-initial single /ɡ/ > /ɣ/
    word.sub(r'([^ŋ])ɡ', r'\1ɣ', description='Non-initial single /ɡ/ > /ɣ/')

    if word.in_region('North Frisia'):
        word.sub('aː', 'oː')
        word.sub_syl(rf'ˈa(?!ː|.?̯)', 'ˈaː', syl_type='OPEN', illegal_coda=['x'], description='Stressed /a/ lengthens in open syllables')

    word.set_stage('Modern Frisian')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    if not word.in_region('West Frisia'):
    # East + North Frisian
        word.sub('eu̯', 'iː')

    # /θ/ > /t/ initially, /d/ elsewhere
    # Except in pronouns, articles, > /d/
    if 'PRON' not in word.pos:
        word.sub('^θ', 't', description='/θ/ > /t/ initially')
    else:
        word.sub('^θ', 'd', description='Initial /θ/ > /d/ in pronouns')
    if not word.in_region('North Frisia'):
        word.sub('ðər', 'r', description='/ðər/ reduces to /r/')
        
        # /ð/ > /d/
        word.sub('θ', 'd', description='Non-initial /θ/ > /d/')
        word.sub('ð', 'd')
        
        # /ʣ/ > /z/
        word.sub('ʣ', 'z')

    return word

def toWestFrisian(word, pos='', regions=[], **kwargs):
    word.set_stage("West Frisian")

    word.multisub(
        patterns=['^w', 'w'],
        repls=['ʋ', 'v'],
        description='/w/ > /ʋ~v/'
    )

    # /r/ lost before coronals /n, s, t, d/
    word.sub('r(?=[nstd])', '', description='/r/ lost before coronals /n, s, t, d/')

    # /al/ > /ɔː/ before another consonant
    word.sub(fr'al(?=[{consonants}])', 'ɔː', description='/al/ > /ɔː/ before another consonant')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?![ː̯])',
                rf'o(?!ː)',
                rf'e(?!ː)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ',],
        description='Short vowels laxen'
    )

    # /iː/ shortens before /n/ but does not laxen
    word.sub('iː(?=n)', 'i', description='/iː/ shortens before /n/')

    word.sub('i̯aː', 'iə̯')
    # Long vowels break into diphthongs
    word.multisub(
        patterns=['[ɛe]ː', '(?<!̯)aː(?!j)', 'oː'],
        repls=['iə̯', 'ɪə̯', 'uə̯'],
        description='Long vowels break into diphthongs'
    )

    # /ej/ > /ɛi̯/
    word.sub('[eɛ]j', 'ɛi̯')

    # /x/ > /χ/
    word.sub('x', 'χ')

    # /t/ > /ʦ/ before /j/
    word.sub('tj', 'ʦj', description='/t/ > /ʦ/ before /j/')

    return word

def toSaterlandFrisian(word, pos='', regions=[], **kwargs):
    word.set_stage("Saterland Frisian")
    word.sub('ð', 'd')

    # /oː, i̯aː/ > /uː, iː/ before /r/
    word.sub('oː(?=r)', 'uː', description='/oː/ > /uː/ before /r/')
    word.sub('i̯aː(?=r)', 'iː', description='/i̯aː/ > /iː/ before /r/')
    
    # /i̯aː, i̯uː/ > /jaː, juː/
    word.multisub(
        patterns=[r'(ˈ)?i̯aː', r'(ˈ)?i̯uː'],
        repls=[r'j\1aː', r'j\1uː'],
        description='/i̯aː, i̯uː/ > /jaː, juː/'
    )
    # /ɛj/ > /aːi̯/
    word.sub('ej', 'aːi̯')

    # /r/ lost before /d, t/
    word.sub('r(?=[td])', '', description='/r/ lost before /d, t/')
    # /r/ > /d/ before /n/
    word.sub('r(?=n)', 'd', description='/r/ > /d/ before /n/')
    # Schwa epenthesis between /d/ and /n/
    # /rn/ > /rən/ > /dən/
    word.sub('dn', 'dən', description='Schwa epenthesis between /d/ and /n/')

    # /ɔː~oː, eː/ diphthongize to /oːu̯, ɛɪ̯/
    word.sub('[oɔ]ː(?![ŋr])', 'oːu̯', description='/ɔː, oː/ > /oːu̯/')
    word.sub('eː', 'ɛɪ̯')

    # /aː/ > /oː/
    word.sub('aː(?!i̯|j)', 'oː', description='/aː/ > /oː/')
    
    # /dj/ > /j/
    word.sub('dj', 'j')

    word.sub('[ʧʦ]', 's')
    word.sub('w', 'v')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?![ː̯])',
                rf'o(?!ː)',
                rf'e(?!ː)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ',],
        description='Short vowels laxen'
    )

    return word

def toNorthFrisian(word, pos='', regions=[], **kwargs):
    word.set_stage("North Frisian")
    word.end_rule('Intervocalic fricative voicing')
    if 'ADJ' in word.pos:
        word.sub('ə$', '', description='Adjectives lose /-ə/ suffix')
    word.sub('aː', 'ɔː')
    if not word.in_region('North Frisian Islands'):
        word.sub('ɔː', 'ɒː')
        word.multisub(
            patterns=['θ', 'z$'],
            repls=['z', 'z̥'],
            description='/θ/ > /z/'
        )
        word.sub('i̯oː', 'iː')
    else:
        word.sub('z', 's')
        word.sub(r'([rl]ˈ?)i̯oː', r'\1yː', description='/i̯oː/ > /yː/ following liquids')
        word.sub('i̯oː(?=[pfvmr])', 'iː')
        word.sub('i̯oː(?=[xɣɾðtdszn])', 'eː')
    word.sub('ʣ', 'd')
    word.sub('ʦ', 's')
    word.sub('(?<!r)ˈeː(?!r)', 'ˈiː', description='/ɛː, eː/ > /iː/')
    word.sub('ˈeːr', 'ˈɛːr', description='/eː/ > /ɛː/ adjacent to /r/')
    word.sub('ej', 'ɛi̯')
    if word.in_region('North Frisian Islands'):
        word.sub('ɛi̯', 'aɪ̯')
    
    word.sub('(i̯)?uː', 'yː', description='/uː, i̯uː/ > /yː/')
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')
    word.sub('w', 'v')

    # /nd, ld/ > /nʲ, lʲ/
    word.sub(r'([nl])d', r'\1ʲ', description='/nd, ld/ > /nʲ, lʲ/')
    # /tj/ > /tʲ/
    word.sub('tj', 'tʲ')

    if not word.in_region("North Frisian Islands"):
        # Mainland: /e/ lengthens before /n/ in coda
        word.sub_syl('e(?=n)', 'eː', syl_type='CLOSED', description='/e/ lengthens before /n/ in coda')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?![ː̯])',
                rf'o(?!ː)',
                rf'e(?!ː)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ',],
        description='Short vowels laxen'
    )

    # Loss of final schwa
    # In Mainland North Frisian, schwa is retained on verbal infinitives but lost on nouns/adjectives
    if word.in_region('North Frisian Islands'):
        word.sub('ə$', '', description='Loss of final schwa')
    else:
        if 'VERB' not in word.pos:
            word.sub('ə$', '', description='Loss of final schwa')

    # Stressed /ɪ/ lowers to /ə/
    word.sub('ˈɪ', 'ˈə', description='/ɪ/ lowers to /ə/')
    # Mainland: /ə/ further lowers to /a/
    if not word.in_region('North Frisian Islands'):
        word.sub('ˈə', 'ˈa', description='/ə/ further lowers to /a/')

    word.sub('sj', 'ʃ')
    if word.in_region('North Frisian Islands'):

        # Insular: /sk/ > /ʃ/ before /i, j/ only
        word.sub('sk(?=ˈ?[ij])', 'ʃ', description='Insular North Frisian: /sk/ > /ʃ/ before /i/ only')
        
        # Postvocalic /d/ > /ð/, postvocalic but not intervocalic /ð~θ/ > /ɾ/
        word.sub(rf'([{vowels}][ː̯]*)d', r'\1ð', description='Postvocalic /d/ > /ð/')
        # /ðj/ > /j/
        word.sub('ðj', 'j')
        word.sub(rf'([{vowels}][ː̯]*)[ðθ](?=[^ˈ{vowels}]|$)', r'\1ɾ', description='Non-intervocalic /ð~θ/ > /ɾ/')
        
        # /oː/ > /uː/ > /ua̯/ before /r~ɾ, l, n/
        word.sub('oː(?=[rɾln])', 'ua̯', description='/oː/ > /uː/ > /ua̯/ before /r~ɾ, l, n/')
        
        # /r/ in syllable coda before an obstruent > /x/
        word.sub_syl(rf'r(?=[{obstruents}]$)', 'ʁ̥', syl_type='CLOSED', description='/r/ in coda before obstruents > /ʀ̥/')

        # Postvocalic /r/ is vocalized to /ɐ/
        word.multisub(
            patterns=['ərə?', rf'([{vowels}][ː̯]?)rə?', 'a̯ɐ'],
            repls=['ɐ', r'\1ɐ', 'a̯'],
            description=f'Postvocalic /r/ is vocalized to /ɐ/')

        # Allophonic aspiration of voiceless stops before stressed syllables
        word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')
        
    else:  # Mainland
        word.sub('oː', 'uː')
        word.sub('r', 'ʀ')
        word.sub('sk', 'ʃ')

    # Voiceless consonants following stressed vowels become voiced (similar to Danish and North Low Saxon)
    word.sub(rf'([{vowels}]ː?([{vowels}]̯)?)t(?!$|[{consonants}])', r'\1d', description='/t/ > /d/ after stressed vowels')
    
    # /eː/ > /iː/ in open syllables
    word.sub_syl('eː', 'iː', syl_type='OPEN', description='/eː/ > /iː/ in open syllables')

    return word

def toOldEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('Old English')

    # Initial /kʷ/ > /kw/, else > /k/
    word.multisub(
        patterns=['^kʷ', 'kʷ'],
        repls=['kw', 'k'],
        description='Initial /kʷ/ > /kw/, else > /k/'
    )

    word.modify_rule(
        id='Germanic umlaut',
        add_patterns=[rf'ɑ(?=ː?[{consonants}]*(i(?!̯)|j))'],
        add_repls=['æ'],
    )

    if word.in_region('Anglia'):
        word.sub('æː', 'ɛː', description='Anglian: /æː/ > /ɛː/')

    # Old English i-mutation (continuation of Germanic umlaut):
    # /æɑ̯, eo̯/ > /iy̯/ (later > /yː/)
    # /e/ > /i/
    word.modify_rule(
        id='Germanic umlaut',
        new_id='Old English i-mutation',
        add_patterns=[
            '(æɑ̯|eo̯)(?=[{consonants}]*(i(?!̯)|j))',
            '(æːɑ̯|eːo̯)(?=[{consonants}]*(i(?!̯)|j))',
            'e(?=([{consonants}]*i(?!̯))|([{consonants}]+j))'],
        add_repls=['iy̯', 'iːy̯', 'i'],
        immediate=True
    )

    # /iu̯/ > /iy̯/
    word.sub('iu̯', 'iy̯')

    # /ɔ/ suffix is lost
    word.sub('ɔ$', '', description='/ɔ/ suffix is lost')
    # Resulting illicit final clusters resolved
    word.multisub(
        patterns=[rf'([{obstruents}])([θðβvf])$', rf'([θðβfv])(?![n])([{consonants}])$'],
        repls=[r'\1\2e', r'\1e\2'],
        description='Resulting final clusters resolved'
    )

    # /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable (except before a geminate)
    word.sub(rf'æ(?=[{consonants}]*([ɑoɔuʊ]))', 'ɑ',
             exception=[rf'ɑ([{consonants}])\1'],
             description='Old English /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable')

    # Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels and /j/
    word.multisub(
        patterns=[
            r'([æeɛiɪyʏj]ː?)ɣɣ', r'ɣɣ(?=ˈ?[æeɛiɪyʏj])',
            r'([æeɛiɪyʏj]ː?)ɣ', r'ɣ(?=ˈ?[æeɛiɪyʏj])',
            r'([æeɛiɪyʏj]ː?)x', r'x(?=ˈ?[æeɛiɪyʏj])',
            r'kk(?=ˈ?[æeɛiɪyʏj])',
            rf'([æeɛiɪyʏj]ː?)kk(?![{obstruents}])',
            rf'([æeɛiɪyʏj]ː?)k(?![{obstruents}])',
            r'k(?=ˈ?[æeɛiɪyʏj])',
        ],
        repls=[r'\1ʝʝ', r'ʝʝ', r'\1ʝ', r'ʝ', r'\1ç', r'ç', r'ʧʧ', r'\1ʧʧ', r'\1ʧ', r'ʧ'],
        description='Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels'
    )

    # /ʝʝ/ > /ʤʤ/
    if not word.in_region('Anglia'):
        word.multisub(
            patterns=['ʝʝ', 'ʤʤ[æei]?$'],
            repls=['ʤʤ', 'ʤ'],
            description=' /ʝʝ/ > /ʤ(ʤ)/')
    else:
        word.sub('ʝʝ[æei]?$', 'ʤ', description='Anglian: /ʝʝ/ > /ʤ/ word finally only')

    # Denasalization of vowels
    word.sub('̃', '', description='Vowel denasalization')

    # "Breaking" (diphthongization) of (stressed?) front (unrounded) vowels before /r, l, x, w/
    word.sub(r'(ˈ[æeɛiɪ]ː?)(?=[rlxw])', r'\1u̯', description='"Breaking" (diphthongization) of front vowels before /r, l, x, w/')

    # Diphthong height harmonization
    word.multisub(
        patterns=[r'ɑ(ː)?u̯', r'(æː?)u̯', r'[eɛ](ː)?u̯', r'ɑ(ː)?i̯', r'ɑ(ː)?æ̯'], #iu-iy?
        repls=[r'æ\1u̯', r'\1ɑ̯', r'e\1o̯', r'ɑ\1æ̯', r'ɑː'],
        description='Diphthong height harmonization'
    )

    # /sk, sʧ(i)/ > /ʃ/
    word.multisub(
        patterns=[rf'^s[kʧ](i(ˈ?[{vowels}]|$))?', # word initial
                  rf's[kʧ]i?$', # word final
                  rf's[kʧ](iˈ?[{vowels}])?'], # word medial
        repls=['ʃ', 'ʃ', 'ʃʃ'],
        description='/sk, sʧ(i)/ > /ʃ(ʃ)/'
    )

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{vowels}][̯̃ː]*)[fβv](?=ˈ?[{vowels}n])', r'^[fβv]', rf'[fβv](?!n)(?=$|[{consonants}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # /ʝ/ > /j/
    word.sub('ʝ', 'j')

    # Stressed diphthongs lengthen if followed by only a single consonant
    word.sub_syl(rf'(ˈ[{vowels}])(?!̯)(?=([{vowels}]̯)([{consonants}])?([{consonants}]̩)?($|[{vowels}]))',
             r'\1ː',
             syl_type='ALL',
             use_context=True,
             description='Stressed diphthongs lengthen in open syllables or when followed by a single consonant')

    # Clusters /rs, rn/ > /rr/
    word.sub(rf'r[sn](?!$|[^ˈ{vowels}])', 'rr', description='Intervocalic clusters /rs, rn/ > /rr/')

    # /md/ > /nd/
    word.sub('md', 'nd')

    # Late Old English
    word.set_stage('Late Old English')

    # /øy̯/ unrounds to /iy̯/
    word.sub(r'ˈø(ː)?y̯', r'ˈi\1y̯', description='Stressed /ø(ː)y̯/ unrounds to /i(ː)y̯/')
    # /iy̯/ simplifies to /yː/ before /j/
    word.sub('iː?y̯(?=[jʝ])', 'yː', description='/iy̯/ simplifies to /yː/ before /j/')
    # /ø/ unrounds to /e/
    word.sub(r'ˈø(ː)?', r'ˈe\1', description='Stressed /ø(ː)/ > /e(ː)/')

    # /ɣ/ > /x/ word finally
    word.sub('ɣ$', 'ɣ̥', description='/ɣ/ devoiced word finally')
    # /ɣ/ lost in syllable coda before another consonant, with compensatory lengthening
    word.sub_syl(rf'([{vowels}][ː̯]?)ɣ(?=[{consonants}])', r'\1ː', syl_type='CLOSED', description='/ɣ/ lost in syllable coda before another consonant, with compensatory lengthening')

    # /ɣ/ > /ɡ/ in all positions, ~10th century
    # [ɣ] remains as an allophone of /ɡ/ intervocalically
    word.sub(f'([{vowels}][ː̯]*)?ɣ(?![{vowels}̥])', r'\1ɡ', description='/ɣ/ > /ɡ/ except intervocalically')

    # Unstressed vowel reduction
    # In unstressed syllables, only three vowels, /ɑ e u/, were distinguished.[5] Here /æ, e, i/ were reduced to /e/; /ɑ, o/ were reduced to /ɑ/, and /u/ remained. Unstressed /e, u/ were sometimes pronounced as [i, o], as in hāliġ and heofon.
    word.multisub(
        patterns=[r'(?<!ˈ)[æeɛi]ː?(?!̯)',
                  r'(?<!ˈ)[ɑo]ː?(?!̯)'
                  ],
        repls=[r'e', r'ɑ'],
        description='Unstressed vowel reduction'
    )

    # /l/ darkens in syllable coda
    word.multisub(
        patterns=[rf'([{vowels}][^lɫ]*)(l+)'],
        repls=[lambda m: m.group(1) + 'ɫ' * len(m.group(2))],
        syl_type='CLOSED',
        description='/l/ darkens in syllable coda',
        )

    # /hw/ > /ʍ/
    word.sub('hw', 'ʍ')

    # Intervocalic and intertonic /h/ lost
    word.multisub(
        patterns=[rf'([{vowels}]ː?)h(?=[{vowels}])'],
        repls=[r'\1'],
        description='Intervocalic /h/ lost'
    )
    # Hiatus resolution
    word.multisub(
        patterns=['eu', '[ɑæ]ː?ɑ(?!̯)', rf'([{vowels}]ː?)([{vowels}])(?!̯)'],
        repls=['iːy̯', 'æːɑ̯', r'\1'],
        description='Hiatus resolution'
    )

    return word

def toMiddleEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('Middle English')

    # /l̥, r̥, n̥/ merged with voiced equivalents /l, r, n/
    word.sub(r'([lrn])̥', r'\1', description='/l̥, r̥, n̥/ merged with voiced equivalents /l, r, n/')

    # # Homorganic lengthening:
    # # Vowels lengthened before /ld/, /mb/, /nd/, /rd/, probably also /ŋɡ/, /rl/, /rn/, when not followed by a third consonant or two consonants and two syllables
    # word.multisub(
    #     patterns=[rf'([{vowels}])(?=[lnr]d|mb)'],
    #     repls=[r'\1ː'],
    #     description='Homorganic lengthening: Vowels lengthened before /ld/, /mb/, /nd/, /rd/'
    # )

    # /θ/ > /ð/ in pronouns only
    if 'PRON' in word.pos:
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

    # Lengthening of stressed short vowels in open syllables
    word.sub_syl(rf'ˈ([{vowels}])$', r'ˈ\1ː', syl_type='OPEN', description='Lengthening of stressed short vowels in open syllables')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # Diphthong smoothing
    word.multisub(
        patterns=[r'(æː?)ɑ̯', r'e(ː)?o̯', r'i(ː)?y̯'],
        repls=[r'\1', r'ø\1', r'e\1'],
        description='Diphthong smoothing: /æ(ː)ɑ̯, e(ː)o̯, i(ː)y̯/ > /æ(ː), ø(ː), e(ː)/'
    )

    # Middle English stressed vowel changes
    word.sub(f'ˈɑː(?![{consonants}]*ɑ)', 'ˈɔː', description='Stressed /ɑː/ > /ɔː/') # unless followed by /ɑ/ in the next syllable, e.g. <name>
    word.sub('ˈ[æɑ](?!j)', 'ˈa', description='Stressed /æ, ɑ/ merged to /a/')
    word.sub(r'ˈø(ː)?', r'ˈe\1', description='Stressed /ø(ː)/ > /e(ː)/') # happens again, separate from Old English
    word.sub(r'ˈy(ː)?', r'ˈi\1', description='Stressed /y(ː)/ > /i(ː)/')

    # Most unstressed vowels reduced to schwa
    word.sub(rf'(?<!ˈ)[{vowels}]ː?(?!̯)', r'ə', description='Unstressed vowels reduced to schwa')
    return word

def toLateMiddleEnglish(word, pos='', **kwargs):
    word.set_stage('Late Middle English') # (c. 1400)

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if word.pos in 'VERB':
        word.sub('ən$', 'ə', description='Verbal /-ən/ suffix reduces to /-ə/')


    # Loss of word-final schwa
    word.end_rule("/z/ final devoicing")
    word.sub('ə$', '', description='Loss of word-final schwa')

    # Loss of velar fricative /ɣ̥~x~ç/ > ∅ with compensatory lengthening
    # Not in Scots
    if not word.in_region('Scotland'):
        word.sub(r'(?<!r)ː?[xçɣ]̥?', 'ː', description='Loss of velar fricative /ɣ~x~ç/ > ∅ with compensatory lengthening')
    else: # Scots / Scotland
        # /ç/ only lost word-finally
        word.sub('ç$', '', description='/ç/ lost word-finally')

    # Great Vowel Shift, stage 1: c.1400-1500
    word.multisub(
        patterns=['iː(?!.̯)', 'eː(?!.̯)', 'ɛː(?!.̯)', 'aː(?!.̯)', 'æj', 'uː(?!.̯)', 'oː(?!.̯)', 'ɔu̯', 'ɑu̯', '[ei]u̯', 'ɛu̯'],
        repls=['iɪ̯', 'iː', 'eː', 'æː', 'æːi̯', 'ʊu̯', 'uː', 'ou̯', 'ɔːʊ̯', 'i̯uː', 'eːu̯'],
        description='Great Vowel Shift (c.1400-1500): /iː, eː, ɛː, aː, æj, uː, oː, ɔu̯, ɑu̯, eu̯~iu̯, ɛu̯/ > /iɪ̯, iː, eː, æː, æːi̯, ʊu̯, uː, ou̯, ɔːʊ̯, i̯uː, eːu̯/'
    )

    return word

def toModernEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('Early Modern English')

    # Allophonic aspiration of voiceless stops before stressed syllables (when?)
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʊ', 'ɔ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )

    # Great Vowel Shift, stage 2: c.1500-1550
    word.multisub(
        patterns=['æːi̯', 'ɔː(?!.̯)', 'eːu̯'],
        repls=['ɛːi̯', 'oː', 'iu̯'],
        description='Great Vowel Shift (c.1500-1550): /æːi̯, ɔː, eːu̯/ > /ɛːi̯, oː, iu̯/'
    )

    # Great Vowel Shift, stage 3: c.1550-1600
    word.multisub(
        patterns=['æː(?!.̯)', 'ɛːi̯', 'ʊu̯', 'ɔːʊ̯', 'iu̯', 'a(?!(.?̯)|ː)', 'o(?!(.?̯)|ː)', 'ʊ(?!̯|ː)'],
        repls=['ɛː', 'ɛː', 'əu̯', 'ɔː', 'i̯uː', 'æ', 'ɔ', 'ɤ'],
        description='Great Vowel Shift (c.1550-1600): /æː~ɛːi̯, ʊu̯, ɔːʊ̯, iu̯, a, o, ʊ/ > /ɛː, əu̯, ɔː, i̯uː, æ, ɔ, ɤ/'
    )

    word.set_stage('Modern English')
    # Modern English vowel shift, stage 4 (numbering cont'd from Great Vowel Shift): c.1600-1700
    word.multisub(
        patterns=['iɪ̯', 'eː(?!.̯)', 'ou̯', 'i̯uː'],
        repls=['əɪ̯', 'iː', 'oː', 'juː'],
        description='Modern English vowel shift (c.1600-1700): /iɪ̯, eː, ou̯, i̯uː/ > /əɪ̯, iː, oː, juː/'
    )

    # Modern English vowel shift, stage 5 (numbering cont'd from Great Vowel Shift): c.1700-1850
    word.multisub(
        patterns=['əɪ̯j?', 'ɛːj?(?!.̯)', 'əu̯w?', 'oːw?(?!.̯)', 'ɔː(?!.̯)', 'ɤ(?!.̯|ː)', 'eːj?(?!.̯)'],
        repls=['ʌɪ̯', 'eɪ̯', 'ɑu̯', 'oːu̯', 'oː', 'ʌ', 'eɪ̯'],
        description='Modern English vowel shift (c.1700-1800): /əɪ̯, ɛː, əu̯, oː, ɔː, ɤ, eː/ > /ʌɪ̯, eɪ̯, ɑu̯, oːu̯, oː, ʌ, eɪ̯/'
    )

    # /ɛj/ > /eɪ̯/
    word.sub('ɛj', 'eɪ̯')

    # /ɑu̯/ > /aʊ̯/
    word.sub('ɑu̯', 'aʊ̯')

    # /r/ becomes alveolar approximant /ɹ/
    word.sub('r', 'ɹ')

    return word

def toBritishEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('British English')

    # /ʍ/ merged with /w/
    word.sub('ʍ', 'w', description='/ʍ/ merged with /w/')

    # /oːu̯/ > /oʊ̯/ (c. 1850-1900)
    word.sub('oːu̯', 'oʊ̯')

    # /ɔ/ > /ɒ/
    word.sub('ɔ(?!.̯|ː)', 'ɒ')
    # /oː/ > /ɔː/
    word.sub('oː', 'ɔː')

    # /ʌɪ̯/ > /aɪ̯/ (20th century)
    word.sub('ʌɪ̯', 'aɪ̯')
    word.sub('ʌ', 'ɐ')
    # /oʊ̯/ > /əɪ̯/ (20th century)
    word.sub('oʊ̯', 'əʊ̯')

    # /ɹ/ lost post-vocalically and causes compensatory lengthening in monophthongs other than /ə/
    word.multisub(
        patterns=[r'əɹ', '[ʌɐ]ɹ', rf'([{vowels}])ː?ɹ', r'(?<=̯)ɹ'],
        repls=[r'ɹ', 'ɜː', r'\1ː', r''],
        description='/ɹ/ lost post-vocalically and causes compensatory lengthening')

    return word

def toAmericanEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('American English')

    # /ʍ/ merged with /w/
    word.sub('ʍ', 'w', description='/ʍ/ merged with /w/')

    # /oːu̯/ > /oʊ̯/ (c. 1850-1900)
    word.sub('oːu̯', 'oʊ̯')

    # /oː/ > /ɔː/
    word.sub('oː', 'ɔː')

    # Long vowels are shortened
    word.sub('ː', '', description='Long vowels are shortened')

    # /əɹ/ > /ɚ/
    word.sub('əɹ', 'ɚ')

    # /l/ darkens to /ɫ/ except word-initially and in pre-tonic position
    word.sub('(?<!^)l(?!ˈ)', 'ɫ', description='/l/ darkens to /ɫ/ except word-initially and in pre-tonic position')

    # Cot-caught merger: /ɔ/ merged with /ɑ/ (except before /ɹ/)
    word.sub('ɔ(?!ɹ)', 'ɑ', description='Caught-cot merger: /ɔ/ merged with /ɑ/')

    word.sub('ʌɪ̯', 'aɪ̯')

    # /æ/ tenses to /ɛə̯/ before tautosyllabic /m, n/, to /eɪ̯/ before /ŋ/
    word.multisub(
        patterns=['æ(?=[nm])', 'æ(?=ŋ)'],
        repls=['ɛə̯', 'eɪ̯'],
        syl_type='CLOSED',
        description='/æ/ raises to /ɛə̯~eɪ̯/ before tautosyllabic nasals'
    )

    # "Canadian" raising: /aɪ̯/ raises to /ʌɪ̯/ before voiceless consonants
    # In Canada, /aʊ̯/ > /ʌʊ̯/ before voiceless consonants
    word.sub('aɪ̯(?=[pfθtsʃkhʔ])', 'ʌɪ̯', description='Canadian raising: /aɪ̯/ raises to /ʌɪ̯/ before voiceless consonants')
    if word.in_region("Canada"):
        word.sub('aʊ̯(?=[pfθtsʃkhʔ])', 'ʌʊ̯', description='Canadian raising: /aʊ̯/ raises to /ʌʊ̯/ before voiceless consonants')

    # /t/ glottalization in syllable coda
    word.sub_syl(f'(?<![{obstruents}])t$', 'ʔ', syl_type='CLOSED', description='/t/ glottalization in syllable coda')

    return word

def toScots(word, pos='', regions=[], **kwargs):
    word.set_stage('Scots')

    # /x/ palatalizes to /ç/ adjacent to front vowels and /j/
    word.set_rule(
        patterns=[r'([æeɛiɪyʏj]̯?ː?)x', r'x(?=ˈ?[æeɛiɪyʏj])'],
        repls=[r'\1ç', r'ç'],
        description='/x/ palatalizes to /ç/ adjacent to front vowels and /j/'
    )

    # Short /a/ merged with /ɑ/
    word.sub(r'[aɑ](?!ː)', 'a', description='Short /a/ merged with /ɑ/')

    # /l~ɫ/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{vowels}][^wlɡ]*)[lɫ]+(?=[^ˈ{vowels}]|$)',
                 r'\1w',
                 syl_type='CLOSED',
                 use_context=True,
                 exception=[r'uːw'],
                 description='/l/ > /w/ in syllable coda')

    # /ow/ > /ʌʉ̯/
    word.sub('ow', 'ʌʉ̯')


    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?!ː)',
                  rf'e(?!ː)',
                  ],
        repls=['ɪ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )

    # /ɪɪ̯/ > /əi̯/
    word.sub('ɪɪ̯', 'əi̯')

    # /uː/ > /ø/
    word.sub(r'uː(?![lɫw])', 'ø', description='/uː/ > /ø/')
    # Scottish vowel length rule: /Vː/ > /i/ except before /r, v, ð, z, ʒ/ or word-final
    word.sub(r'ː(?![rvðzʒ]|$)', '', description='Scottish vowel length rule: /Vː/ > /i/ except before /r, v, ð, z, ʒ/ or word-final')

    # /aw, ɔw/ > /ɑː/
    word.sub('[ɑaɔ]ː?w', 'ɑː', description='/aw, ɔw/ > /ɑː/')

    # /ŋɡ/ > /ŋ/
    word.sub('ŋɡ$', 'ŋ', description='/ŋɡ/ > /ŋ/')

    return word

# Define regions
Anglia = Region(name='Anglia')
Scotland = Region(name='Scotland')
NorthSea = Region(name='North Sea')
Westphalia = Region(name='Westphalia', macroregion=NorthSea)
Eastphalia = Region(name='Eastphalia', macroregion=NorthSea)
Schleswig = Region(name='Schleswig', macroregion=NorthSea)
NortheastGermany = Region(name='NortheastGermany', macroregion=NorthSea)
NorthFrisia = Region(name='North Frisia', macroregion=NorthSea)
NorthFrisianIslands = Region(name='North Frisian Islands', macroregion=NorthFrisia)
EastFrisia = Region(name='East Frisia', macroregion=NorthSea)
WestFrisia = Region(name='West Frisia', macroregion=NorthSea)

# Define lects
OldSaxon = Lect(
    name = "Old Saxon",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toLowGerman],
)

NorthernLowSaxon = Lect(
    name = "Northern Low Saxon",
    ancestor = OldSaxon,
    innovations = [],
    regions=[Schleswig]
)

Westphalian = Lect(
    name="Westphalian",
    ancestor = OldSaxon,
    innovations=[],
    regions=[Westphalia]
)

Eastphalian = Lect(
    name="Eastphalian",
    ancestor = OldSaxon,
    innovations=[],
    regions=[Eastphalia]
)

EastLowGerman = Lect(
    name="East Low German",
    ancestor = OldSaxon,
    innovations=[],
    regions=[NortheastGermany]
)

EastFrisianLowSaxon = Lect(
    name="East Frisian Low Saxon",
    ancestor = OldSaxon,
    innovations=[],
    regions=[EastFrisia]
)

OldFrisian = Lect(
    name = "Old Frisian",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toAngloFrisian, toOldFrisian]
)

WestFrisian = Lect(
    name = "West Frisian",
    ancestor = OldFrisian,
    innovations = [toMiddleFrisian, toWestFrisian],
    regions = [WestFrisia]
)

SaterlandFrisian = Lect(
    name = "Saterland Frisian",
    ancestor = OldFrisian,
    innovations = [toMiddleFrisian, toSaterlandFrisian],
    regions = [EastFrisia]
)

InsularNorthFrisian = Lect(
    name = "Insular North Frisian",
    ancestor = OldFrisian,
    innovations = [toMiddleFrisian, toNorthFrisian],
    regions = [NorthFrisianIslands]
)

MainlandNorthFrisian = Lect(
    name = "Mainland North Frisian",
    ancestor = OldFrisian,
    innovations = [toMiddleFrisian, toNorthFrisian],
    regions = [NorthFrisia]
)

OldEnglish = Lect(
    name = "Old English",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toAngloFrisian, toOldEnglish],
    regions = [NorthSea]
)

MiddleEnglish = Lect(
    name = "Middle English",
    ancestor = OldEnglish,
    innovations = [toMiddleEnglish],
    regions = [Anglia]
)

Scots = Lect(
    name = "Scots",
    ancestor = MiddleEnglish,
    innovations = [toLateMiddleEnglish, toScots],
    regions = [Scotland]
)

BritishEnglish = Lect(
    name = "British English",
    ancestor = MiddleEnglish,
    innovations = [toLateMiddleEnglish, toModernEnglish, toBritishEnglish]
)

AmericanEnglish = Lect(
    name = "American English",
    ancestor = MiddleEnglish,
    innovations = [toLateMiddleEnglish, toModernEnglish, toAmericanEnglish]
)