from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import (
    ProtoIngvaeonic, toAngloFrisian)
from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import (
    RUNIC_R, OldEastNorse)
from datasets.Germanic.transforms.regions import (Anglia, Australia, Britain,
                                                  Canada, England, Ireland,
                                                  NorthAmerica, NorthEngland,
                                                  Scotland, SouthEngland,
                                                  UnitedStates, Wales, Wessex)
from histphon.constants import (CONSONANTS, FEMININE_TAG, LIQUIDS, NASALS,
                                NOUN_TAG, OBSTRUENTS, PLURAL_TAG, PRONOUN_TAG,
                                VERB_TAG, VOICELESS_CONSONANTS, VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Dialect, Lect
from phonUtils.phonUtils.phonTransforms import degeminate


@loanword_source
def toOldEnglish(word, **kwargs):
    word.set_stage('Old English')

    # Initial /kʷ/ > /kw/, else > /k/
    word.multisub(
        patterns=['^kʷ', 'kʷ'],
        repls=['kw', 'k'],
        description='Initial /kʷ/ > /kw/, else > /k/'
    )
    # Initial /xʷ/ > /hw/
    word.sub('^xʷ', 'hw', description='Initial /xʷ/ > /hw/')
    # Intervocalic /xʷ/ > /h/
    word.sub(fr'([{VOWELS}ː̯̃])xʷ(?=[{VOWELS}])', r'\1h', description='Intervocalic /xʷ/ > /h/')

    # /hh/ > /xx/
    word.sub('hh', 'xx')

    # Old English i-mutation (continuation of Ingvaeonic umlaut):
    # /æɑ̯, eo̯, iu̯/ > /iy̯/ (later > /yː/)
    # /e/ > /i/
    # Only /iu̯/ > /iy̯/ occurs in all dialects, others only in West Saxon Old English
    iMutationPatterns = [
        fr'(iu̯)(?=[{CONSONANTS}]*(i(?!̯)|j))',
    ]
    iMutationRepls = [
        'iy̯',
    ]
    iMutationDescription = 'Old English i-mutation: /iu̯/ > /iy̯/'
    if word.in_region(Wessex):
        word.set_stage("West Saxon Old English")
        iMutationPatterns.extend([
            fr'(æɑ̯|eo̯)(?=[{CONSONANTS}]*(i(?![̯ɑ])|[jç]))',
            fr'(æːɑ̯|eːo̯)(?=[{CONSONANTS}]*(i(?![̯ɑ])|[jç]))',
            # fr'e(?=([{CONSONANTS}]*i(?!̯))|([{CONSONANTS}]+j))',
        ])
        iMutationRepls.extend([
            'iy̯',
            'iːy̯',
            # 'i'
        ])
        iMutationDescription = 'West Saxon Old English i-mutation: /æ(ː)ɑ̯~e(ː)o̯~iu̯, e/ > /i(ː)y̯, i/'
    word.set_rule(
        patterns=iMutationPatterns,
        repls=iMutationRepls,
        immediate=True,
        id='Old English i-mutation',
        description=iMutationDescription,
    )

    # /i̯uː/ > /yː/
    word.sub('i̯uː', 'yː')
    # /œ/ merged with /ø/
    word.sub('œ', 'ø', description='/œ/ merged with /ø/')

    # /-ɑ/ suffix is lost on feminine nouns, except where this would cause an illegal coda
    # Remaining /-ɑ/ suffix on feminine nouns > /-æ/
    if word.is_morph(FEMININE_TAG) and word.is_pos(NOUN_TAG):
        word.sub('ɑ$', '',
                 exception=[rf'([ðz]|nt|rn|rr|[{VOWELS}]ɣ)$'],
                 description='/-ɑ/ suffix is lost on feminine nouns')
        word.sub('ɑ$', 'æ', description='Remaining /-ɑ/ suffix on feminine nouns > /-æ/')
    elif word.is_pos(NOUN_TAG):
        word.sub('u$', '', description='/-u/ suffix is lost')
    # Resulting illicit final clusters resolved
    word.multisub(
        patterns=[rf'([{OBSTRUENTS}])([θðβvf])$', rf'([θðβfvpbtdɡ])(?!n)([{CONSONANTS}])$'],
        repls=[r'\1\2e', r'\1e\2'],
        exception=[rf'([{CONSONANTS}])e\1$', '(?<![ptkbdɡ])[ptkbdɡ]el$'],
        description='Resulting final clusters resolved'
    )
    # Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels and /j/
    # but not triggered by /y/ (e.g. <cyning> 'KING')
    # Fricatives begin palatalizing earlier than stops
    word.set_rule(
        patterns=[
            r'([æeɛiɪyʏj]ː?)ɣ(?=ɣ)',
            r'(?<=ɣ)ɣ(?=ˈ?[æeɛiɪøœyʏj])',
            r'([æeɛiɪyʏj]ː?)ɣ',
            r'(?<![lɫ])ɣ(?=ˈ?[æeɛiɪøœyʏj])',
            r'([æeɛiɪøœyʏj]ː?)x',
            r'x(?=ˈ?[eɛiɪøœyʏj])',
            r'ç(?=ˈ?[uoɔɑ])',
            r'(?<=ç)x',
            r'(?<=ʝ)ɣ',
        ],
        repls=[r'\1ʝ', r'ʝ', r'\1ʝ', r'ʝ', r'\1ç', r'ç', 'x', 'ç', 'ʝ'],
        exception=['ˈ[uoɔɑ]ː?[ʝç]'],
        syl_type='ALL',
        use_context=True,
        id="Old/Middle English velar palatalization (fricatives)",
        description='Velar fricatives /x, ɣ/ palatalize to /ç, ʝ/ adjacent to front vowels'
    )

    # /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable (except before a geminate)
    word.sub(rf'æ(?=[{CONSONANTS}]*(i?[ɑoɔuʊ]))', 'ɑ',
             exception=[rf'ɑ([{CONSONANTS}])\1'],
             description='Old English /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable')

    # /eu̯/ > /eːo̯/ (separate from breaking)
    word.sub('(?<=ˈ)eu̯', 'eːo̯', description='/eu̯/ > /eːo̯/')

    # "Breaking" (diphthongization) of stressed front (unrounded) vowels before /r, l, x, w/
    # in closed syllables
    # /æ, ɑ/ > /æu̯/ does not occur in Anglian (Mercian + Northumbrian) before /lC/
    # and instead retracts to /ɑ/ (see above)
    exceptions = []
    if word.in_region(Anglia):
        if word.in_region(NorthEngland, Scotland):
            word.set_stage("Northumbrian Old English")
        else:
            word.set_stage("Mercian Old English")
        exceptions.extend([
            rf"[æɑ]u̯[lɫ][{CONSONANTS}]",
        ])
    word.sub_syl(
        r'(ˈ[ɑæeɛ]ː?)(?=[rlɫxç].|w)',
        r'\1u̯',
        syl_type='CLOSED',
        coda_glide_as_open=False,
        use_context=True,
        exception=exceptions,
        description='"Breaking" (diphthongization) of front vowels before /r, l, x, w/'
    )

    # Anglian: /æ/ retracted to /ɑ/ before /lC/
    if word.in_region(Anglia):
        word.sub(fr'æl(?=[{CONSONANTS}])', 'ɑl', description='Anglian: /æ/ retracted to /ɑ/ before /lC/')

    # Velars stops /k, ɡ/ palatalize to /ʧ, ʤ/ adjacent to front vowels and /j/
    # but not triggered by /y/ (e.g. <cyning> 'KING')
    # Fricatives palatalize first, then stops later
    word.set_rule(
        patterns=[
            r'kk(?=ˈ?[æeɛiɪøœj])',
            rf'([æeɛiɪøœj]ː?)kk(?![{OBSTRUENTS}])', 
            rf'([æeɛiɪøœj]ː?)k(?![{OBSTRUENTS}])',
            r'k(?=ˈ[æeɛiɪøœj])',
        ],
        repls=[r'ʧʧ', r'\1ʧʧ', r'\1ʧ', r'ʧ'],
        id="Old English velar palatalization (stops)",
        description='Velars /k, ɡ/ palatalize to /ʧ, ʤ/ adjacent to front vowels'
    )


    # Verbal infinitives: /iɑn, ɛːn/ > /ɑn, iɑn/
    if word.is_pos(VERB_TAG):
        word.sub('iɑn$', 'ɑn', description='Verbal infinitives: /-iɑn/ > /-ɑn/')
        word.sub('[ɛɔ]n$', 'iɑn', description='Verbal infinitives: /-ɛn, -ɔn/ > /-iɑn/')

    # /ʝʝ/ > /ʤʤ/
    if word.in_region(Anglia):
        word.sub('ʝʝ[æei]?$', 'ʤ', description='Anglian: /ʝʝ/ > /ʤ/ word finally only')
    else:
        word.multisub(
            patterns=['ʝʝ', 'ʤʤ[æei]?$'],
            repls=['ʤʤ', 'ʤ'],
            description=' /ʝʝ/ > /ʤ(ʤ)/')

    # Denasalization of vowels
    word.sub('̃', '', description='Vowel denasalization')

    # /sk, sʧ(i)/ > /ʃ/
    word.multisub(
        patterns=[rf'^s[kʧ](i(ˈ?[{VOWELS}]|$))?', # word initial
                  rf's[kʧ]i?$', # word final
                  rf's[kʧ]i?(?=ˈ?[{VOWELS}])'], # word medial
        repls=['ʃ', 'ʃ', 'ʃʃ'],
        description='/sk, sʧ(i)/ > /ʃ(ʃ)/'
    )

    # Palatal diphthongization (disputed) in West Saxon of Anglo-Frisian long *ǣ after ġ (/j/), ċ, or sċ
    word.sub('(?<=[jʧʃ])ˈæː(?!.̯)', 'ˈæːu̯', description='Palatal diphthongization of /æː/ after /j, ʧ, ʃ/')

    # Diphthong height harmonization
    word.multisub(
        patterns=[r'ɑ(ː)?u̯', r'(æː?)u̯', r'[eɛ](ː)?u̯', r'([ɑæ])(ː)?i̯', r'([ɑæ])(ː)?æ̯'], #iu-iy?
        repls=[r'æ\1u̯', r'\1ɑ̯', r'e\1o̯', r'\1\2æ̯', r'\1ː'],
        description='Diphthong height harmonization'
    )
    word.end_rule(id="Old English velar palatalization (stops)")

    # Anglian smoothing: /æɑ̯/ > /eː/ before velars /k, ɡ, x~ç, ɣ~ʝ/
    # others?
    if word.in_region(Anglia) and not word.in_region(Scotland):
        word.multisub(
            patterns=[r'æɑ̯(?=[rlɫ]?[kɡxçɣʝ])', r'ˈe(ː)?o̯(?=[rlɫ]?[kɡxçɣʝ])'],
            repls=['eː', r'ˈe\1'],
            description='Anglian smoothing: /æɑ̯, e(ː)o̯/ > /e(ː)/ before velars /k, ɡ, x~ç, ɣ~ʝ/'
        )

    # /ββ/ > /bb/
    word.sub('ββ', 'bb')

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{VOWELS}ɫl][̯̃ː]*)[fβv](?=ˈ?[{VOWELS}n])', r'^[fβv]', rf'[fβv](?!n)(?=$|[{CONSONANTS}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # /ʝ/ > /j/
    word.end_rule(id='Old English i-mutation')
    word.set_rule(patterns=['ʝ'], repls=['j'], description='/ʝ/ > /j/')

    # Stressed diphthongs lengthen if followed by only a single consonant
    word.sub_syl(rf'(ˈ[{VOWELS}])(?!̯)(?=([{VOWELS}]̯)([{CONSONANTS}])?([{CONSONANTS}]̩)?($|[{VOWELS}]))',
             r'\1ː',
             syl_type='ALL',
             use_context=True,
             description='Stressed diphthongs lengthen in open syllables or when followed by a single consonant')

    # Clusters /rs, rn/ > /rr/
    word.sub(rf'r[sn](?!$|[^ˈ{VOWELS}])', 'rr', description='Intervocalic clusters /rs, rn/ > /rr/')

    # Rounded mid vowels are unrounded: /ø, øy̯/ unrounds to /e, iy̯/
    word.multisub(
        patterns=[r'ˈø(ː)?y̯', r'ˈø(ː)?',],
        repls=[r'ˈi\1y̯', r'ˈe\1'],
        description='Rounded mid vowels are unrounded: /ø, øy̯/ unrounds to /e, iy̯/'
    )
    # /iy̯/ simplifies to /yː/ before /j/
    word.sub('iː?y̯(?=[jʝ])', 'yː', description='/iy̯/ simplifies to /yː/ before /j/')

    # /ɣ/ lost in syllable coda before another consonant, with compensatory lengthening
    word.sub_syl(rf'([{VOWELS}][ː̯]?)ɣ(?=[{CONSONANTS}])', r'\1ː', syl_type='CLOSED', description='/ɣ/ lost in syllable coda before another consonant, with compensatory lengthening')

    # /ɣ/ > /ɡ/ in all positions, ~10th century
    # [ɣ] remains as an allophone of /ɡ/ intervocalically and word finally
    word.sub(f'([{VOWELS}][ː̯]*)?ɣ(?![{VOWELS}̥̥̊]|$)', r'\1ɡ', description='/ɣ/ > /ɡ/ except intervocalically and word finally')
    word.modify_rule(
        id="Old/Middle English velar palatalization (fricatives)",
        rm_patterns=[
            r'(?<![lɫ])ɣ(?=ˈ?[æeɛiɪøœyʏj])',
        ],
        description='Velar fricatives /x, ɣ/ palatalize to /ç, ʝ/ adjacent to front vowels'
    )

    # Unstressed vowel reduction
    # In unstressed syllables, only three vowels, /ɑ e u/, were distinguished.[5] Here /æ, e, i/ were reduced to /e/; /ɑ, o/ were reduced to /ɑ/, and /u/ remained. Unstressed /e, u/ were sometimes pronounced as [i, o], as in hāliġ and heofon.
    word.multisub(
        patterns=[
            r'(?<!ˈ)[æeɛi]ː?(?!̯|ʧ)',
            r'(?<!ˈ)e(?=j$)',
            r'(?<!ˈ)[ɑo]ː?(?!̯)'
        ],
        repls=[r'e', 'i', r'ɑ'],
        exception=['eɑ'],
        description='Unstressed vowel reduction'
    )
    # Unstressed /e/ in post-tonic unstressed syllable > /o/ if back vowel in previous syllable
    word.sub(r'((ˈ[uo]|ˈ.[uo]̯).*)(?<!ˈ)e(?=[rlɫ])', r'\1o', description='Unstressed /e/ in post-tonic closed syllable > /o/ if back vowel in previous syllable')

    # /l/ darkens in syllable coda
    word.set_rule(
        patterns=[rf'([{VOWELS}][^lɫ]*)(l+)'],
        repls=[lambda m: m.group(1) + 'ɫ' * len(m.group(2))],
        syl_type='CLOSED',
        id='/l/ darkens in syllable coda, part 1',
        description='/l/ darkens in syllable coda',
        )
    word.set_rule(
        patterns=[
            r'ɫ(l+)',
        ],
        repls=[
            lambda m: 'ɫ' * (len(m.group(1)) + 1)
        ],
        id='/l/ darkens in syllable coda, part 2',
        description='/l/ darkens in syllable coda',
    )

    # /hw/ > /ʍ/
    word.sub('hw', 'ʍ')

    # Intervocalic and intertonic /h/ lost with compensatory lengthening
    word.multisub(
        patterns=[rf'([{VOWELS}])ː?h(?=[{VOWELS}])'],
        repls=[r'\1ː'],
        description='Intervocalic /h/ lost with compensatory lengthening'
    )
    # Hiatus resolution
    word.multisub(
        patterns=['eː?u', r'iːy̯([ie])', '[ɑæ]ː?ɑ(?!̯)', 'ˈeːɑ', rf'([{VOWELS}]ː?)(?<!i)([{VOWELS}])(?!̯)'],
        repls=['iːy̯', r'iːy̯w\1', 'æːɑ̯', 'ˈeːo̯', r'\1'],
        description='Hiatus resolution'
    )
    
    # /iu̯/ > /eːo̯/
    word.sub('i(u̯|w)', 'eːo̯', description='/iu̯~iw/ > /eːo̯/')
    # Word-final /iː/ > /eːo̯/
    word.sub('iː$', 'eːo̯', description='Word-final /iː/ > /eːo̯/', uncertain=True)

    # Umlauted plurals lose plural suffix (unsure of timing)
    if word.is_pos(NOUN_TAG) and word.is_morph(PLURAL_TAG):
        word.if_inhistory(
            hist_patterns=[rf'[ɑɔou][ː̃]*[{CONSONANTS}]*i$'],
            stage="North Sea Germanic",
            patterns=[rf'([æœøye][ː̃]*[{CONSONANTS}]*)[ie]$'],
            repls=[r'\1'],
            description='Umlauted plurals lose plural suffix'
        )

    return word


def toMiddleEnglish(word, **kwargs):
    # Late Old English
    word.set_stage('Late Old English')

    # # Homorganic lengthening:
    # # Vowels lengthened before /ld/, /mb/, /nd/, /rd/, probably also /ŋɡ/, /rl/, /rn/, when not followed by a third consonant or two consonants and two syllables
    # word.multisub(
    #     patterns=[rf'([{vowels}])(?=[lnr]d|mb)'],
    #     repls=[r'\1ː'],
    #     description='Homorganic lengthening: Vowels lengthened before /ld/, /mb/, /nd/, /rd/'
    # )
    # Stressed vowels lengthen before homorganic sonorant + obstruent: /mb, nd, ld, rd/ unless followed by a third consonant
    # occurs in late Old English (c. 9th century)
    word.multisub(
        patterns=[rf'(ˈ[{VOWELS}]̃?)([{VOWELS}]̯)?([nlɫr][dð]|mb|ŋɡ$)(?![{CONSONANTS}])'],
        repls=[r'\1ː\2\3'],
        # /i, u/ do not lengthen before /ŋɡ/, or if they did, the sound change was not complete and was later reverted
        exception=["[iu]ːŋɡ"],
        description='Stressed vowels lengthen before homorganic sonorant + obstruent'
    )
    
    word.set_stage('Middle English')

    # /l̥, r̥, n̥/ merged with voiced equivalents /l, r, n/
    word.sub(r'([lrn])̥', r'\1', description='/l̥, r̥, n̥/ merged with voiced equivalents /l, r, n/')


    # OLD NORSE BORROWINGS
    borrowing_patterns = ['ɛ(?!ː)', '^ɣ', rf'(?<!ˈ)[{VOWELS}](?!̯)', "kw", 'ɑi̯', 'c']
    borrowing_repls = ['e', 'ɡ', 'ə', 'k', 'æi̯', 'k']
    if word.is_pos(VERB_TAG):
        # -n infinitive suffix restored upon borrowing
        borrowing_patterns.append("$")
        borrowing_repls.append("n")
    else:
        # loss of Norse inflectional /r/ upon borrowing
        borrowing_patterns.append(rf"[iə]?{RUNIC_R}")
        borrowing_repls.append("")
    borrowing_etyma = [
        "ˈɑjjɑ̃", # EGG
        "ɣˈeβɑnɑ̃", # GIVE
        "ɣˈɑstiz", # GUEST
        "wrˈɔːts", # ROOT
        "wˈɑi̯kʷɑz", # WEAK
        
    ]
    if word.in_region(Scotland):
        borrowing_etyma.extend([
            "kˈirikɑː", # CHURCH
        ])
    word = word.loan_from(
        etyma=borrowing_etyma,
        source=OldEastNorse,
        patterns=borrowing_patterns,
        repls=borrowing_repls,
        description="Borrowed from Old Norse"
    )

    # Break up illegal consonant clusters at end of words
    word.set_rule(
        patterns=[fr'([{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$'],
        repls=[r'\1e\2'],
        id='Insert /e/ to break up illegal consonant clusters at end of words',
        description='Insert /e/ to break up illegal consonant clusters at end of words',
        immediate=True
    )

    # /θ/ > /ð/ in pronouns only
    if word.is_pos(PRONOUN_TAG):
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

    # /æː/ > /ɛː/
    # (roughly northern) Anglian (Mercian + Northumbrian) and Scots
    if word.in_region(Anglia, Scotland):
       word.sub('æː(?!.̯)', 'ɛː')

    # Loss of /ʧ/ in unstressed coda positions when the following word begins with a consonant
    # also affects <ich> < <I> (first person singular pronoun)
    if word.is_pos(PRONOUN_TAG):
        word.sub(fr'(ˈ[{VOWELS}]ː?)ʧ$', r'\1', description='Loss of /ʧ/ in coda')
    else:
        word.sub(fr'(?<!ˈ)([{VOWELS}]ː?)ʧ$', r'\1', description='Loss of /ʧ/ in unstressed coda positions')

    # Lengthening of stressed short vowels in open syllables
    word.multisub(
        patterns=['ˈɑ(?!ː)', rf'ˈ([{VOWELS}])(?![ːm])'],
        repls=['ˈaː', r'ˈ\1ː'],
        syl_type='OPEN',
        illegal_onset=['rj'],
        use_context=True,
        coda_glide_as_open=False,
        description='Lengthening of stressed short vowels in open syllables'
    )
    word.sub_syl(
        rf'ˈ([{VOWELS}])(?=[lɫrnmbdɡvðzɣ]$)',
        r'ˈ\1ː',
        syl_type='CLOSED',
        use_context=True,
        # exceptions: IN, GOD, FOR, MAN
        exception=[
            "^fˈoːr$",
            "^ɡˈoːd$",
            "^ˈiːn$",
            "^mˈɑːn$",
        ],
        description='Lengthening of stressed short vowels before single voiced coda consonant'
    )

    # Plural suffix shifts from <-(e)n>/<-e> to <-(e)s>
    # from Old English accusative plural
    if word.is_pos(NOUN_TAG) and word.is_morph(PLURAL_TAG):
        word.multisub(
            patterns=[rf'([{VOWELS}]ː?)?n$', f'(?<![{VOICELESS_CONSONANTS}])ə$'],
            repls=[r'\1z', 'z'],
            description='Plural suffix shifts from <-(e)n>/<-e> to <-(e)s>'
        )


    # Diphthong smoothing
    word.multisub(
        patterns=[r'æːɑ̯', 'æɑ̯', r'e(ː)?o̯', r'i(ː)?y̯'],
        repls=[r'ɛː', 'æ', r'ø\1', r'e\1'],
        description='Diphthong smoothing: /æːɑ̯, æɑ̯, e(ː)o̯, i(ː)y̯/ > /ɛː, æ, ø(ː), e(ː)/'
    )

    # Intervocalic /ɣ/ > /j, w/
    word.set_rule(
        patterns=[rf'([iɪyʏeɛøœaæ][ː̯]*)ɣ(?=ˈ?[{VOWELS}])', rf'([{VOWELS}][ː̯]*)ɣ(?=ˈ?[{VOWELS}])'],
        repls=[r'\1j', r'\1w'],
        id='Intervocalic /ɣ/ > /j, w/',
        description='Intervocalic /ɣ/ > /j, w/'
    )

    # Middle English stressed vowel changes
    if word.in_region(Scotland):
        word.set_stage("Middle Scots")
    if not word.in_region(Scotland): # Northern England too?
        word.sub(f'ˈɑː(?![{CONSONANTS}]*ɑ)', 'ˈɔː', description='Stressed /ɑː/ > /ɔː/') # unless followed by /ɑ/ in the next syllable, e.g. <name>
    word.sub('ˈ[æɑ](?![jç]|i̯|ːnd)', 'ˈa', description='Stressed /æ, ɑ/ merged to /a/')
    word.sub(r'ˈø(ː)?', r'ˈe\1', description='Stressed /ø(ː)/ > /e(ː)/') # happens again, separate from Old English
    word.sub(r'ˈy(ː)?', r'ˈi\1', description='Stressed /y(ː)/ > /i(ː)/')

    # /e/ raises to /i/ before /j, w/ in open syllables
    # slightly different behavior with /j/ vs. /w/ due to some
    # instances of /j/ deriving from earlier /ʝ/
    word.multisub(
        patterns=[
            rf'ˈe(?=ː?w($|[{VOWELS}]))',
            rf'ˈe(?=ː?j([{VOWELS}]))',
        ],
        repls=['ˈi', 'ˈi'],
        description='/e/ raises to /i/ before /j, w/'
    )
    word.sub('iː?j+', 'iː', description='/i(ː)j/ simplifies to /iː/')

    # Loss of gemination
    word.transform(degeminate, phones=list(CONSONANTS), description='Loss of gemination')

    # New diphthongs form from V + glide sequences
    word.multisub(
        patterns=['ˈ[eɛ]ː?j', 'ˈæː?j', 'ˈ[oɔ]ː?w', 'ˈɛː?w', r'i(ː)?w'],
        repls=['ˈɛi̯', 'ˈæi̯', 'ˈɔu̯', 'ˈɛu̯', 'iu̯'],
        # syl_type='CLOSED',
        # coda_glide_as_open=False,
        description='New diphthongs form from V + glide sequences'
    )
    
    # Stressed /e/ > /a/ before /x/
    word.sub('ˈe(?=x)', 'ˈa', description='Stressed /e/ > /a/ before /x/', uncertain=True)

    # Diphthongization before velar fricatives
    if not word.in_region(Scotland):
        word.multisub(
            patterns=['ˈo(?=[xɣ])', 'ˈa(?=[xɣ])', 'ˈeː(?=[ç])'],
            repls=['ˈɔu̯', 'ˈau̯', 'ˈɛi̯'],
            description='Diphthongization before velar fricatives'
        )

    # /hr, hl, hn/ > /r, l, n/
    word.sub(r'h([rln])', r'\1', description='/hr, hl, hn/ > /r, l, n/')

    # Most unstressed vowels reduced to schwa
    vowels_to_reduce = set(VOWELS) - {'i'}
    word.multisub(
        patterns=[rf'(?<!ˈ)[{vowels_to_reduce}](?![̯ː])', r'((?<!ˈ)i)?ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduced to schwa'
    )
    word.end_rule(id='Insert /e/ to break up illegal consonant clusters at end of words')
    word.set_rule(
        patterns=[fr'([{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$'],
        repls=[r'\1ə\2'],
        description='Insert /ə/ to break up illegal consonant clusters at end of words',
        id='Insert /ə/ to break up illegal consonant clusters at end of words',
        immediate=True
    )
    
    # Fricative devoicing rules end, except for /θ~ð/
    word.end_rule(id='Intervocalic fricative voicing')
    word.end_rule("/z/ final devoicing")
    word.set_rule(
        patterns=[rf'([{VOWELS}][̯̃ː]*r?)θ(?=ˈ?[{VOWELS}])', 'ð$'],
        repls=[r'\1ð', 'θ'],
        id='Dental fricative voicing alternation',
        description='Dental fricative voicing alternation'
    )
    return word


def toLateMiddleEnglish(word, **kwargs):
    if word.in_region(Scotland):
        word.set_stage('Late Middle Scots')
    else:
        word.set_stage('Late Middle English') # (c. 1400)

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if word.is_pos(VERB_TAG):
        word.multisub(
            patterns=['ən$', 'n$'],
            repls=['ə', ''],
            description='Verbal /-(ə)n/ suffix reduces to /-ə/ or lost'
        )

    # Final /jə/ reduces to /iː/
    word.sub('jə$', 'iː', description='Final /jə/ reduces to /iː/')
    # Loss of word-final schwa
    word.sub('ə$', '', description='Loss of word-final schwa')

    # Loss of velar fricative /ɣ̥~x~ç/ > ∅ with compensatory lengthening
    # Not in Scots
    if not word.in_region(Scotland):
        word.sub(rf'([{VOWELS}])ː?([{VOWELS}]̯)?[xçɣ][̥̊]?', r'\1ː\2', description='Loss of velar fricative /ɣ~x~ç/ > ∅ with compensatory lengthening')
        # /ɣ/ > /f~w/
        #word.sub('rɣ', 'rw')
        word.sub('ɣ', 'f')
        word.end_rule(id="Old/Middle English velar palatalization (fricatives)")
    else: # Scots / Scotland
        # /ɣ/ > /w/ after consonants, > /x/ after vowels
        word.multisub(
            patterns=[rf'([{VOWELS}][ː̯]?)ɣ', 'ɣ'],
            repls=[r'\1x', 'w'],
            description='/ɣ/ > /w/ after consonants, > /x/ after vowels'
        )

    # Vowels shortened in syllables with complex obstruent codas
    if not word.in_region(Scotland):
        word.sub_syl(
            fr'ː(?=[ʧʤ]|[{OBSTRUENTS}][{OBSTRUENTS}])',
            '',
            exception=[
                'ɔ(?!ː)', # e.g. GHOST
                '^spr?ˈɛʧ$', # SPEECH (due to analogy with the related verb <speak>)
                ],  
            syl_type='CLOSED',
            description='Vowels shortened in syllables with complex obstruent codas'
        )
    # Long vowels re-shortened before homorganic sonorant + obstruent  clusters
    # except /iː/ before all clusters (see notes below about <WIND>),
    # /uː/ before /nd/,
    # and /ɔː/ before /mb/ (maybe not universally)
    if not word.in_region(Scotland):
        word.multisub(
            patterns=[
                "ɔː(?=[nlɫr]d|mb)",
                rf"(ˈ[{VOWELS}])ː([{VOWELS}]̯)?([nlɫr][dðθ]|mb|ŋɡ)",
            ],
            repls=[
                # /ɔː/ > /a/ because /ɔː/ in southern English originated from /ɑː/
                "a" if word.in_region(SouthEngland) else "ɔː",
                r"\1\2\3",
            ],
            exception=[
                # Modern standard English pronunciation of <WIND> is either an exception
                # or is from a dialect which either never lengthened /i/ before /nd/ in the first place, or which re-shortened it. 
                # In some archaic forms and dialects (including Shakespeare's variety) it is still pronounced with the long vowel.
                f"(?<!w)ˈi([{CONSONANTS}][{CONSONANTS}])",  # NB: hacky workaround for <wind> (noun), won't work for <wind> (verb)
                f"ˈ[^ː][lɫ]d",
                f"und",
                "er[θð]", # <earth>
                # f"ɔmb", e.g. <womb>
            ],
            description='Long vowels shortened before homorganic sonorant + obstruent clusters'
        )
    else:
        word.sub("iː(?=[ɫn]d)", "i", description='/iː/ shortened before homorganic /ɫd, nd/')

    # /eː/ shortens to /e/ sporadically in certain words
    # typically occurs before coronals /t, d, θ, ð, n, r/ but not universally nor exclusively
    # occurs to a lesser extend in Scots than in English
    eShorteningEtyma = [
        "ɸlˈɑi̯ski", # FLESH
        "xˈɛːrɑ̃", # HAIR
        "tˈexun", # TEN
    ]
    if not word.in_region(Scotland):
        eShorteningEtyma.extend([
        "bˈerɔːː", # BEAR
        "brˈɑu̯ðɑ̃", # BREAD
        "dˈɑu̯ðɑz", # DEAD
        "dˈɑu̯θɑliːkɑz", # DEADLY
        "dˈɑu̯θuz", # DEATH
        "ˈɑi̯nɑliɸ", # ELEVEN
        "xˈɑu̯βuðɑ̃", # HEAD
        "rˈɑu̯ðɑz", # RED
        "wˈɛːpnɑ̃", # WEAPON
    ])
    word.add_irregularity(
        etyma=eShorteningEtyma,
        patterns=['([ɛe])ː'],
        repls=[r'\1'],
        description='/eː, ɛː/ shorten sporadically to /e, ɛ/',
    )

    # Great Vowel Shift, stage 1: c.1400-1500
    word.multisub(
        patterns=['ˈiː(?!.̯)', 'ˈeː(?!.̯|r[θtdnɫl])', 'ˈɛː(?!.̯)', '(?<!^w)ˈaː(?!.̯|[wŋ]|nd|mb|ɫ.)', 'ˈæi̯', 'ˈuː(?!.̯|v)', 'ˈoː(?!.̯)', 'ɔu̯', 'ˈɑu̯', 'ˈ[ei]u̯', 'ˈɛu̯'],
        repls=['ˈiɪ̯', 'ˈiː', 'ˈeː', 'ˈæː', 'ˈæːi̯', 'ˈʊu̯', 'ˈuː', 'ou̯', 'ˈɔːʊ̯', 'i̯ˈuː', 'ˈeːu̯'],
        description='Great Vowel Shift (c.1400-1500): /iː, eː, ɛː, aː, æj, uː, oː, ɔu̯, ɑu̯, eu̯~iu̯, ɛu̯/ > /iɪ̯, iː, eː, æː, æːi̯, ʊu̯, uː, ou̯, ɔːʊ̯, i̯uː, eːu̯/'
    )

    # Stressed /eː/ lowers to /ɛː/ before /r/ + coronal
    word.sub('ˈeː(?=r[θtdnɫl])', 'ˈɛː', description='Stressed /eː/ lowers to /ɛː/ before /r/ + coronal')

    # /mb/ simplifies to /m/ in coda
    word.sub_syl(fr'mb([^{VOWELS}]*)$', r'm\1', description='/mb/ simplifies to /m/ in coda')
    if not word.in_region(Scotland):
        # /ɫ/ deletes in coda before /f, v, k, m/ (and following /a, o/?)
        word.sub_syl(fr'(?<=[ao])ɫ([fvkm])([^{VOWELS}]*)$', r'ː\1\2', description='/ɫ/ deletes in coda before /f, v, k, m/')

    # /uː/ shortens to /ʊ/ sporadically in certain words
    # early set
    word.add_irregularity(
        etyma=[
            "ˈɑnθerɑz", # OTHER
            "blˈɔːθɑ̃" if not word.in_region(Scotland) else None, # BLOOD (not in Scots)
            "brˈɔːθɛːr", # BROTHER
            "dˈuːβɔ̃ː", # DOVE
            "xˈunɑɣɑ̃", # HONEY
            "mˈɔːðɛːr", # MOTHER
            "xnˈuts", # NUT
            "ˈuɸnɑz", # OVEN
            "sˈuːkɑnɑ̃" if not word.in_region(Scotland) else None, # SUCK (not in Scots)
            "sˈunuz", # SON
            "θˈuːmɔːː" if not word.in_region(Scotland) else None, # THUMB
            "ˈunder", # UNDER
            "ˈuns", # US
            "wˈundrɑ̃", # WONDER
        ],
        patterns=['uː|ʊu̯'],
        repls=['ʊ'],
        description='/uː~ʊu̯/ shortens to /ʊ/ sporadically (early)',
    )

    # /ə/ epenthesis between glide and /r/
    word.sub('̯r', '̯ər', description='/ə/ epenthesis between glide and /r/')

    # /ən, əl/ reduce to /n̩, l̩/
    word.multisub(
        patterns=[r'(?<=[jw̯])ə([nɫl])', r'ə([nɫl])'],
        repls=[r'\1', r'\1̩'],
        description='/ən, əl/ reduce to /n, l/'
    )

    # Posttonic /dər/ > /ðər/
    # e.g. <mother>, <father>, <weather>
    # possibly reinforced by <brother> and/or Old Norse forms with /ð/
    word.sub(fr'(ˈ.*{[VOWELS]}ː?)dər', r'\1ðər', description='Posttonic /dər/ > /ðər/')
    
    # Stressed /e/ > /a/ before tautosyllabic /r/
    if not word.in_region(Scotland):
        word.sub_syl('ˈe(?=r)', 'ˈa', syl_type='CLOSED', description='Stressed /e/ > /a/ before tautosyllabic /r/')

    return word


def toModernEnglish(word, **kwargs):
    word.set_stage('Early Modern English')

    # Initial /kn, gn/ > /n/
    word.sub('^[kɡ]n', 'n', description='Initial /kn, ɡn/ > /n/')

    # Allophonic aspiration of voiceless stops before stressed syllables (when?)
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Great Vowel Shift, stage 2: c.1500-1550
    word.multisub(
        patterns=[r'æːi̯', 'ɔː(?!.̯)', 'eːu̯'],
        repls=['ɛːi̯', 'oː', 'iu̯'],
        exception=[
            "^brˈoːd$", # BROAD does not shift /ɔː/ > /oː/
        ],
        description='Great Vowel Shift (c.1500-1550): /æːi̯, ɔː, eːu̯/ > /ɛːi̯, oː, iu̯/'
    )

    # /o/ > /ʊ/ before /ɹ/ following labials (not /f, v/?) and /t, d/
    word.sub_syl(r'((^|[^s])[pbwmtd]̪?)ˈo(?=[ɹr])', r'\1ˈu', description='/o/ > /u/ before /r/ following labials and /t, d/')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯|$)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʊ', 'ɔ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )

    # Great Vowel Shift, stage 3: c.1550-1600
    greatVowelShift3Patterns = ['(?<![pbfvwm])ˈæː(?!.̯)', 'ɛː?i̯', 'ʊu̯', 'ɔːʊ̯', r'(ˈ)?(iu̯|iː?w)', 'a(?!(.?̯)|ː|[rɫ])', 'o(?!(.?̯)|ː)']
    greatVowelShift3Repls = ['ˈɛː', 'ɛː', 'əu̯', 'ɔː', r'i̯\1uː', 'æ', 'ɔ']
    if not word.in_region(NorthEngland):
        # FOOT-STRUT split (not in North England) /ʊ/ > /ɤ/ blocked if preceded by labial /p, b, f, v/ or followed by /l, s, ʧ/
        greatVowelShift3Patterns.extend([
            '(?<![pbfv])ʊ(?!̯|ː|[lɫ])', # NB: source claims following /ʧ, s/ block rounding but no examples of this in data
        ])
        greatVowelShift3Repls.extend([
            'ɤ',
        ])
    word.multisub(
        patterns=greatVowelShift3Patterns,
        repls=greatVowelShift3Repls,
        description='Great Vowel Shift (c.1550-1600): /æː~ɛi̯, ʊu̯, ɔːʊ̯, iu̯, a, o, ʊ/ > /ɛː, əu̯, ɔː, i̯uː, æ, ɔ, ɤ/'
    )

    # /uː/ shortens to /ʊ/ sporadically in certain words
    # late set
    word.add_irregularity(
        etyma=[
            "bˈɔːks", # BOOK
            "ɸˈɔːts", # FOOT
            "ɣˈɔːðɑz", # GOOD
        ],
        patterns=['uː'],
        repls=['ʊ'],
        description='/uː/ shortens to /ʊ/ sporadically (late)',
    )

    word.set_stage('Modern English')
    # Modern English vowel shift, stage 4 (numbering cont'd from Great Vowel Shift): c.1600-1700
    word.multisub(
        patterns=['iɪ̯', 'eː(?!.̯)', 'ou̯', r'i̯(ˈ)?uː'],
        repls=['əɪ̯', 'iː', 'oː', r'j\1uː'],
        exception=[
            "ɡrˈ(ɛ|iː)t", # GREAT
        ],
        syl_type='ALL',
        description='Modern English vowel shift (c.1600-1700): /iɪ̯, eː, ou̯, i̯uː/ > /əɪ̯, iː~ɛ, oː, juː/'
    )

    # /ŋɡ/ reduces to /ŋ/ within a syllable
    word.sub_syl('ŋɡ', 'ŋ', syl_type='CLOSED', description='/ŋɡ/ reduces to /ŋ/ within a syllable')

    # /r/ becomes alveolar approximant /ɹ/
    word.sub('r', 'ɹ')

    # /a~ɑ/ > /ɔ/ after /w/
    word.multisub(
        patterns=['swˈ[aɑ]', 'wˈ[aɑ](?!ː?m)'],
        repls=['sˈɔ', 'wˈɔ'],
        description='/a~ɑ/ > /ɔ/ after /w/'
    )

    # Unstressed /ɛ/ > /ɪ/
    # Not in Wales
    if not word.in_region(Wales):
        word.sub('(?<!ˈ)ɛ(?!.̯)', 'ɪ', description='Unstressed /ɛ/ > /ɪ/')

    # Beginning of divergence of North American English
    if word.in_region(NorthAmerica):
        word.set_stage("Early North American English", remove_regions=[Britain, England, SouthEngland, Anglia])

    # Trap-bath merger in Southern British English (c. 17th century)
    # NB: does not occur in northern English dialects
    # Stressed /æ/ lengthens before /f, s, θ, ns, nt, nʧ, mpəl/ and subsequently merges with /ɑː/
    if word.in_region(SouthEngland, Ireland):
        word.sub('ˈæ(?=[fsθ]|n[stʧ]|mpə[lɫ])', 'ˈæː', description='Stressed /æ/ lengthens before /f, s, θ, ns, nt, nʧ, mpəl/')
        
        # Divergence of Hiberno-English
        if word.in_region(Ireland):
            return toHibernoEnglish(word, **kwargs)
        
        word.sub('[æa]ː', 'ɑː', description='/æː~aː/ merges with /ɑː/')
        # TODO not all of these in Australian/Irish English; trap-bath split is present to a lesser extent in both than in RP

    # /æː/ retracts to /ɑː/ after labials
    word.sub('(?<=[pbfvwm])ˈæː(?!.̯)', 'ˈɑː', description='/æː/ retracts to /ɑː/ after labials')

    # "NURSE" mergers
    # Most English dialects (major exceptions being Irish and Scottish English) 
    # merge as many as five Early Modern English vowels (/ɛ/, /ɛː/, /ɤ~ʌ/, /ɪ/, and /ʊ/) into /ɜ/ before tautosyllabic /ɹC/
    word.sub_syl(
        rf'(?<=ˈ)([ɛʌɤɪʊ](?!ː)|ɛ)(ː)?(?=ɹ[{CONSONANTS}])',
        r'ɜ\2',
        syl_type='CLOSED',
        use_context=True,
        description='"NURSE" merger: /ɛ, ɛː, ɤ, ɪ, ʊ/ merge to /ɜ/ before tautosyllabic /ɹC/'
    )

    # Modern English vowel shift, stage 5 (numbering cont'd from Great Vowel Shift): c.1700-1850
    # NB: Hiberno-English diverges prior to this
    if not word.in_region(Ireland):
        word.multisub(
            patterns=['əɪ̯j?', 'ɛːj?(?!.̯|[rɹ])', 'əu̯w?', 'oːw?(?!.̯)', 'ɤ(?!.̯|ː)', 'eːj?(?!.̯)'],
            repls=['ʌɪ̯', 'eɪ̯', 'ɑu̯', 'oːu̯', 'ʌ', 'eɪ̯'],
            description='Modern English vowel shift (c.1700-1800): /əɪ̯, ɛː, əu̯, oː, ɔː, ɤ, eː/ > /ʌɪ̯, eɪ̯, ɑu̯, oːu̯, oː, ʌ, eɪ̯/'
        )
        # /ɑu̯/ > /aʊ̯/
        word.sub('ɑu̯', 'aʊ̯')
        # /a/ > /ɑ/ before /ɹ, ɫ/
        word.sub('a(?=[ɹɫ])', 'ɑ', description='/a/ > /ɑ/ before /ɹ, ɫ/')

    # Regional variants beyond 1850
    if word.in_region(NorthAmerica):
        return toNorthAmericanEnglish(word, **kwargs)

    return toBritishEnglish(word, **kwargs)


def toBritishEnglish(word, **kwargs):
    word.set_stage('Modern British English')

    # /ʍ/ merged with /w/
    word.sub('ʍ', 'w', description='/ʍ/ merged with /w/')

    # /ɹ/ lost post-vocalically and causes compensatory lengthening in monophthongs other than /ə/
    word.multisub(
        patterns=['ˈɛː?ɹ', rf'([iuo]ː)ɹ', r'əɹ', rf'(ˈ[{VOWELS}])ː?ɹ', 'ɛɹ', r'(?<=̯)ɹ'],
        repls=['ˈɛːə', r'\1əɹ', r'ə', r'\1ː', 'ə', r''],
        syl_type='CLOSED',
        description='/ɹ/ lost in syllable coda, causing compensatory lengthening of stressed vowels')

    # Resolution of vowel combinations resulting from loss of postvocalic <r>
    # /iːə, ɛːə/ > /ɪə̯, ɛə̯/
    word.sub('ˈiːə', 'ˈɪə̯', description='/iːə/ > /ɪə̯/')
    word.sub('ˈɛːə', 'ˈɛə̯', description='/ɛːə/ > /ɛə̯/')
    word.sub('ˈoː?[uʊ]̯ə', 'ˈɔː')

    # /ɑ~a/ lengthens before /ɫ/
    word.sub('ˈ([ɑa])(?=ɫ)', r'ˈ\1ː', description='/ɑ~a/ lengthens before /ɫ/')
    # /ɑː/ > /ɔː/ before /ɫ/
    word.sub('ɑː(?=ɫ)', 'ɔː', description='/ɑː/ > /ɔː/ before /ɫ/')

    # Divergence of Australian English (c. late 1700s)
    if word.in_region(Australia):
        return toAustralianEnglish(word, **kwargs)

    # /oːu̯/ > /oʊ̯/ (c. 1850-1900)
    word.sub('oːu̯', 'oʊ̯')

    word.set_stage('Standard Southern British English')

    # Unstressed /i/ merged with /ɪ/
    word.sub('(?<!ˈ)iː?(?!̯)', 'ɪ', description='Unstressed /i(ː)/ merged with /ɪ/')

    # /ɔ/ > /ɒ/
    # not before tautosyllabic <r>
    word.sub_syl('ɔ(?!.̯|ː|ɹ)', 'ɒ', description='/ɔ/ > /ɒ/')

    # /ʌɪ̯/ > /aɪ̯/ (20th century)
    word.sub('ʌɪ̯', 'aɪ̯')
    word.sub('ʌ', 'ɐ')

    # /oʊ̯/ > /əʊ̯/ (20th century)
    word.sub('oʊ̯', 'əʊ̯')

    return word

def toHibernoEnglish(word, **kwargs):
    word.set_stage("Hiberno-English")
    
    # /l/ is light in all positions
    word.end_rule(id='/l/ darkens in syllable coda, part 1')
    word.end_rule(id='/l/ darkens in syllable coda, part 2')
    word.sub('ɫ', 'l', description='/l/ is light in all positions')

    # Intervocalic and syllable-final /t/ > 'slit fricative' /θ̠/~/t̞/
    word.multisub(
        patterns=[rf'([{VOWELS}][ː̯]?)t(?=ˈ?[{VOWELS}])', fr'(?<!^)t(?=$|[{CONSONANTS}])'],
        repls=[r'\1θ̠', 'θ̠'],
        description="Intervocalic and syllable-final /t/ > 'slit fricative' /θ̠/~/t̞/"
    )
    
    # TH-stopping: /θ, ð/ > /t, d/
    # in some dialects they are dental /t̪, d̪/ and thus do not merge with original /t, d/
    word.multisub(
        patterns=['θ(?!̠)', 'ð'],
        repls=['t', 'd'],
        description='TH-stopping: /θ, ð/ > /t, d/'
    )

    # /æː/ (BATH vowel) > /aː/
    word.sub('æː', 'aː')
    # /əɪ̯/ further lowered to /ɐɪ̯/
    word.sub('əɪ̯', 'ɐɪ̯', description='/əɪ̯/ further lowered to /ɐɪ̯/')
    # /əu̯/ > /ɐʊ̯/
    word.sub('əu̯', 'ɐʊ̯', description='/əu̯/ further lowered to /ɐʊ̯/')
    # /ɤ/ centralizes to /ʌ̈/
    word.sub('ɤ', 'ʌ̈', description='/ɤ/ centralizes to /ʌ̈/')
    # /uː/ diphthongizes to /ʊu̯/
    word.sub('uː', 'ʊu̯', description='/uː/ diphthongizes to /ʊu̯/')
    # /ɛj/ monophthongizes to /ɛː/
    word.sub('ɛː?j', 'ɛː', description='/ɛ(ː)j/ monophthongizes to /ɛː/')
    # /ɛː/ > /eː/
    word.sub('ɛː(?!ɹ)', 'eː', description='/ɛː/ > /eː/')
    # /a/ > /æ/ before /ɹ/
    word.sub_syl('a(?=ɹ)', 'æ', description='/a/ > /æ/ before /ɹ/')
    # /ɔːu̯/ > /ɔː/
    word.sub('ɔːu̯', 'ɔː')
    # /ɔ(ː)/ > /a(ː)/
    word.sub('ɔ', 'a', description='/ɔ(ː)/ > /a(ː)/')
    # Schwa assimilated into preceding long vowel
    word.sub('(?<=ː)ə', '', description='Schwa assimilated into preceding long vowel')
    # /o(ː)/ > /ɔ(ː)/ before /ɹ/
    word.sub_syl(r'o(?=ː?ɹ)', r'ɔ', description='/o/ > /ɔ/ before /ɹ/')
    # /a/ > /ɑ/ before /ɹ/
    word.sub_syl('a(?=ɹ)', 'ɑ', description='/a/ > /ɑ/ before /ɹ/')
    # /ʌ̈, ɪ/ > /ʊ/ before /ɹ/
    word.sub_syl('(ʌ̈|ɪ)(?=ɹ)', 'ʊ', description='/ʌ̈, ɪ/ > /ʊ/ before /ɹ/')
    # Stressed vowels lengthen before /ɹ/
    word.sub_syl(fr'(ˈ[{VOWELS}])ə?(?=ɹ)', r'\1ː', description='Stressed vowels lengthen before /ɹ/')
    
    # /əɹ/ > /ɚ/
    word.sub('əɹ', 'ɚ')

    # /j/ lost after sonorants (/n, l, ɹ/) and /s/
    # e.g. new, lewd vs. few
    word.sub(r'(?<=[nlɹs])j', '', description='/j/ lost after sonorants and /s/')
    
    # /ɹ/ > /ɹˠ/
    word.sub('ɹ', 'ɹˠ')
    
    return word

def toAustralianEnglish(word, **kwargs):
    word.set_stage('General Australian English')

    word.multisub(
        patterns=['oːu̯(?=ɫ)', 'oːu̯'],
        repls=['ɒʊ̯', 'æʉ̯'],
        description="/oːu̯/ > /ɒʊ̯/ before /ɫ/, > /æʉ̯/ elsewhere" # intermediate stages?
    )
    word.sub('ʌɪ̯', 'ɑe̯')
    word.sub('aʊ̯', 'æɔ̯')
    word.sub('eɪ̯', 'æɪ̯')
    word.sub('ʌ', 'ɐ')
    word.sub('ɑː', 'ɐː')
    word.sub('ɜː', 'ɘː')
    word.sub('iː', 'ɪi̯')
    word.sub('uː', 'ʊu̯')
    word.sub('ɔː', 'oː')
    word.sub('ɛə̯', 'eː', description='/ɛə̯/ monophthongizes to /eː/')
    # Short /ɛ/ > /e/ (or does it never laxen in the first place?)
    word.sub('ɛ(?!ː|.?̯)', 'e', description='Short /ɛ/ > /e/')

    # /æ/ lengthens before tautosyllabic nasals
    word.sub_syl(
        'æ(?=[nm])',
        'æː',
        syl_type='CLOSED',
        description='/æ/ lengthens before tautosyllabic nasals'
    )

    # /æː, æɔ̯/ tense/raise to /ɛː/ before tautosyllabic /m, n/
    word.multisub(
        patterns=['æː(?=[nm])', 'æɔ̯(?=[nm])'],
        repls=['ɛː', 'ɛɔ̯'],
        syl_type='CLOSED',
        description='/æː, æɔ̯/ raise to /ɛː, ɛɔ̯/ before tautosyllabic nasals'
    )

    # Unstressed /ɪ/ > /ə/
    word.sub('(?<!ˈ)ɪ(?!.?̯)', 'ə', description='Unstressed /ɪ/ > /ə/')

    # Intervocalic /t, d/ > /ɾ/ (not before stressed vowels)
    word.sub(rf'([{VOWELS}][ː̯]?)[td](?=[{VOWELS}])', r'\1ɾ', description='Intervocalic /t, d/ > /ɾ/')
    
    return word


def toNorthAmericanEnglish(word, **kwargs):
    word.set_stage('North American English')
    word.set_stage('General American English')

    # /ʍ/ merged with /w/
    word.sub('ʍ', 'w', description='/ʍ/ merged with /w/')

    # /aː/ merged with /æː~ɑː/
    word.multisub(
        patterns=['aː(?=[m])', 'aː'],
        repls=['ɑː', 'æː'],
        description='/aː/ merged with /æː~ɑː/',
        uncertain=True,
    )

    # /j/ lost after sonorants (/n, l, ɹ/)
    # e.g. new, lewd vs. few
    word.sub(r'(?<=[nlɫɹ])j', '', description='/j/ lost after sonorants')

    # /oːu̯/ > /oʊ̯/ (c. 1850-1900)
    word.sub('oːu̯', 'oʊ̯')

    # Rhoticized / R-colored vowels
    # /əɹ/ > /ɚ/
    word.sub('əɹ', 'ɚ')
    # /ɜ(ː)ɹ/ > /ɝ/
    word.sub('ɜː?ɹ', 'ɝ', description='/ɜ(ː)ɹ/ > /ɝ/')

    # Long vowels are shortened
    word.sub('ː', '', description='Long vowels are shortened')

    # /l/ darkens to /ɫ/ except word-initially and in pre-tonic position
    word.sub('(?<!^)l(?!ˈ)', 'ɫ', description='/l/ darkens to /ɫ/ except word-initially and in pre-tonic position')

    # Cot-caught merger: /ɔ/ merged with /ɑ/ (except before /ɹ/)
    word.sub_syl('ɔ(?!ɹ)', 'ɑ', description='Caught-cot merger: /ɔ/ merged with /ɑ/')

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
    if word.in_region(Canada):
        word.sub('aʊ̯(?=[pfθtsʃkhʔ])', 'ʌʊ̯', description='Canadian raising: /aʊ̯/ raises to /ʌʊ̯/ before voiceless consonants')

    # Unstressed /ɪ/ > /ə/ (except adjacent to velars)
    word.sub('(?<![ˈɡkŋ])ɪ(?![ɡkŋɫ]|.?̯)', 'ə', description='Unstressed /ɪ/ > /ə/')

    # Intervocalic /t, d/ > /ɾ/ (not before stressed vowels)
    word.sub(rf'([{VOWELS}]̯?)[td](?=[{VOWELS}])', r'\1ɾ', description='Intervocalic /t, d/ > /ɾ/')

    # /t/ glottalization in syllable coda
    word.sub_syl(f'(?<![{OBSTRUENTS}])t$', 'ʔ', syl_type='CLOSED', description='/t/ glottalization in syllable coda')

    return word


def toScots(word, **kwargs):

    # NB: Middle English /ɔː/ < /ɑː/ was not shifted in Scotland and remained /ɑː/
    # this is a solution to derive these forms correctly from Middle English
    word.multisub(
        patterns=['ɔː(?=[wɫŋ])', 'ɔː(?=nd)', 'ɔː'],
        repls=['aː', 'ɑː', 'æː'],
        description='Middle English /ɔː/ < /ɑː/ was not shifted in Scotland'
    )

    word.set_stage('Modern Scots')

    # Allophonic aspiration of voiceless stops before stressed syllables (when?)
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # /x/ palatalizes to /ç/ adjacent to front vowels and /j/
    word.set_rule(
        patterns=[r'([æeɛiɪyʏj]̯?ː?)x', r'x(?=ˈ?[æeɛiɪyʏj])'],
        repls=[r'\1ç', r'ç'],
        description='/x/ palatalizes to /ç/ adjacent to front vowels and /j/'
    )

    # Short /a/ merged with /ɑ/
    word.sub(r'[aɑ](?!ː)', 'a', description='Short /a/ merged with /ɑ/')
    
    # /eː/ > /iː/
    word.sub('eː', 'iː')
    # /ɛː/ > /eː/
    word.sub('ɛː', 'eː')
    
    # /ɛi̯, æːi̯/ > /eː/
    word.sub('[æɛ]ː?i̯', 'eː', description='/ɛi̯, æːi̯/ > /eː/')
    
    # /æ/ > /e/
    word.sub('æ', 'e')

    # /uː/ > /ø/
    word.sub(r'uː(?![lɫw])', 'ø', description='/uː/ > /ø/')

    # /ɫ/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{VOWELS}][^wlɡ]*)[lɫ]+(?=[^ˈ{VOWELS}]|$)',
                 r'\1w',
                 syl_type='CLOSED',
                 use_context=True,
                 exception=[r'iː?w', 'u̯w'],
                 description='/ɫ/ > /w/ in syllable coda')

    # /ow~ou̯/ > /ʌu̯/
    word.sub('ow|ou̯', 'ʌu̯')
    # /uːw/ > /ʌu̯/
    word.sub('uːw', 'ʌu̯')
    # /uw/ > /uː/
    word.sub('uw', 'uː')
    
    # /l/ darkens in all positions > [ɫ]
    word.sub('l', 'ɫ', description='/l/ darkens in all positions > [ɫ]')


    # /uw, ʊu̯/ > /uː/
    word.sub('uw|ʊu̯w?', 'uː')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?!ː)',
                  rf'e(?!ː)',
                  rf'u(?![ːɫ]|.?̯)',
                  ],
        repls=['ɪ', 'ɛ', 'ʌ'],
        description='Short high and mid vowels laxen and/or lower'
    )

    # /ɪɪ̯/ > /əi̯/
    word.sub('ɪɪ̯', 'əi̯')

    # /ʊ/ > /ɪ/
    word.sub('ʊ(?!.?̯)', 'ɪ', description='/ʊ/ > /ɪ/')

    # /w/ deletes before /uː/
    word.sub_syl('w(?=ˈ?uː)', '', description='/w/ deletes before /uː/')
    # Scottish vowel length rule: long /Vː/ preceding /r, v, ð, z, ʒ/ or word-finally, else short
    word.multisub(
        patterns=[
            rf"(ˈ[{VOWELS}])ː(?![rvðzʒ]|$)",
            r"ˈəi̯(?=[rvðzʒ]|$)", # short version
            rf"(?<!ˈ)([{VOWELS}])ː"
        ],
        repls=[
            r"\1",
            "ˈaɪ̯", # long version
            r"\1",
        ],
        exception=['ˈ[ɑei](?!ː)'], # stressed /ɑː, eː, iː/ always long
        description='Scottish vowel length rule: long /Vː/ preceding /r, v, ð, z, ʒ/ or word-finally, else short'
    )

    # /aw/ > /ɑː/
    word.sub('[ɑa]ː?w', 'ɑː', description='/aw/ > /ɑː/')

    # /ŋɡ/ > /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ > /ŋ/')

    return word


