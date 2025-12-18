from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import (
    ProtoIngvaeonic, toAngloFrisian)
from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import OldEastNorse, RUNIC_R
from datasets.Germanic.transforms.regions import (America, Anglia, Canada,
                                                  NorthSea, Scotland)
from histphon.constants import (CONSONANTS, FEMININE_TAG, LIQUIDS, NASALS,
                                NOUN_TAG, OBSTRUENTS, PLURAL_TAG, PRONOUN_TAG,
                                VOICELESS_CONSONANTS, VERB_TAG, VOWELS)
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

    # (roughly northern) Anglian (Mercian + Northumbrian) and Scots
    if word.in_region(Anglia, Scotland):
        word.sub('æː', 'ɛː', description='Anglian and Scots: /æː/ > /ɛː/')

    # Old English i-mutation (continuation of Germanic umlaut):
    # /æɑ̯, eo̯/ > /iy̯/ (later > /yː/)
    # /e/ > /i/
    word.set_rule(
        patterns=[
            '(æɑ̯|eo̯)(?=[{consonants}]*(i(?!̯)|j))',
            '(æːɑ̯|eːo̯)(?=[{consonants}]*(i(?!̯)|j))',
            'e(?=([{consonants}]*i(?!̯))|([{consonants}]+j))'],
        repls=['iy̯', 'iːy̯', 'i'],
        immediate=True,
        id='Old English i-mutation',
        description='Old English i-mutation: /æ(ː)ɑ̯~e(ː)o̯, e/ > /i(ː)y̯, i/',
    )

    # /iu̯/ > /iy̯/
    word.sub('iu̯', 'iy̯')
    # /i̯uː/ > /yː/
    word.sub('i̯uː', 'yː') 

    # /-ɑ/ suffix is lost on feminine nouns
    if FEMININE_TAG in word.morph and NOUN_TAG in word.pos:
        word.sub('ɑ$', '', description='/-ɑ/ suffix is lost on feminine nouns')
    elif NOUN_TAG in word.pos:
        word.sub('u$', '', description='/-u/ suffix is lost')
    # Resulting illicit final clusters resolved
    word.multisub(
        patterns=[rf'([{OBSTRUENTS}])([θðβvf])$', rf'([θðβfvpbtdɡ])(?!n)([{CONSONANTS}])$'],
        repls=[r'\1\2e', r'\1e\2'],
        exception=[rf'([{CONSONANTS}])e\1$', '(?<![ptkbdɡ])[ptkbdɡ]el$'],
        description='Resulting final clusters resolved'
    )

    # Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels and /j/
    word.multisub(
        patterns=[
            r'([æeɛiɪyʏj]ː?)ɣɣ', r'ɣɣ(?=ˈ?[æeɛiɪøœyʏj])',
            r'([æeɛiɪyʏj]ː?)ɣ', r'ɣ(?=ˈ?[æeɛiɪøœyʏj])',
            r'([æeɛiɪyʏj]ː?)x', r'x(?=ˈ?[æeɛiɪøœyʏj])',
            r'kk(?=ˈ?[æeɛiɪøœyʏj])',
            rf'([æeɛiɪøœyʏj]ː?)kk(?![{OBSTRUENTS}])',
            rf'([æeɛiɪøœyʏj]ː?)k(?![{OBSTRUENTS}])',
            r'k(?=ˈ?[æeɛiɪøœyʏj])',
        ],
        repls=[r'\1ʝʝ', r'ʝʝ', r'\1ʝ', r'ʝ', r'\1ç', r'ç', r'ʧʧ', r'\1ʧʧ', r'\1ʧ', r'ʧ'],
        description='Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels'
    )

    # Verbal infinitives: /iɑn, ɛːn/ > /ɑn, iɑn/
    if VERB_TAG in word.pos:
        word.sub('iɑn$', 'ɑn', description='Verbal infinitives: /-iɑn/ > /-ɑn/')
        word.sub('[ɛɔ]n$', 'iɑn', description='Verbal infinitives: /-ɛn, -ɔn/ > /-iɑn/')

    # /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable (except before a geminate)
    word.sub(rf'æ(?=[{CONSONANTS}]*(i?[ɑoɔuʊ]))', 'ɑ',
             exception=[rf'ɑ([{CONSONANTS}])\1'],
             description='Old English /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable')

    # /ʝʝ/ > /ʤʤ/
    if not word.in_region(Anglia):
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
        patterns=[r'ɑ(ː)?u̯', r'(æː?)u̯', r'[eɛ](ː)?u̯', r'([ɑæ])(ː)?i̯', r'([ɑæ])(ː)?æ̯'], #iu-iy?
        repls=[r'æ\1u̯', r'\1ɑ̯', r'e\1o̯', r'\1\2æ̯', r'\1ː'],
        description='Diphthong height harmonization'
    )

    # /sk, sʧ(i)/ > /ʃ/
    word.multisub(
        patterns=[rf'^s[kʧ](i(ˈ?[{VOWELS}]|$))?', # word initial
                  rf's[kʧ]i?$', # word final
                  rf's[kʧ]i?(?=ˈ?[{VOWELS}])'], # word medial
        repls=['ʃ', 'ʃ', 'ʃʃ'],
        description='/sk, sʧ(i)/ > /ʃ(ʃ)/'
    )

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{VOWELS}ɫl][̯̃ː]*)[fβv](?=ˈ?[{VOWELS}n])', r'^[fβv]', rf'[fβv](?!n)(?=$|[{CONSONANTS}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # /ʝ/ > /j/
    word.sub('ʝ', 'j')

    # Stressed diphthongs lengthen if followed by only a single consonant
    word.sub_syl(rf'(ˈ[{VOWELS}])(?!̯)(?=([{VOWELS}]̯)([{CONSONANTS}])?([{CONSONANTS}]̩)?($|[{VOWELS}]))',
             r'\1ː',
             syl_type='ALL',
             use_context=True,
             description='Stressed diphthongs lengthen in open syllables or when followed by a single consonant')

    # Clusters /rs, rn/ > /rr/
    word.sub(rf'r[sn](?!$|[^ˈ{VOWELS}])', 'rr', description='Intervocalic clusters /rs, rn/ > /rr/')

    # Late Old English
    word.set_stage('Late Old English')

    # Rounded mid vowels are unrounded: /ø, œ, øy̯/ unrounds to /e, ɛ, iy̯/
    word.multisub(
        patterns=[r'ˈø(ː)?y̯', r'ˈø(ː)?', r'ˈœ(ː)?'],
        repls=[r'ˈi\1y̯', r'ˈe\1', r'ˈɛ\1'],
        description='Rounded mid vowels are unrounded: /ø, œ, øy̯/ unrounds to /e, ɛ, iy̯/'
    )
    # /iy̯/ simplifies to /yː/ before /j/
    word.sub('iː?y̯(?=[jʝ])', 'yː', description='/iy̯/ simplifies to /yː/ before /j/')
    

    # Long mid-open vowels merge with long mid-closed vowels /ɛː, ɔː, œː/ > /eː, oː, øː/
    word.multisub(
        patterns=['ɛː', 'ɔː', 'œː'],
        repls=['eː', 'oː', 'øː'],
        description='Long mid-open vowels merge with long mid-closed vowels /ɛː, ɔː, œː/ > /eː, oː, øː/'
    )

    # /ɣ/ lost in syllable coda before another consonant, with compensatory lengthening
    word.sub_syl(rf'([{VOWELS}][ː̯]?)ɣ(?=[{CONSONANTS}])', r'\1ː', syl_type='CLOSED', description='/ɣ/ lost in syllable coda before another consonant, with compensatory lengthening')

    # /ɣ/ > /ɡ/ in all positions, ~10th century
    # [ɣ] remains as an allophone of /ɡ/ intervocalically and word finally
    word.sub(f'([{VOWELS}][ː̯]*)?ɣ(?![{VOWELS}̥̥̊]|$)', r'\1ɡ', description='/ɣ/ > /ɡ/ except intervocalically and word finally')

    # Unstressed vowel reduction
    # In unstressed syllables, only three vowels, /ɑ e u/, were distinguished.[5] Here /æ, e, i/ were reduced to /e/; /ɑ, o/ were reduced to /ɑ/, and /u/ remained. Unstressed /e, u/ were sometimes pronounced as [i, o], as in hāliġ and heofon.
    word.multisub(
        patterns=[r'(?<!ˈ)[æeɛi]ː?(?!̯)',
                  r'(?<!ˈ)[ɑo]ː?(?!̯)'
                  ],
        repls=[r'e', r'ɑ'],
        exception=['eɑ'],
        description='Unstressed vowel reduction'
    )
    # Unstressed /e/ in post-tonic unstressed syllable > /o/ if back vowel in previous syllable
    word.sub(r'((ˈ[uo]|ˈ.[uo]̯).*)(?<!ˈ)e(?=[rlɫ])', r'\1o', description='Unstressed /e/ in post-tonic closed syllable > /o/ if back vowel in previous syllable')

    # /l/ darkens in syllable coda
    word.multisub(
        patterns=[rf'([{VOWELS}][^lɫ]*)(l+)'],
        repls=[lambda m: m.group(1) + 'ɫ' * len(m.group(2))],
        syl_type='CLOSED',
        description='/l/ darkens in syllable coda',
        )

    # /hw/ > /ʍ/
    word.sub('hw', 'ʍ')

    # Intervocalic and intertonic /h/ lost
    word.multisub(
        patterns=[rf'([{VOWELS}]ː?)h(?=[{VOWELS}])'],
        repls=[r'\1'],
        description='Intervocalic /h/ lost'
    )
    # Hiatus resolution
    word.multisub(
        patterns=['eu', '[ɑæ]ː?ɑ(?!̯)', rf'([{VOWELS}]ː?)(?<!i)([{VOWELS}])(?!̯)'],
        repls=['iːy̯', 'æːɑ̯', r'\1'],
        description='Hiatus resolution'
    )
    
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
    word.end_rule(id='Old English i-mutation')

    return word


def toMiddleEnglish(word, pos='', **kwargs):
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

    # OLD NORSE BORROWINGS
    borrowing_patterns = ['ɛ(?!ː)', '^ɣ', rf'(?<!ˈ)[{VOWELS}](?!̯)', "kw"]
    borrowing_repls = ['e', 'ɡ', 'ə', 'k']
    if VERB_TAG in word.pos:
        # -n infinitive suffix restored upon borrowing
        borrowing_patterns.append("$")
        borrowing_repls.append("n")
    else:
        # loss of Norse inflectional /r/ upon borrowing
        borrowing_patterns.append(RUNIC_R)
        borrowing_repls.append("")
    word = word.loan_from(
        etyma=[
            "ˈɑjjɑ̃", # EGG
            "ɣˈeβɑnɑ̃", # GIVE
            "ɣˈɑstiz", # GUEST
            "wrˈɔːts", # ROOT
            "wˈɑi̯kʷɑz", # WEAK
        ],
        source=OldEastNorse,
        patterns=borrowing_patterns,
        repls=borrowing_repls,
        description="Borrowed from Old Norse"
    )

    # Break up illegal consonant clusters at end of words
    word.add_illegal_sequence(
        fr'([{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$',
        r'\1e\2',
        description='Insert /e/ to break up illegal consonant clusters at end of words',
        immediate=True
    )

    # /θ/ > /ð/ in pronouns only
    if PRONOUN_TAG in word.pos:
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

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

    # Plural suffix shifts from <-(e)n>/<-e> to <-(e)s>
    # from Old English accusative plural
    if word.is_pos(NOUN_TAG) and word.is_morph(PLURAL_TAG):
        word.multisub(
            patterns=[rf'([{VOWELS}]ː?)?n$', f'(?<![{VOICELESS_CONSONANTS}])ə$'],
            repls=[r'\1z', 'z'],
            description='Plural suffix shifts from <-(e)n>/<-e> to <-(e)s>'
        )

    # Loss of gemination
    word.transform(degeminate, phones=list(CONSONANTS), description='Loss of gemination')

    # Diphthong smoothing
    word.multisub(
        patterns=[r'(æː?)ɑ̯', r'e(ː)?o̯', r'i(ː)?y̯'],
        repls=[r'\1', r'ø\1', r'e\1'],
        description='Diphthong smoothing: /æ(ː)ɑ̯, e(ː)o̯, i(ː)y̯/ > /æ(ː), ø(ː), e(ː)/'
    )

    # Intervocalic /ɣ/ > /j, w/
    word.multisub(
        patterns=[rf'([iɪyʏeɛøœaæ][ː̯]*)ɣ(?=ˈ?[{VOWELS}])', rf'([{VOWELS}][ː̯]*)ɣ(?=ˈ?[{VOWELS}])'],
        repls=[r'\1j', r'\1w'],
        description='Intervocalic /ɣ/ > /j, w/'
    )

    # New diphthongs form from V + glide sequences
    word.multisub(
        patterns=['[eæ]ː?j', '[oɔ]ː?w'],
        repls=['æi̯', 'ɔu̯'],
        description='New diphthongs form from V + glide sequences'
    )

    # Middle English stressed vowel changes
    word.sub(f'ˈɑː(?![{CONSONANTS}]*ɑ)', 'ˈɔː', description='Stressed /ɑː/ > /ɔː/') # unless followed by /ɑ/ in the next syllable, e.g. <name>
    word.sub('ˈ[æɑ](?!j|i̯)', 'ˈa', description='Stressed /æ, ɑ/ merged to /a/')
    word.sub(r'ˈø(ː)?', r'ˈe\1', description='Stressed /ø(ː)/ > /e(ː)/') # happens again, separate from Old English
    word.sub(r'ˈy(ː)?', r'ˈi\1', description='Stressed /y(ː)/ > /i(ː)/')

    # /e(ː)w/ > /iu̯/
    word.sub(r'e(ː)?w', r'iu̯', description='/e(ː)w/ > /iu̯/', uncertain=True)

    # Most unstressed vowels reduced to schwa
    word.multisub(
        patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!̯)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduced to schwa'
    )
    
    return word


def toLateMiddleEnglish(word, pos='', **kwargs):
    word.set_stage('Late Middle English') # (c. 1400)

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if VERB_TAG in word.pos:
        word.sub('ən$', 'ə', description='Verbal /-ən/ suffix reduces to /-ə/')

    # Fricative devoicing rules end, except for /θ~ð/
    word.end_rule(id='Intervocalic fricative voicing')
    word.end_rule("/z/ final devoicing")
    word.set_rule(
        patterns=[rf'([{VOWELS}][̯̃ː]*r?)θ(?=ˈ?[{VOWELS}])', 'ð$'],
        repls=[r'\1ð', 'θ'],
        id='Dental fricative voicing alternation',
        description='Dental fricative voicing alternation'
    )
    # Loss of word-final schwa
    word.sub('ə$', '', description='Loss of word-final schwa')
    # (subsequent) Word-final /j/ vocalizes to /i/
    word.multisub(
        patterns=['j$', 'iː?i$'],
        repls=['i', 'iː'],
        description='Word-final /j/ vocalizes to /i/'
    )
    
    # /hr, hl, hn/ > /r, l, n/
    word.sub(r'h([rln])', r'\1', description='/hr, hl, hn/ > /r, l, n/')

    # Loss of velar fricative /ɣ̥~x~ç/ > ∅ with compensatory lengthening
    # Not in Scots
    if not word.in_region(Scotland):
        word.sub(r'(?<!r)ː?[xçɣ][̥̊]?', 'ː', description='Loss of velar fricative /ɣ~x~ç/ > ∅ with compensatory lengthening')
        # /ɣ/ > /f~w/
        #word.sub('rɣ', 'rw')
        word.sub('ɣ', 'f')
    else: # Scots / Scotland
        # /ç/ only lost word-finally
        word.sub('ç$', '', description='/ç/ lost word-finally')

        # /ɣ/ > /w/
        word.sub('ɣ', 'w')

    # Great Vowel Shift, stage 1: c.1400-1500
    word.multisub(
        patterns=['iː(?!.̯)', 'eː(?!.̯)', 'ɛː(?!.̯)', 'aː(?!.̯)', 'æj', 'uː(?!.̯)', 'oː(?!.̯)', 'ɔu̯', 'ɑu̯', 'ˈ[ei]u̯', 'ɛu̯'],
        repls=['iɪ̯', 'iː', 'eː', 'æː', 'æːi̯', 'ʊu̯', 'uː', 'ou̯', 'ɔːʊ̯', 'i̯ˈuː', 'eːu̯'],
        description='Great Vowel Shift (c.1400-1500): /iː, eː, ɛː, aː, æj, uː, oː, ɔu̯, ɑu̯, eu̯~iu̯, ɛu̯/ > /iɪ̯, iː, eː, æː, æːi̯, ʊu̯, uː, ou̯, ɔːʊ̯, i̯uː, eːu̯/'
    )

    # /ə/ epenthesis between glide and /r/
    word.sub('̯r', '̯ər', description='/ə/ epenthesis between glide and /r/')

    # /ən, əl/ reduce to /n̩, l̩/
    word.sub(r'ə([nɫl])', r'\1̩', description='/ən, əl/ reduce to /n̩, l̩/') 

    return word


def toModernEnglish(word, pos='', **kwargs):
    word.set_stage('Early Modern English')

    # Initial /kn/ > /n/
    word.sub('^kn', 'n', description='Initial /kn/ > /n/')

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
        patterns=['æː(?!.̯)', 'ɛːi̯', 'ʊu̯', 'ɔːʊ̯', r'(ˈ)?(iu̯|iː?w)', 'a(?!(.?̯)|ː|r)', 'o(?!(.?̯)|ː)', 'ʊ(?!̯|ː)'],
        repls=['ɛː', 'ɛː', 'əu̯', 'ɔː', r'i̯\1uː', 'æ', 'ɔ', 'ɤ'],
        description='Great Vowel Shift (c.1550-1600): /æː~ɛːi̯, ʊu̯, ɔːʊ̯, iu̯, a, o, ʊ/ > /ɛː, əu̯, ɔː, i̯uː, æ, ɔ, ɤ/'
    )

    word.set_stage('Modern English')
    # Modern English vowel shift, stage 4 (numbering cont'd from Great Vowel Shift): c.1600-1700
    word.multisub(
        patterns=['iɪ̯', 'eː(?!.̯)', 'ou̯', r'i̯(ˈ)?uː'],
        repls=['əɪ̯', 'iː', 'oː', r'j\1uː'],
        description='Modern English vowel shift (c.1600-1700): /iɪ̯, eː, ou̯, i̯uː/ > /əɪ̯, iː, oː, juː/'
    )

    # Modern English vowel shift, stage 5 (numbering cont'd from Great Vowel Shift): c.1700-1850
    word.multisub(
        patterns=['əɪ̯j?', 'ɛːj?(?!.̯|[rɹ])', 'əu̯w?', 'oːw?(?!.̯)', 'ɔː(?!.̯)', 'ɤ(?!.̯|ː)', 'eːj?(?!.̯)'],
        repls=['ʌɪ̯', 'eɪ̯', 'ɑu̯', 'oːu̯', 'oː', 'ʌ', 'eɪ̯'],
        description='Modern English vowel shift (c.1700-1800): /əɪ̯, ɛː, əu̯, oː, ɔː, ɤ, eː/ > /ʌɪ̯, eɪ̯, ɑu̯, oːu̯, oː, ʌ, eɪ̯/'
    )

    # /ɛj/ > /eɪ̯/
    word.sub('ɛj', 'eɪ̯')

    # /ɑu̯/ > /aʊ̯/
    word.sub('ɑu̯', 'aʊ̯')

    # /r/ becomes alveolar approximant /ɹ/
    word.sub('r', 'ɹ')
    
    # /a/ > /ɑ/ before /ɹ/
    word.sub('a(?=ɹ)', 'ɑ', description='/a/ > /ɑ/ before /ɹ/')
    
    # /ŋɡ/ reduces to /ŋ/ within a syllable
    word.sub_syl('ŋɡ', 'ŋ', syl_type='CLOSED', description='/ŋɡ/ reduces to /ŋ/ within a syllable')
    
    # Regional variants beyond 1850
    if word.in_region(America):
        return toAmericanEnglish(word, **kwargs)

    return toBritishEnglish(word, **kwargs)


