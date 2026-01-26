import re

from datasets.Germanic.transforms.CommonGermanic import (GermanicAspiration,
                                                         GermanicDevoiceMap)
from datasets.Germanic.transforms.EarlyGermanic import (ProtoWestGermanic,
                                                        toLateWestGermanic)
from datasets.Germanic.transforms.Ingvaeonic.LowGerman import (MiddleLowGerman,
                                                               ModernLowGerman)
from datasets.Germanic.transforms.regions import (Bavaria, CentralGermany,
                                                  CentralRhine,
                                                  EastCentralGermany,
                                                  EasternEurope, NorthRhine,
                                                  Poland, SouthRhine,
                                                  Switzerland, UpperGermany,
                                                  WestCentralGermany)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FRICATIVES,
                                NOUN_TAG, OBSTRUENTS, PLOSIVES, PLURAL_TAG,
                                PRONOUN_TAG, VERB_TAG, VOICELESS_CONSONANTS,
                                VOWELS)
from histphon.reconstruction import Dialect, Lect
from phonUtils.phonUtils.phonTransforms import (finalDevoicing,
                                                regressiveVoicingAssimilation)


def GermanRVocalization(word, target='ɐ'):
    word = re.sub(fr'ə[rʁʀɾ](?!ˈ?[{VOWELS}])', target, word)
    word = re.sub(rf'([{VOWELS}][ː̯]?)[rʁʀɾ](?!ˈ?[{VOWELS}])', rf'\1{target}', word)
    return word