OldEnglish = Lect(
    name = "Old English",
    ancestor = ProtoIngvaeonic,
    innovations = [toAngloFrisian, toOldEnglish],
    regions = [Britain]
)

WestSaxonOldEnglish = Dialect(
    OldEnglish,
    name = "West Saxon Old English",
    regions = [Wessex],
)

AnglianOldEnglish = Dialect(
    OldEnglish,
    name = "Anglian Old English",
    regions = [Anglia],
)

NorthumbrianOldEnglish = Dialect(
    AnglianOldEnglish,
    name = "Northumbrian Old English",
    regions = [NorthEngland],
)

MiddleEnglish = Lect(
    name = "Middle English",
    ancestor = AnglianOldEnglish,
    innovations = [toMiddleEnglish],
)

MiddleScots = Dialect(
    MiddleEnglish,
    name = "Middle Scots",
    regions = [Scotland]
)

Scots = Lect(
    name = "Scots",
    ancestor = MiddleScots,
    innovations = [toLateMiddleEnglish, toScots],
)

ModernEnglish = Lect(
    name = "Modern English",
    ancestor = MiddleEnglish,
    innovations = [toLateMiddleEnglish, toModernEnglish],
)

StandardSouthernBritishEnglish = Dialect(
    ModernEnglish,
    name = "Modern Standard Southern British English",
    regions = [SouthEngland]
)

HibernoEnglish = Dialect(
    ModernEnglish,
    name = "Hiberno-English",
    regions = [Ireland]
)

GeneralAustralianEnglish = Dialect(
    ModernEnglish,
    name = "General Australian English",
    regions = [Australia],
)

GeneralAmericanEnglish = Dialect(
    ModernEnglish,
    name = "General American English",
    regions = [UnitedStates],
)

CanadianEnglish = Dialect(
    ModernEnglish,
    name = "Canadian English",
    regions = [Canada],
)