def toBritishEnglish(word, pos='', **kwargs):
    word.set_stage('Standard British English')

    # /ʍ/ merged with /w/
    word.sub('ʍ', 'w', description='/ʍ/ merged with /w/')

    # /oːu̯/ > /oʊ̯/ (c. 1850-1900)
    word.sub('oːu̯', 'oʊ̯')

    # /ɔ/ > /ɒ/
    # not before tautosyllabic <r>
    word.sub_syl('ɔ(?!.̯|ː|ɹ)', 'ɒ', description='/ɔ/ > /ɒ/')
    # /oː/ > /ɔː/
    word.sub('oː', 'ɔː')

    # /ʌɪ̯/ > /aɪ̯/ (20th century)
    word.sub('ʌɪ̯', 'aɪ̯')
    word.sub('ʌ', 'ɐ')
    # /oʊ̯/ > /əɪ̯/ (20th century)
    word.sub('oʊ̯', 'əʊ̯')

    # /ɹ/ lost post-vocalically and causes compensatory lengthening in monophthongs other than /ə/
    word.multisub(
        patterns=[rf'([{VOWELS}]ː)ɹ', r'əɹ', 'ˈ[ʌɐɛ]ɹ', rf'(ˈ[{VOWELS}])ɹ', 'ɛɹ', r'(?<=̯)ɹ'],
        repls=[r'\1əɹ', r'ə', 'ˈɜː', r'\1ː', 'ə', r''],
        syl_type='CLOSED',
        description='/ɹ/ lost in syllable coda, causing compensatory lengthening of stressed vowels')
    # Resolution of vowel combinations resulting from loss of postvocalic <r>
    # /iːə, ɛːə/ > /ɪə̯, ɛə̯/
    word.sub('ˈiːə', 'ˈɪə̯', description='/iːə/ > /ɪə̯/')
    word.sub('ˈɛːə', 'ˈɛə̯', description='/ɛːə/ > /ɛə̯/')
    word.sub('ˈəʊ̯ə', 'ˈɔː')
    return word