def toOldHighGerman(word, **kwargs):
    word.set_stage('Old High German', add_regions=word.regions)

    # Consonant cluster reduction
    word.sub('θr$', 'θ', description='Consonant cluster reduction')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # Loss of /-i/ suffix from singular nouns (except if preceded by fricative or approximant, or two consonants)
    if NOUN_TAG in word.pos and PLURAL_TAG not in word.morph:
        word.sub(rf'(.+)(?<![ˈszʃfvxɣrlw])i$', r'\1',
                 exception=[rf'[^{VOWELS}ː̯rl][{CONSONANTS}]$'],
                 description='Loss of /-i/ suffix from singular nouns'
    )

    # /ɑ/ inserted to break up illegal clusters
    word.multisub(
        patterns=[
            r'([pbtdkɡmnŋ])(?!\1)([rlnm])$',
            rf'(?<!^)([{FRICATIVES}])r',
        ],
        repls=[r'\1ɑ\2', r'\1ɑr'],
        description='/ɑ/ inserted to break up illegal clusters'
    )
    # Metathesis
    word.sub(rf'(?<![lr{VOWELS}ː̯])([lr])([uoɔ])$', r'\2\1', description='Liquid metathesis')
    # Stressed /i/ lowers to /e/ when /o, ɔ/ follow in next syllable
    word.sub(rf'ˈi(?=ː?[^ː{VOWELS}]+[oɔ])', 'ˈe', description='Stressed /i/ lowers to /e/ when /o, ɔ/ follow in next syllable', uncertain=True)

    # /ui/ > /iu̯/
    word.sub('ui', 'iu̯')

    # /eu̯/ > /io̯/ when not umlauted
    word.sub('e(u̯|w+)[oɔɑ]?', 'io̯', description='/eu̯~ew/ > /io̯/')

    # Short stressed /i/ lowers to /e/ before /β/ (anywhere else?)
    word.sub('ˈi(?=β)', 'ˈe', description='Short stressed /i/ lowers to /e/ before /β/')

    # Proto-Germanic /e/ > /ɛ/
    word.sub('e(?!u̯|w)', 'ɛ', description='/e/ > /ɛ/')

    # /ɔ/ lengthens in open syllables (needed for DE fühlen; other vowels?)
    word.sub_syl('ɔ(?!ː)', 'ɔː', syl_type='OPEN', description='/ɔ/ lengthens in open syllables', uncertain=True)

    # Stressed /ɔː/ > /uo̯/
    word.sub('ˈɔː', 'ˈuo̯', description='Stressed /ɔː/ > /uo̯/')

    # Stressed /uː/ > /uo̯/ after velars (e.g. DE Kuh vs. Sau)
    word.sub('(?<=[kɡ])ˈuː', 'ˈuo̯', description='Stressed /uː/ > /uo̯/ after velars', uncertain=True)

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{CONSONANTS}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # Initial /xʷ/ merged with /w/
    word.sub('^xʷ', 'w', description='Initial /xʷ/ merged with /w/')
    word.sub('xʷ', 'x', description='Medial /xʷ/ merged with /h/')
    word.sub(rf'([{VOWELS}][̯ː]?)x(?=ˈ?[{VOWELS}])', r'\1h', description='Intervocalic /x/ merged with /h/')

    # Allophonic aspiration of voiceless stops before stressed syllables
    # except in North Rhine and East Central German (except Standard German)
    if not word.in_region(CentralGermany):
        word.transform(GermanicAspiration, exception=['ʰr'], description='Allophonic aspiration of voiceless stops before stressed syllables')
    elif word.in_region(UpperGermany):
        word.transform(GermanicAspiration, exception=['ʰr'], description='Allophonic aspiration of voiceless stops before stressed syllables')

    # High German consonant shift: Phase 1
    # /p/, /t/ and /k/ in intervocalic and word-final position became geminated fricatives
    # except in word-final position where they were shortened and merged with the existing single consonants
    # Exceptions: <dat>, <wat> do not shift in Central Franconian
    exceptions = []
    if word.in_region(NorthRhine):
        exceptions.append("^h?[dθʋw]ˈɑs̻$") 
    word.multisub(
        patterns=[
        rf'([{VOWELS}][̯ː])pʰ?(?=ˈ?[{VOWELS}])',
        rf'([{VOWELS}])pʰ?(?=ˈ?[{VOWELS}])',
        rf'([{VOWELS}]̯?ː?)pʰ?(?=$)',
        rf'([{VOWELS}][̯ː])tʰ?(?=ˈ?[{VOWELS}])',
        rf'([{VOWELS}])tʰ?(?=ˈ?[{VOWELS}])',
        rf'([{VOWELS}]̯?ː?)tʰ?(?=$)',
        rf'([{VOWELS}][̯ː])kʰ?(?=j?ˈ?[{VOWELS}])',
        rf'([{VOWELS}])kʰ?(?=j?ˈ?[{VOWELS}])',
        rf'([{VOWELS}]̯?ː?)kʰ?(?=$)'],
        repls=[r'\1f', r'\1ff', r'\1f',
               r'\1s̻', r'\1s̻s̻', r'\1s̻',
               r'\1x', r'\1xx', r'\1x'
               ],
        exception=exceptions,
        description='High German consonant shift: /p, t, k/ > /(f)f, (s̻)s̻, (x)x/'
    )

    # Loss of /-i, -u/ suffix (seemingly only after coronals/dentals?)
    # not when plural suffix
    if PLURAL_TAG not in word.morph:
        word.sub(rf'([{VOWELS}].*[tdθð])[ui]$', r'\1', description='Loss of /-u, -i/ suffixes')

    # /hh(j)/ > /x/
    word.sub('hhj?', 'xx', description='/hh(j)/ > /xx/')

    # Long mid vowels diphthongize: /eː, oː~ɔː/ > /ie̯, uo̯/
    word.multisub(
        patterns=['ˈeː', 'ˈ[oɔ]ː'],
        repls=['ˈie̯', 'ˈuo̯'],
        description='Stressed long mid vowels diphthongize: /eː, oː~ɔː/ > /ie̯, uo̯/',
    )
    
    # # Post-consonantal /w/ > /o/ in coda
    # word.sub(rf'([{consonants}]|.̯)w(?=$|[{consonants}])', r'\1o', description='Post-consonantal /w/ > /o/ in coda')

    # /ɑi̯, ɑu̯/ > /eː, oː/ before /r/, /h/, /w/ and word-finally (and also before dentals for ɑu̯ > oː)
    # /ɑi̯, ɑu̯/ > /ei̯, ou̯/ elsewhere
    if word.in_region(Bavaria):
        # Bavaria: /ɑu̯/ > /ou̯/ everywhere except before labials, where it remains (later > /aː/)
        word.sub('ɑu̯(?![mpbfvwβ])', 'ou̯', description='Bavaria: /ɑu̯/ > /ou̯/')
    else:
        word.sub('ɑ(u̯|w)', 'ou̯', description='/ɑu̯/ > /ou̯/')
        word.sub('ou̯(?=[rhθðtdsn]|$)', 'oː', description='/ɑu̯~ou̯/ > /oː/ before dentals')
    word.sub('ɑi̯wi?', 'eːo')
    if word.in_region(SouthRhine):
        pass
    else:
        word.multisub(
            patterns=['ɑi̯(?=[rh])', 'ɑi̯'],
            repls=['eː', 'ɛi̯'],
            description='/ɑi̯/ > /ɛi̯~eː/'
        )

    # High German umlaut: /ɑ, o, u, ɑu̯/ > [e, ø, y, øy̯] when /i~j/ follow in the next syllable
    # /eu̯/ merges with /iu̯/ under i-umlaut and u-umlaut
    highGermanUmlautExceptions = []
    if word.in_region(UpperGermany) and not word.in_region(CentralGermany):
        # Upper German (Bavarian + Alemannic): u > ü blocked if followed by velar
        highGermanUmlautExceptions.append('y[ɣɡk]')
    if word.in_region(UpperGermany):
        # Upper German: /ou/ does not undergo umlaut before labials (except /m/)
        highGermanUmlautExceptions.append('øy̯[pbfvʋw]')
    word.set_rule(
        patterns=[rf'ɑ(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'[ɔo](?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'u(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'(eu̯|io̯)(?=[{CONSONANTS}̻]*([i](?!.?̯)|j))',
                  rf'(uo̯)(?=[{CONSONANTS}̻]*([i](?!.?̯)|j))',
                  rf'(ou̯)(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  ],
        repls=['æ', 'ø', 'y', 'iu̯', 'yø̯', 'øy̯'],
        id='High German umlaut',
        exception=highGermanUmlautExceptions,
        description='High German umlaut: /ɑ, o, u, uo̯, ou̯/ > /æ, ø, y, yø̯, øy̯/ when /i/ or /j/ follow in the next syllable'
    )
    word.set_rule(
        patterns=[
            rf'(eu̯|io̯)(?=[{CONSONANTS}̻]*(u(?!.?̯)|w))',
            "iu̯[u]",
        ],
        repls=[
            "iu̯",
            "iu̯",
        ],
        id='High German u-umlaut',
        description='High German u-umlaut: /eu̯, io̯/ > /iu̯/ when /u/ or /w/ follow'
    )

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{CONSONANTS}])([{CONSONANTS}])j', r'\1', description='/j/ is lost following two consonants')

    # Verbal /-jɑn/ suffix (infinitive, plural conjugations) reduces to /-en/
    if VERB_TAG in word.pos:
        word.sub('i?jɑn$', 'en', description='Verbal /-(i)jɑn/ suffix reduces to /-en/')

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
    if not word.in_region(Switzerland, Bavaria):
        if VERB_TAG in word.pos:
            word.sub('ɡɡ(?=.n$)', 'ɡ', description='/gg/ > /g/ in verbal infinitives by analogy with third person singular form')

    # High German consonant shift: Phase 3 (~8-9th century)
    # /d/ > /t/ 
    # Blocked if followed by /l/
    # Does not occur in West Central German
    # In East Central German, not following /n, l/
    if not word.in_region(WestCentralGermany):
        phase3_HGCS_patterns = ['dd', fr'([{VOWELS}])d+(?!d?l|$)']
        phase3_HGCS_repls = ['tt', r'\1t', 't']
        if word.in_region(Poland):
            # East Central German but not Yiddish? e.g. Yiddish <אַלט> (alt), <קאַלט> (kalt), <אונטער> (unter)
            phase3_HGCS_patterns.append('(?<![nl])d(?!l)')
        else:
            phase3_HGCS_patterns.append('d(?!l)')
        word.multisub(
            patterns=phase3_HGCS_patterns,
            repls=phase3_HGCS_repls,
            description='High German consonant shift: /d/ > /t/'
        )
    # Geminates /bb, ɡɡ/ > /pp, kk/
    word.multisub(
        patterns=['bb', 'ɡɡ'],
        repls=['pp', 'kk'],
        description='High German consonant shift: /bb, ɡɡ/ > /pp, kk/')

    # /θ/ > /d/
    word.sub('θ', 'd')

    # Initial /h/ dropped before another consonant
    word.sub(rf'^h(?=[{CONSONANTS}])', '', description='Initial /h/ dropped before another consonant')

    # Except in Central Franconian (Ripuarian/Luxembourgish), /e/ > /i/ before /lC/
    if not word.in_region(NorthRhine):
        word.sub_syl(fr'ɛ(?=l[{CONSONANTS}])', 'i', syl_type='CLOSED', description='/e/ > /i/ before tautosyllabic /lC/', uncertain=True)
    
    # Unstressed long vowels are shortened
    if not word.is_pos(VERB_TAG):
        word.sub(rf'(?<!ˈ)([{VOWELS}])ː(?!(.̯)|[̯̃])', r'\1', description='Unstressed long vowels are shortened')
    # Short /ɔ/ merged with /o/
    word.sub('ɔ', 'o', description='/ɔ/ merged with /o/')

    # Short /æ/ > /e/
    word.sub('æ(?!ː)', 'e', description='Short /æ/ > /e/')
    
    # /æj(j/ > /ɛi̯/
    word.sub('[æe]j+', 'ɛi̯')

    return word


def toMiddleHighGerman(word, **kwargs):
    word.set_stage('Middle High German')

    # /sk/ > /ʃʃ/ in all positions
    word.multisub(
        patterns=['ski?j?', '^ʃʃ'],
        repls=['ʃʃ', 'ʃ'],
        description='/sk/ > /ʃʃ/'
    )

    # /s/ > /ʃ/ before another consonant (not before another /s/)
    if word.in_region(WestCentralGermany, UpperGermany) and not word.in_region(EastCentralGermany):
        word.sub(rf's(?=[{CONSONANTS}])', 'ʃ', exception=['ʃs'], description='/s/ > /ʃ/ before another consonant')
    else: # Standard German: only in syllable onset
        word.sub_syl(rf'^s(?=[{CONSONANTS}])', 'ʃ', exception=['ʃs'], syl_type='ALL', description='/s/ > /ʃ/ before another consonant in syllable onset')

    # Central German: /iu̯w/ > /uːw/
    if word.in_region(CentralGermany):
        word.sub('iu̯w', 'uːw')

    # /iu̯/ > /yː/
    word.sub('iː?u̯u?j?', 'yː', description='/iu̯/ > /yː/')

    # /niŋɡ/ suffix > /niɡ/
    if not word.in_region(NorthRhine):
        word.sub(r'niŋɡ(̊)?$', r'niɡ\1', description='/niŋɡ/ suffix > /niɡ/')

    # Unstressed vowels reduce to /ə/
    if not word.in_region(WestCentralGermany, Bavaria):
        word.multisub(
            patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!(.̯)|[̯̃])', 'ə+', '(?<!i)ːə', 'yø̯'],
            repls=[r'ə', 'ə', 'ː', 'yə̯'],
            exception=['ləx+$'], # -lich/-lig suffix does not reduce (better explanation?)
            description='Unstressed vowels reduce to schwa')
    elif word.in_region(Bavaria): # except <a>
        vowels_to_reduce = VOWELS.replace('ɑ', '')
        word.multisub(
            patterns=[rf'(?<!ˈ)[{vowels_to_reduce}]ː?(?!(.̯)|[̯̃])', 'ə+', '(?<!i)ːə', 'yø̯'],
            repls=[r'ə', 'ə', 'ː', 'yə̯'],
            exception=['ləx+$'], # -lich/-lig suffix does not reduce (better explanation?)
            description='Unstressed vowels except <a> reduce to schwa')
    else:
        word.multisub(
            patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!(.̯)|[̯̃])', 'ə+', '(?<!i)ːə', 'yø̯'],
            repls=[r'ə', 'ə', 'ː', 'yə̯'],
            description='Unstressed vowels reduce to schwa')

    # /uo̯, io̯/ > /uə̯, iə̯/
    word.multisub(
        patterns=['uo̯', 'io̯'],
        repls=['uə̯', 'iə̯'],
        description='/uo̯, io̯/ reduced to /uə̯, iə̯/'
    )

    # Word-final /ə/ drops after /r/
    if word.is_pos(NOUN_TAG):
        word.sub('(?<!ə)rə$', 'r', exception=[rf'[{OBSTRUENTS}]r$'], description='Word-final /ə/ drops after /r/')
    else:
        word.sub('rə$', 'r', exception=[rf'[{OBSTRUENTS}]r$'], description='Word-final /ə/ drops after /r/')
        

    # /ŋɡ/ > /ŋ/ within syllables
    #word.sub_syl('ŋ[ɡk]$', 'ŋ', syl_type='ALL', description='/ŋɡ/ > /ŋ/')

    # Final devoicing (not in Upper German nor in East Central German, except Standard German)
    devoice_map = GermanicDevoiceMap()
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
    word.sub(fr'([{VOWELS}][ː̯]*)([nm])t', r'\1\2d',
             exception=['^ˈ?und[eə]r$'], # not <unter> 'UNDER'
             description='/nt/ revoices to /nd/')
    # Sporadic revoicing of /lt/ > /ld/
    word.add_irregularity(
            etyma=['skˈelduz'],
            patterns=['lt'],
            repls=['ld'],
            description='Sporadic revoicing of /lt/ > /ld/'
        )
    
    # Initial /f/ voices to /v/
    word.sub('^f', 'v', description='Initial /f/ voices to /v/')
    
    # Cluster reduction
    word.multisub(
        patterns=['nl'],
        repls=['l'],
        description='Cluster reduction'
    )

    # Borrowings from Middle Low German
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT (< Middle Low German < Middle English)
            "xˈundɑrɑðɑ̃", # HUNDRED
        ],
        source=MiddleLowGerman,
        description="Borrowed from Middle Low German"
    )

    return word