def toAmericanEnglish(word, **kwargs):
    word.set_stage('General American English')

    # /ʍ/ merged with /w/
    word.sub('ʍ', 'w', description='/ʍ/ merged with /w/')

    # /j/ lost after sonorants (/n, l, ɹ/)
    # e.g. new, lewd vs. few
    word.sub(r'(?<=[nlɫɹ])j', '', description='/j/ lost after sonorants')

    # /oːu̯/ > /oʊ̯/ (c. 1850-1900)
    word.sub('oːu̯', 'oʊ̯')

    # /oː/ > /ɔː/
    word.sub('oː', 'ɔː')

    # /ɛɹ/ > /ɝ/ within a syllable
    word.multisub(
        patterns=['ˈɛɹ', '[ɛə]ɹ'],
        repls=['ˈɝ', 'ɚ'],
        syl_type='CLOSED',
        description='/ɛɹ/ > /ɝ~ɚ/'
    )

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

    # Intervocalic /t, d/ > /ɾ/ (not before stressed vowels)
    word.sub(rf'([{VOWELS}]̯?)[td](?=[{VOWELS}])', r'\1ɾ', description='Intervocalic /t, d/ > /ɾ/')

    # /t/ glottalization in syllable coda
    word.sub_syl(f'(?<![{OBSTRUENTS}nm])t$', 'ʔ', syl_type='CLOSED', description='/t/ glottalization in syllable coda')

    return word