def toEarlyNewHighGerman(word, **kwargs):
    word.set_stage('Early New High German')
    word.end_rule('High German umlaut')
    # /ə/ > /i/ adjacent to palatals/velars
    word.set_rule(patterns=[r'ə(?=[kɡŋç]̊?$)'], repls=['i'], description='/ə/ > /i/ adjacent to velars', uncertain=True)
    # /ə/ elided between licit consonants
    word.sub(rf'([{VOWELS}][̯ː]*[ptkbdɡmnŋlr]+)ə([{PLOSIVES}{FRICATIVES}l])',
             r'\1\2',
             exception=[r'n[kɡ]',
                        rf'[ptkbdɡ][lr][{PLOSIVES}{FRICATIVES}l]'
                        ],
             description='Schwa elided between licit consonants')

    # Syllabification of nasals and /l/
    word.sub(rf'([^{VOWELS}ː̯mnŋlʀr][̯ː]*)([lmnŋ])(?=[^ˈ{VOWELS}]|$)', r'\1\2̩', description='Syllabification of nasals and /l/')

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
    word.sub_syl(rf'([{VOWELS}ˌ].*)m(?!$|[bp])', r'\1n', syl_type='CLOSED', description='/m/ > /n/ in syllable coda before another consonant')

    # Exception: DE schlagen
    # /ɡ/ instead of /h/ in infinitive and present tense forms due to analogy with past tense forms
    if not word.in_region(WestCentralGermany, Switzerland):
        word.add_irregularity(
            etyma=['slˈɑxɑnɑ̃'],
            patterns=['h'],
            repls=['ɡ'],
            description='/ɡ/ > /h/ in infinitive and present tense forms due to analogy with past tense forms'
        )

    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{VOWELS}])ː?h', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')
    word.sub('̯h', '̯', description='Postvocalic /h/ > ∅')

    # /e/ lowers to /ɛ/ before /r/ in closed syllables
    #word.sub_syl(r'e(ː?)r', r'ɛ\1r', syl_type='CLOSED', description='/e/ lowers to /ɛ/ before /r/ in closed syllables')

    # /w~ʋ/ deletes after glide
    word.set_rule(
        patterns=['̯[wʋ]'], 
        repls=['̯'],
        exception=[fr'[iɪ]̯(?=ˈ?[{VOWELS}])'],
        id='post-glide /w~ʋ/ deletion',
        description='/w~ʋ/ deletes after glide'
    )

    # /ou̯/ > /au̯/
    # Not in East Central German (except Standard German)
    # Bavarian: not before dentals/certain other consonants (e.g. /h/ > /x/)
    if word.in_region(Bavaria):
        word.sub('ou̯(?![rhxwθðtdsn])', 'au̯')
    elif (not word.in_region(EastCentralGermany)) or word.in_region(UpperGermany):
        word.sub('ou̯', 'au̯')

    # Initial, intervocalic, and postvocalic /s/ > /z/
    word.end_rule(id='/z/ final devoicing')
    word.end_rule(id='Intervocalic /s/ > /z/')
    word.sub(rf'([{VOWELS}][ː̯]?)s(?=ˈ?[{VOWELS}])', r'\1z', description='Intervocalic /s/ > /z/')
    word.sub_syl(rf'(?<![{VOICELESS_CONSONANTS}̥̊])s(?=ˈ?[{VOWELS}])', r'z', syl_type='ALL', use_context=True, description='/s/ > /z/ in syllable onset')
    word.sub(rf'([{VOWELS}][ː̯]?[nmlr]?)s(?![̻{VOICELESS_CONSONANTS}])', r'\1z', description='Postvocalic /s/ > /z/')

    # /s̻/ merged with /s/
    word.sub('s̻', 's', description='/s̻/ merged with /s/')

    if word.in_region(UpperGermany) and not word.in_region(EastCentralGermany):

        word.sub('w', 'ʋ')

        if not word.in_region(Switzerland):
            # /xs/ > /ks/
            word.sub('xs', 'ks')
        
        # Loss of voicing distinction on stops and fricatives
        word.multisub(
            patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])', 'v'],
            repls=['b̥', 'd̥', 'ɡ̊', 'f'],
            description='Loss of voicing distinction on stops'
        )    

    return word


def toNewHighGerman(word, **kwargs):
    word.set_stage('New High German')

    # /mb/ simplifies to /mm/
    if not word.in_region(Bavaria):
        word.sub('mb̥?', 'mm', description='/mb/ simplifies to /mm/')

    # Final /rə/ methathesizes to /ər/
    if not word.in_region(NorthRhine):
        word.sub('ə?(?<!r)rə$', 'ər', description='Final /rə/ methathesizes to /ər/')

    # /r/ > /ʀ/ (unsure of when, perhaps an areal feature affecting German, Yiddish, Luxembourgish but not Swiss German or Wymysorys)
    if word.in_region(EastCentralGermany) and not word.in_region(Poland):
        word.sub('r', 'ʀ')
    # /w/ > /ʋ/
    word.sub('w', 'ʋ')
    # Initial /v/ devoices back to /f/
    if word.in_region(UpperGermany):
        word.sub('v', 'f')
    else:
        word.sub('^v', 'f', description='Initial /v/ devoices back to /f/')

    # Loss of /-ə/ suffix on adjectives
    if ADJECTIVE_TAG in word.pos:
        # Lost in Yiddish but not in Upper Saxon
        if not word.in_region(EastCentralGermany) or (word.in_region(EastCentralGermany) and word.in_region(EasternEurope, UpperGermany)):
            word.sub('ə$', '', description='Loss of /-ə/ suffix on adjectives')
    
    if word.in_region(NorthRhine, CentralRhine):
        return word

    if word.in_region(CentralGermany) and not word.in_region(EastCentralGermany): # include East Franconian but exclude Standard German
        # /aʊ̯/ > /aː/
        word.sub('a[uʊ]̯', 'aː')
    elif word.in_region(Bavaria):
        word.sub('øy̯', 'øː', description='/øy̯/ monophthongizes to /øː/')

    # Intervocalic /m/ geminates following short vowels
    word.sub(fr'([{VOWELS}])m(?=ˈ?[{VOWELS}])', r'\1mm', exception=['ɑmm'], description='Intervocalic /m/ geminates following short vowels')

    # Diphthongization of long high vowels /iː, yː, uː/ > /ei̯, øy̯, au̯/
    # All of High German except Central Franconian and Alemannic (Alemannic not participating in NHG at all)
    # Seemingly not in pronouns (du)
    if PRONOUN_TAG not in word.pos:
        word.multisub(
            patterns=['iː(?![ɡʀr])', 'yːj?', 'uː'],
            repls=['ei̯', 'øy̯', 'au̯'],
            description='Diphthongization of long high vowels /iː, yː, uː/ > /ei̯, øy̯, au̯/'
        )

    # Stressed vowels lengthen in open syllables
    if word.in_region(EastCentralGermany) and not word.in_region(UpperGermany):  # Yiddish but not Standard German
        # Originally long /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː')
    if not word.in_region(WestCentralGermany): # High Franconian + East Central German + Rhine Franconian
        word.sub_syl(
            rf'(ˈ[{VOWELS}])(?=$)',
            r'\1ː',
            exception=[r'(ː([ʦŋ]|.͡))'],
            syl_type='OPEN',
            description='Stressed short vowels lengthen in open syllables'
        )

    # Borrowings from Modern Low German
    word = word.loan_from(
        etyma=[
            "kˈiu̯kiːnɑ̃", # CHICKEN
        ],
        source=ModernLowGerman,
        description="Borrowed from Low German"
    )

    # Word-final /ɪɡ/ [ɪk] > /ɪç/
    word.sub(r'(?<=[iɪ])[ɡk]$', 'ç', description='Word-final /iɡ/ [ik] > /iç/')

    # /t/ > /ʦ/ before /v~ʋ/
    word.sub('tʰ?(?=[vʋ])', 'ʦ', description='/t/ > /ʦ/ before /ʋ/', uncertain=True)

    # Unstressed /e/ reduces to /ə/
    word.sub('(?<!ˈ)e', 'ə', description='Unstressed /e/ reduces to /ə/')

    return word


OldHighGerman = Lect(
    name = "Old High German",
    ancestor = ProtoWestGermanic,
    innovations = [toLateWestGermanic, toOldHighGerman],
)

OldUpperGerman = Dialect(
    OldHighGerman,
    name = "Old Upper German",
    regions = [UpperGermany],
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