def toScots(word, pos='', **kwargs):
    word.set_stage('Scots')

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
    
    # /æ/ > /e/
    word.sub('æ', 'e')

    # /l~ɫ/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{VOWELS}][^wlɡ]*)[lɫ]+(?=[^ˈ{VOWELS}]|$)',
                 r'\1w',
                 syl_type='CLOSED',
                 use_context=True,
                 exception=[r'[ui]ː?w$', 'u̯w$'],
                 description='/l/ > /w/ in syllable coda')

    # /ow/ > /ʌu̯/
    word.sub('ow', 'ʌu̯')
    
    # Other dark [ɫ] merged with light /l/
    word.sub('ɫ', 'l', description='Dark [ɫ] merged with light /l/')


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
    # /uw, ʊu̯/ > /uː/
    word.sub('uw|ʊu̯', 'uː')
    # /w/ deletes before /uː/
    word.sub_syl('w(?=ˈ?uː)', '', description='/w/ deletes before /uː/')
    # Scottish vowel length rule: /Vː/ > /V/ except before /r, v, ð, z, ʒ/ or word-final
    word.sub(r'ː(?![rvðzʒ]|$)', '', description='Scottish vowel length rule: /Vː/ > /V/ except before /r, v, ð, z, ʒ/ or word-final')

    # /aw, ɔw/ > /ɑː/
    word.sub('[ɑaɔ]ː?w', 'ɑː', description='/aw, ɔw/ > /ɑː/')

    # /ŋɡ/ > /ŋ/
    word.sub('ŋɡ$', 'ŋ', description='/ŋɡ/ > /ŋ/')

    return word


OldEnglish = Lect(
    name = "Old English",
    ancestor = ProtoIngvaeonic,
    innovations = [toAngloFrisian, toOldEnglish],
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

ModernEnglish = Lect(
    name = "Modern (British) English",
    ancestor = MiddleEnglish,
    innovations = [toLateMiddleEnglish, toModernEnglish]
)

AmericanEnglish = Dialect(
    ModernEnglish,
    name = "American English",
    regions = [America],
)
