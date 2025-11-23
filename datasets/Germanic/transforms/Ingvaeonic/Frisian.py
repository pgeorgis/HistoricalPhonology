from datasets.Germanic.transforms.CommonGermanic import (
    GermanicAspiration, GermanicDevoiceMap,
    MonosyllabicLengtheningBeforeLenisConsonant)
from datasets.Germanic.transforms.Ingvaeonic.English import MiddleEnglish
from datasets.Germanic.transforms.Ingvaeonic.LowGerman import (
    MiddleLowGerman, NorthernLowSaxon)
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import (
    ProtoIngvaeonic, toAngloFrisian)
from datasets.Germanic.transforms.LowFranconian import MiddleDutch
from datasets.Germanic.transforms.NorthGermanic.EastScandinavian import SouthJutlandic
from datasets.Germanic.transforms.regions import (EastFrisia, Frisia, NorthFrisia,
                                                  NorthFrisianIslands,
                                                  NorthSea, WestFrisia)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FRICATIVES, LIQUIDS,
                                NASALS, NOUN_TAG, OBSTRUENTS, PLOSIVES,
                                PRONOUN_TAG, VERB_TAG, VOWELS)
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


FRISIAN_DEVOICE_MAP = GermanicDevoiceMap()
FRISIAN_DEVOICE_MAP["v"] = "f"
FRISIAN_DEVOICE_MAP["z"] = "s"


def toProtoFrisian(word, **kwargs):
    word.set_stage('Proto Frisian')
    word.end_rule('/z/ final devoicing')

    # /æ/ backs to /ɑ/ before /x/
    word.sub('æ(?=ː?x)', 'ɑ', description='/æ/ backs to /ɑ/ before /x/')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # Loss of final /-n/ in verbal infinitives
    if VERB_TAG in word.pos:
        word.sub(r'(?<!t)j([ɑa])n', r'\1n', 'Infinitival /-jan/ suffix simplifies to /-an/') # except after /t/ ? hatian
        word.sub('[ɛɔ]n$', 'jan', description='Verbal infinitives: /-ɛn, -ɔn/ > /-jan/')
        word.sub('(?<!ː)n$', '', description='Loss of final /-n/ in verbal infinitives')

    # Loss of voiceless sonorants
    word.sub('(?<=[lrn])̥', '', description='Loss of voiceless sonorants')

    # /ɑ/ > /ɔ̃ː/ before /n/ in coda
    word.sub_syl('ɑ(?=n)', 'ɔ̃ː', description='/ɑ/ > /ɔ̃ː/ before /n/ in coda')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ær/ > /ar/
    word.sub('ær(?![mn])', 'ar')
    # Short /æ/ > /e/
    word.sub('æ(?!ː|.̯)', 'e', description='Short /æ/ > /e/')
    if not word.in_region(NorthFrisianIslands):
        word.sub('æː', 'eː')
 
    # /eu̯, iu̯/ > /i̯uː/
    word.sub('eu̯(?=w)', 'i̯uː', description='/eu̯/ > /i̯uː/ before /w/')
    word.sub('iu̯', 'i̯uː')
    # /eu̯/ > /i̯aː/
    word.sub('eu̯', 'i̯aː')
    # /ɑu̯/ > /ɑː/
    word.sub('[ɑa]u̯', 'aː')
    # /ɑi̯/ monophthongizes to /æː/ in velar contexts
    # velar element can be the following consonant or the vowel of the next syllable
    word.multisub(
        patterns=[
            f'[ɑa]i̯(?=[kɡɣxw]|[{CONSONANTS}]*u)',
            f'æi̯(?=[kɡɣxw]|[{CONSONANTS}]*u)'
        ],
        repls=['æː', 'ɛː'],
        description='/ɑi̯, æi̯/ monophthongize to /æː, ɛː/ in velar contexts'
    )

    # /ββ, ɣɣ/ > /bb, ɡɡ/
    word.sub('ββ', 'bb')
    word.sub('ɣɣ', 'ɡɡ')

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{VOWELS}][̯̃ː]*)[fβv](?=ˈ?[{VOWELS}])', r'^[fβv]', rf'[fβv](?=$|[{CONSONANTS}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # /k, ɣ/ palatalize to /ʦ, j/ adjacent to (stressed) front vowels
    word.set_rule(
        patterns=[r'ɣ+(?=ˈ[eɛiɪj])',
                  r'(?<!s)k+(?=ˈ[iɪj])',
                  r'([eɛiɪj]̯?ː?)ɣ+(?=$)',
                  r'([eɛiɪj]̯?ː?)ɣ+(?!̥)',
                  ],
        repls=['j', 'ʦ', r'\1j', r'\1j'],
        exception=['[jʦ]ˈ?ɪə̯'],  # for West Frisian <ea>
        description='/k, ɣ/ palatalize to /ʦ, j/ adjacent to front vowels'
    )

    # Initial /xʷ/ > /hw/
    word.sub('^xʷ', 'hw', description='Initial /xʷ/ > /hw/')
    # Intervocalic /xʷ/ > /h/ > ∅
    word.sub(fr'([{VOWELS}ː̯̃])xʷ(?=[{VOWELS}])', r'\1h', description='Intervocalic /xʷ/ > /h/')
    word.sub(fr'([{VOWELS}ː̯̃])h(?=[{VOWELS}])', r'\1', description='Intervocalic /h/ > ∅')
    # Resulting hiatus resolution
    word.multisub(
        patterns=['ˈea', 'aa', rf'([{VOWELS}])ːə'],
        repls=['ˈi̯aː', 'aː', r'\1ː'],
        description='Hiatus resolution')

    # /Cʷe, Cʷɛ/ sequences round mid-vowel to /Cʷo, Cʷɔ/
    word.multisub(
        patterns=[r'(?!^)ʷ(ˈ)?e(?!r)', r'(?!^)ʷ(ˈ)?ɛ(?!r)'],
        repls=[r'ʷ\1o', r'ʷ\1ɔ'],
        description='/Cʷe, Cʷɛ/ sequences round mid-vowel to /Cʷo, Cʷɔ/'
    )
    # Labialized velars merge with plain velars
    word.multisub(
        patterns=['ʷ(?=ˈ)', r'((?<!ŋ)[^ŋ])ʷ(?!$)', 'ʷ'],
        repls=['', r'\1\1', ''],
        description='Labialized velars merge with plain velars: /Cʷ/ > /C, CC/'
    )

    # Final /ɣ/ > [ɣ̥]
    word.set_rule(patterns=['ɣ$'], repls=['ɣ̥'], description='Final /ɣ/ > [ɣ̥]')

    # Initial /ɣ/ > /ɡ/ (not in East Frisian)
    if not word.in_region(EastFrisia):
        word.sub('^ɣ', 'ɡ', description='Initial /ɣ/ > /ɡ/')

    # Break up illegal consonant clusters at end of words
    word.sub(
        fr'([{OBSTRUENTS}])([{LIQUIDS}{NASALS}])$',
        r'\1e\2',
        description='Insert /e/ to break up illegal consonant clusters at end of words',
    )

    # Short /e/ and /i/ undergo "breaking" to /iu/ before /xx/, /xs/, /xt/
    # seemingly also: /ŋɡ/ (plus back vowel?), e.g. <siunga> (but not <finger>)
    word.sub(r'(ˈ?)[ei](?=x[xst]|ŋɡ(?=[ɑaoɔu]))',
             r'j\1u',
             exception=[f'[{CONSONANTS}][{CONSONANTS}]jˈ?u'],
             description='Short /e/ and /i/ undergo "breaking" to /iu/ before /xx/, /xs/, /xt/, /ŋɡV/')
    
    return word


def toOldFrisian(word, **kwargs):
    word.set_stage('Old Frisian')

    # Remaining /ai̯/ > /ɛː/ (in non-velar contexts)
    word.sub(r'[ɑa]i̯', 'ɛː', description='/ai̯/ > /ɛː/ in non-velar contexts')
    # /æː/ (from Proto-Germanic *ai in velar contexts) > /aː/
    word.sub('æː', 'ɛː', description='/æː/ (from Proto-Germanic *ai in velar contexts) > /aː/')

    # /y/ merged with /ø/
    word.sub('y(?!̯)', 'ø', description='/y/ merged with /ø/')

    # i-mutation of /o/ (except before fricatives) and /u/ results in /eː/ (Bremmer, 2009)
    # Front rounded vowels are unrounded /ø(ː), øy̯/ > /e(ː), ei̯/
    word.multisub(
        patterns=['øy̯', '[øœ]'],
        repls=['ei̯', 'e'],
        description='Front rounded vowels are unrounded /ø(ː)~œ(ː), øy̯/ > /e(ː), ei̯/'
    )
    word.sub('ei̯', 'ɛː')

    # Loss of /-i/ suffix on nouns
    if NOUN_TAG in word.pos:
        word.sub('(?<!ˈ)i$', '', description='Loss of /-i/ suffix')


    word.set_stage("Late Old Frisian")

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{VOWELS}](?!ː|(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    # Mid vowels lengthen before /r, l, n/ plus /n, d, ð/
    word.sub(fr'([ɛeɔo]̃?)(?=[lr][tdðθn]|n[tdðθ])', r'\1ː', description='Mid vowels lengthen before /r, l, n/ plus dental consonant')
    # /oː/ lowers to /ɔː/ before tautosyllabic /r/
    word.sub_syl('oː(?=[rl][tdðθn])', 'ɔː',  syl_type='CLOSED', use_context=True, description='/oː/ lowers to /ɔː/ before tautosyllabic /r, l/ plus dental consonant')
    return word


def toInsularNorthFrisian(word, **kwargs):
    word.set_stage("Proto-Insular North Frisian")

    # /iː/ shortened to /i/ (not before /v/?)
    word.sub('iː(?!v|$)', 'i', description='/iː/ shortened to /i/', uncertain=True)

    # /øː~œː/ from *ō + i-mutation merges with *ē₂ (PG /eː/) as /eː/
    word.multisub(
        patterns=['øy̯', '[øœ]ː', 'yː'],
        repls=['ei̯', 'eː', 'iː'],
        description='Front rounded vowels are unrounded /øː~œː, øy̯, yː/ > /eː, ei̯, iː/'
    )
    word.sub('ei̯', 'eː')
    
    # Short /y/ merges with /ø/
    word.sub('y(?!ː|.?̯)', 'ø', description='Short /y/ merges with /ø/')

    # *ē₁ (Proto-Germanic /ɛː/ > Proto-Frisian /ɑː~æː/) merges with PG *ai as /ɛː/
    word.sub('æː', 'ɛː')
    # Remaining /ɑi̯/ > /ɛː/
    word.sub('[ɑa]i̯', 'ɛː')
    
    # /æi̯/ > /eː/
    word.sub('æi̯', 'eː')
    
    # Borrowings from Middle Low German
    word = word.loan_from(
        etyma=[
            "ˈɛːlɑz", # EEL
        ],
        # patterns=['ɔː'],
        # repls=['oː'],
        source=MiddleLowGerman,
        description="Borrowed from Middle Low German"
    ) 

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{VOWELS}](?!ː|(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    return word


def toMiddleFrisian(word, **kwargs):
    word.set_stage('Middle Frisian')
    
    # Unstressed long vowels are shortened
    word.sub(rf'(?<![ˈ̯])([{VOWELS}])ː', r'\1', description='Unstressed long vowels are shortened')
    
    # /eː/ lowers to /ɛː/ before tautosyllabic /r/
    # (NB: later than /oːr/ > /ɔːr/, which occurred in late Old Frisian; lengthened /eː/ remained as such in Old Frisian )
    word.sub_syl('eː(?=r)', 'ɛː',  syl_type='CLOSED', description='/eː/ lowers to /ɛː/ before tautosyllabic /r/')
    
    # Initial /h/ lost before sonorants
    word.sub('h(?=[nrlw])', '', description='Initial /h/ lost before sonorants')

    # Borrowings from Middle English
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT
        ],
        # patterns=['ɔː'],
        # repls=['oː'],
        source=MiddleEnglish,
        description="Borrowed from Middle English"
    )

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if VERB_TAG in word.pos:
        word.sub('ən$', 'ə', description='Verbal /-ən/ suffix reduces to /-ə/')

    # Stressed vowels lengthen in open syllables (East Frisia only?)
    if word.in_region(EastFrisia): # Insular North Frisian too?
        word.sub_syl(
            rf'(ˈ[{VOWELS}]̃?)(?![ː̃]|.?̯)',
            r'\1ː',
            syl_type='OPEN',
            coda_glide_as_open=False,
            description='Stressed vowels lengthen in open syllables')
    
    # Non-initial single /ɡ/ > /ɣ/
    word.sub(r'([^ŋɡ])ɡ(?!ɡ)', r'\1ɣ', description='Non-initial single /ɡ/ > /ɣ/')
    # Loss of gemination
    word.transform(degeminate, phones=list(CONSONANTS), description='Loss of gemination')
    # Vowels lengthen before NC
    if not word.in_region(NorthFrisia):
        word.sub(rf'(ˈ[{VOWELS}]̃?)(?=n[{CONSONANTS}])', r'\1ː', description='Stressed vowels lengthen before NC')

    # Borrowings from Middle Low German
    etyma = [
        "θrˈukkijɑnɑ̃", # PRESS
    ]
    if word.in_region(NorthFrisianIslands, WestFrisia, EastFrisia):
        # 'SPEECH' loaned from Middle Low German, except Mainland North Frisian
        etyma.extend([
            "sprˈɑːku", # SPEECH
        ])
    if word.in_region(EastFrisia, NorthFrisianIslands):
        etyma.extend([
            "rˈɑu̯kiz", # REEK / SMOKE
            "θˈiŋɡɑ̃", # THING
        ])
    if word.in_region(EastFrisia, NorthFrisia) and not word.in_region(NorthFrisianIslands):
        etyma.extend([
            "wˈɑtɔːr", # WATER
        ])
    loanPatterns = ['ɑɑ̯', 'ʋ', r'[̥̊]', 'ɔː',
                    'ən$', # verbal infinitive
    ]
    loanRepls = ['ɑː', 'w', '', 'oː', 'ə']
    if word.in_region(NorthFrisianIslands):
        loanPatterns.append('ə$')
        loanRepls.append('')
    word = word.loan_from(
        etyma=etyma,
        patterns=loanPatterns,
        repls=loanRepls,
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    if word.in_region(NorthFrisia):
        word.sub('aː', 'oː')
        word.sub_syl(rf'ˈa(?!ː|.?̯)', 'ˈaː', syl_type='OPEN', illegal_coda=['x'], description='Stressed /a/ lengthens in open syllables')
        if word.in_region(NorthFrisianIslands):
            # Loss of final schwa
            if word.is_pos(VERB_TAG):
                word.sub('(?<![̯j])ə$', '', description='Loss of final schwa')
            else:
                word.sub('(?<!̯)ə$', '', description='Loss of final schwa')
        if word.is_pos(VERB_TAG):
            word.sub('jə$', 'ə', description='Verbal infinitive /-jə/ simplifies to /-ə/')
    
    # Borrowings from Dutch / Low Franconian
    if word.in_region(WestFrisia):
        word = word.loan_from(
            etyma=[
                "mˈɑnnz", # MAN
                "plˈɑntu", # PLANT
            ],
            patterns=['ɑ(?!ː)', 'ə$', 'ɫ'],
            repls=['a', '', 'l'],
            source=MiddleDutch,
            description="Borrowed from Middle Dutch"
        )

    return word

def toModernFrisian(word, **kwargs):
    word.set_stage('Modern Frisian')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    if not word.in_region(WestFrisia):
    # East + North Frisian
        word.sub('eu̯', 'iː')

    # /θ/ > /t/ initially, /d/ elsewhere
    # Except in pronouns, articles, > /d/
    if PRONOUN_TAG not in word.pos:
        word.sub('^θ', 't', description='/θ/ > /t/ initially')
    else:
        word.sub('^θ', 'd', description='Initial /θ/ > /d/ in pronouns')
    
    # Modern North Frisian (shared by insular and mainland dialcts)
    if word.in_region(NorthFrisia):
        return toModernNorthFrisian(word, **kwargs)
    
    # East and West Frisian
    else:
        word.sub('ðər', 'r', description='/ðər/ reduces to /r/')
        
        # /ð/ > /d/
        word.sub('θ', 'd', description='Non-initial /θ/ > /d/')
        word.sub('ð', 'd')
        
        # /ʣ/ > /z/
        word.sub('ʣ', 'z')
        
        # West Frisian
        if word.in_region(WestFrisia):
            return toWestFrisian(word, **kwargs)
        
        # East (Saterland) Frisian
        elif word.in_region(EastFrisia):
            return toSaterlandFrisian(word, **kwargs)

    return word


def toWestFrisian(word, **kwargs):
    word.set_stage("West Frisian")

    if ADJECTIVE_TAG in word.pos:
        word.sub('ə$', '', description='Adjectives lose /-ə/ suffix')

    # /nd/ simplifies to /n/ within a syllable
    word.multisub(
        patterns=['nd̥?'],
        repls=['n'],
        syl_type='CLOSED',
        description='/nd/ simplifies to /n/ within a syllable'
    )

    # /t/ > /ʦ/ before /j/
    word.sub(f't(j|ˈ?i̯)', r'ʦ\1', description='/t/ > /ʦ/ before /j/')

    # /al/ > /ɔː/ before another consonant
    word.sub(fr'al(?=[{CONSONANTS}])', 'ɔː', description='/al/ > /ɔː/ before another consonant')
    word.sub('i̯aː', 'iə̯')
    word.sub(r'(ˈ?)i̯uː', r'j\1oː', description='/i̯uː/ > /joː/')
    word.sub(r'(ˈ?)iu̯', r'j\1y', description='/i̯u/ > /jy/')

    # Short /i/ laxens to /ɪ/
    word.sub(rf'i(?!ː|.?̯)', 'ɪ', description='Short /i/ laxens to /ɪ/')
    # /iː/ shortens before /t, n, ŋ, k/ and word finally but does not laxen
    word.sub_syl(r'iː(?=[tnŋk])', r'i', syl_type='CLOSED', description='/iː/ shortens but does not laxen')
    word.sub(r'iː$', r'i', description='/iː/ shortens but does not laxen')
    # /y/ > /ø/
    word.sub('y', 'ø')

    # Long vowels break into diphthongs
    word.multisub(
        patterns=['[eɛ]ː(?!rn)', '(?<!̯)aː(?!j)', 'oːw', 'uː$', 'oː(?![mn])', '(?<!j)ˈoː(?=n)', 'jˈoː', 'ɔː(?=r)'],
        repls=['iə̯', 'ɪə̯', 'ɔu̯', 'ou̯', 'uə̯', 'ˈoə̯', 'ˈøə̯', 'oə̯'],
        description='Long vowels break into diphthongs'
    )
    # /or/ > /oə̯/
    # /r/ retained only in open syllables OR if not followed by another obstruent
    word.multisub(
        patterns=[fr'(?<=ˈ)or(?![{OBSTRUENTS}])', r'(?<=ˈ)or'],
        repls=['oə̯r', 'oə̯'],
        syl_type='ALL',
        description='/or/ > /oə̯(r)/'
    )
    # /ɑː/ > /aː/
    word.sub('ɑː', 'aː')
    # /iə̯/ > /iː/ before velars
    word.sub('iə̯(?=[kɡɣx])', 'iː', description='/iə̯/ > /iː/ before velars')
    # /iə̯/ > /jɪ/ in closed syllables ending in a plosive
    word.sub_syl(
        rf'(ˈ)iə̯(?=l?[{PLOSIVES}])',
        r'j\1ɪ',
        syl_type='CLOSED',
        use_context=True,
        exception=[rf'^[{CONSONANTS}][{CONSONANTS}]j'], # blocked if preceded already by two consonants in syllable onset
        description='/iə̯/ > /jɪ/ in closed syllables ending in a plosive'
    )

    # /Crj/ > /Cr/
    word.sub(fr'([{CONSONANTS}]r)j', r'\1', description='/Crj/ > /Cr/')

    # Stressed /u/ lengthens before /NC/
    word.sub(f'ˈu(?=[nŋ][{CONSONANTS}])', 'ˈuː', description='Stressed /u/ lengthens before /NC/')
    # Stressed /u/ lengthens before /ɣ/
    word.sub(f'ˈu(?=ɣ)', 'ˈuː', description='Stressed /u/ lengthens before /ɣ/')
    
    # Short /u/ lowered to /o/
    word.sub('u(?!ː|.?̯)', 'o', description='Short /u/ lowered to /o/')
    
    # /r/ lost before coronals /n, s, t, d/
    word.sub('r(?=[nstd])', '', description='/r/ lost before coronals /n, s, t, d/')
    
    word.multisub(
        patterns=['^w', 'w'],
        repls=['ʋ', 'v'],
        description='/w/ > /ʋ~v/'
    )

    # /ej/ > /ɛi̯/
    word.sub('[eɛ]j', 'ɛi̯')

    # /x/ > /χ/
    word.sub('x', 'χ')

    # /sj/ > /ɕ/
    word.sub('sj', 'ɕ')

    # Final obstruent devoicing
    word.set_rule(finalDevoicing,
                  phones=['b', 'd', 'ɡ', 'v', 'z', 'ɣ'],
                  devoice_dict=FRISIAN_DEVOICE_MAP,
                  description='Final obstruent devoicing'
    )

    # Short mid vowels laxen
    word.multisub(
        patterns=[
                rf'o(?!ː|.?̯)',
                rf'e(?!ː|.?̯)',
                ],
        repls=['ɔ', 'ɛ',],
        description='Short mid vowels laxen'
    )

    return word


def toSaterlandFrisian(word, **kwargs):
    word.set_stage("Saterland Frisian")
    
    word.sub('̃', '', description='Loss of nasal vowels')
    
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

    # /ɛː/ > /eː/ before /r/
    word.sub('ɛː(?=r)', 'eː', description='/ɛː/ > /eː/ before /r/')
    # /r/ lost before /d, t/
    word.sub('r(?=[td])', '', description='/r/ lost before /d, t/')
    # /r/ > /d/ before /n/
    word.sub('r(?=n)', 'd', description='/r/ > /d/ before /n/')
    # Schwa epenthesis between /d/ and /n/
    # /rn/ > /rən/ > /dən/
    word.sub('dn', 'dən', description='Schwa epenthesis between /d/ and /n/')

    # /ɔː~oː, eː/ diphthongize to /oːu̯, ɛɪ̯/
    word.multisub(
        patterns=['[oɔ]ː(?![nŋr])', fr'[oɔ]ː(?!n$|[ŋr]|u̯)'],
        repls=['oːu̯', 'oːu̯'],
        description='/ɔː, oː/ > /oːu̯/'
    )
    word.sub('eː', 'ɛɪ̯')
    # /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː')
    # /ɛː/ > /eː/
    word.sub('ɛː', 'eː')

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
                rf'u(?![ː̯])',
                ],
        repls=['ɪ', 'ɔ', 'ɛ', 'ʊ'],
        description='Short vowels laxen'
    )

    # /iː/ shortens before voiceless stops but does not laxen
    word.sub_syl(r'iː(?=[ptk])', r'i', syl_type='CLOSED', description='/iː/ shortens but does not laxen')

    # Vowels lengthen in monosyllabic words ending in lenis consonant
    word = MonosyllabicLengtheningBeforeLenisConsonant(
        word,
        exception=[r'[ɪʊ]ː'],
    )

    return word


def toModernNorthFrisian(word, **kwargs):
    word.set_stage("Modern North Frisian")
    word.end_rule('Intervocalic fricative voicing')

    # /uː/ > /yː/
    word.sub('ˈuː', 'ˈyː', description='/uː/ > /yː/')
    # /jyː/ > /iː/
    word.sub('jˈyː', 'ˈiː', description='/jyː/ > /iː/')
    # Mainland: /yː/ > /øː/ before sonorants
    if not word.in_region(NorthFrisianIslands):
        word.sub('yː(?=[nmlrjw])', 'œː', description='/yː/ > /œː/ before sonorants ')
    # /yː/ shortens to /y/
    word.sub('yː(?![rl])', 'y', description='/yː/ shortens to /y/')

    if word.in_region(NorthFrisianIslands):
        # Unstressed vowels reduce to /ə/
        word.multisub(
            patterns=[rf'(?<!ˈ)[{VOWELS}](?!ː|(.?̯)|̃)', r'ə+'],
            repls=[r'ə', 'ə'],
            description='Unstressed vowels reduce to /ə/')
    if ADJECTIVE_TAG in word.pos:
        word.sub('ə$', '', description='Adjectives lose /-ə/ suffix')

    # /nd, ld/ > /nʲ, lʲ/ in coda, simplify to /n, l/ intervocalically
    word.sub_syl(r'ː?([nl])d', r'\1ʲ', description='/nd, ld/ > /nʲ, lʲ/ and shorten preceding vowel')
    word.sub(r'([nl])d', r'\1', description='/nd, ld/ simplify to /n, l/ intervocalically')

    word.sub('[aɑ]ː', 'ɔː')
    word.sub('ɔː(?=r)', 'oː', description='/ɔː/ > /oː/ before /r/')
    if not word.in_region(NorthFrisianIslands):
        word.sub('ɔː(?!.ʲ)', 'ɒː', description='/ɔː/ > /ɒː/')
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
    if not word.in_region(NorthFrisianIslands):
        word.sub('ˈ[eɛ]ː(?!r$)', 'ˈiː', description='/ɛː, eː/ > /iː/')
    else:
        word.sub('ˈɛː', 'ˈiː', description='/ɛː/ > /iː/')
    word.sub('[ɛe]j', 'ɛi̯', description='/ɛj~ej/ > /ɛi̯/')
    if word.in_region(NorthFrisianIslands):
        word.sub('ɛi̯', 'aɪ̯')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')
    
    word.sub('i̯uː', 'yː', description='/i̯uː/ > /yː/')
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')

    # Mainland loss of final schwa
    # In Mainland North Frisian, schwa is retained on verbal infinitives but lost on nouns/adjectives
    if not word.in_region(NorthFrisianIslands):
        if VERB_TAG not in word.pos:
            word.sub('ə$', '', description='Loss of final schwa')

    # /tj/ > /tʲ/
    word.sub('tj', 'tʲ')

    if not word.in_region(NorthFrisianIslands):
        # Mainland: /e/ lengthens before /n/ in coda
        word.sub_syl('e(?=n)', 'eː', exception=[f'eːn[{CONSONANTS}][{CONSONANTS}]'], syl_type='CLOSED', description='/e/ lengthens before /n/ in coda')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?![ː̯])',
                rf'o(?!ː)',
                rf'e(?!ː)',
                rf'u(?!ː)',
                rf'y(?!ː)',
                rf'ø(?!ː)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ', 'ʊ', 'ʏ', 'œ'],
        description='Short vowels laxen'
    )
    
    # Insular: Schwa epenthesis before final /rɣ/ > /rəɣ/
    # Mainland: Final /rɣ/ > /rj/ > /ri/
    if word.in_region(NorthFrisianIslands):
        word.sub(r'rɣ([̥̊])?$', r'rəɣ\1', description='Schwa epenthesis before final /rɣ/ > /rəɣ/')
    else:
        word.sub('rɣ[̥̊]?$', 'ri', description='Final /rɣ/ > /rj/ > /ri/')
        word.sub(f'l([{FRICATIVES}][̥̊]?)$', r'lə\1', description='Schwa epenthesis before final /l/ + fricative')

    # Mainland: intervocalic /ɣ/ > /w/~/j/
    if not word.in_region(NorthFrisianIslands):
        word.sub(rf'(?<=[{VOWELS}ː̯])ɣ(?=ˈ?[{VOWELS}])', 'w', exception=['[yʏiɪ]ː?w'], description='Intervocalic /ɣ/ > /w/')
        word.sub(rf'(?<=[{VOWELS}ː̯])ɣ(?=ˈ?[{VOWELS}])', 'j', description='Intervocalic /ɣ/ > /j/ following front vowels')
    # /w/ deletes before rounded vowels
    word.sub('w(?=ˈ?[uʊoɔøœyʏ])', '', description='/w/ deletes before rounded vowels')
    word.sub('w', 'v')

    # Borrowings from Modern Low German
    o_target = 'ɔː' if word.in_region(NorthFrisianIslands) else 'ɒː'
    borrowingEtyma = [
        "wˈɛːpnɑ̃", # WEAPON
        "wˈundrɑ̃", # WONDER
    ]
    if word.in_region(NorthFrisianIslands):
        borrowingEtyma.extend([
            "jˈɛːrɑ̃", # YEAR
            "mˈɑnnz", # MAN
        ])
    else:
        borrowingEtyma.extend([
            "brˈɔːθɛːr", # BROTHER
        ])
    word = word.loan_from(
        etyma=borrowingEtyma,
        patterns=['ʋ', 'ɔː', 'aʊ̯', '[nm]̩', 'ʒ'],
        repls=['v', o_target, 'ɔu̯', 'ən', 'j'],
        source=NorthernLowSaxon,
        description="Borrowed from Modern Low German"
    )

    # Stressed low back vowels lengthen before /x/
    word.sub(rf'(ˈ[ɑɒɔo])x', r'\1ːx', description='Stressed low back vowels lengthen before /x/')

    # Mainland: /a/ subsequently backs to /ɒ/ before /x/
    if not word.in_region(NorthFrisianIslands):
        word.sub('a(?=x)', 'ɒ', description='/a/ backs to /ɒ/ before /x/')


    # Mainland: Stressed /ɪ/ lowers to /ə/
    # Mainland: /ə/ further lowers to /a/
    if not word.in_region(NorthFrisianIslands):
        word.sub('ˈɪ', 'ˈə', description='/ɪ/ lowers to /ə/')
        word.sub('ˈə', 'ˈa', description='/ə/ further lowers to /a/')
        word.sub('ˈa(?=ŋ)', 'ˈai̯', description='/a/ > /ai̯/ before /ŋ/')

        # Loanwords from Danish/Jutlandic
        word = word.loan_from(
            etyma=[
                "xrˈiŋɡɑz", # RING
            ],
            patterns=['ʁ', 'ˀ', 'e(?!ː)'],
            repls=['ʀ', '', 'ɛ'],
            source=SouthJutlandic,
            description="Borrowed from Danish/Jutlandic"
        ) 

    # /ɣ̥/ merged with /x/
    word.sub('ɣ̥', 'x', description='/ɣ̥/ merged with /x/')
    # /ɣ̥/ > /ç/ after front vowels
    word.set_rule(
        patterns=[r'([yʏiɪøœeɛ]ː?)(ɣ̥|x)'],
        repls=[r'\1ç'],
        description='/x~ɣ̥/ > /ç/ after front vowels'
    )

    word.sub('sj', 'ʃ')
    if word.in_region(NorthFrisianIslands):

        # Insular: /sk/ > /ʃ/ before /i, j/ only
        word.sub('sk(?=ˈ?[ij])', 'ʃ', description='Insular North Frisian: /sk/ > /ʃ/ before /i/ only')
        
        # Postvocalic /d/ > /ð/, postvocalic but not intervocalic /ð~θ/ > /ɾ/
        word.sub(rf'([{VOWELS}][ː̯]*)d', r'\1ð', description='Postvocalic /d/ > /ð/')
        # /ðj/ > /j/
        word.sub('ðj', 'j')
        word.sub(rf'([{VOWELS}][ː̯]*)[ðθ](?=[^ˈ{VOWELS}]|$)', r'\1ɾ', description='Non-intervocalic /ð~θ/ > /ɾ/')
        
        # /oː/ > /uː/ > /ua̯/ before /r~ɾ, l, n/
        word.sub('oː(?=[rɾln])', 'ua̯', description='/oː/ > /uː/ > /ua̯/ before /r~ɾ, l, n/')
        
        # /r/ in syllable coda before an obstruent > /x/
        word.sub_syl(rf'r(?=[{OBSTRUENTS}]$)', 'ʁ̥', syl_type='CLOSED', description='/r/ in coda before obstruents > /ʀ̥/')

        # Postvocalic /r/ is vocalized to /ɐ/
        word.multisub(
            patterns=[fr'ər(?=$|[{CONSONANTS}]|ə$)', rf'([{VOWELS}][ː̯]?)r(?=$|[{CONSONANTS}]|ə$)', 'ɐə', 'a̯ɐ'],
            repls=['ɐ', r'\1ɐ', 'ɐ', 'a̯'],
            description=f'Postvocalic /r/ is vocalized to /ɐ/')

        # Allophonic aspiration of voiceless stops before stressed syllables
        word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')
        
    else:  # Mainland
        word.sub('oː', 'uː')
        # /uː/ > /yː/ except before /r/, velars, and labials
        word.sub('uː(?![mbpfvrkx])', 'yː', description='/uː/ > /yː/ except before /r/, velars, and labials')
        word.sub('r', 'ʀ')
        word.sub('sk', 'ʃ')
        # /ð/ > /d/ before consonants
        word.sub(fr'ð(?=[{CONSONANTS}])', 'd', description='/ð/ > /d/ before consonants')
        # /ð/ > /z/ elsewhere
        word.sub('ð', 'z')

    # Voiceless consonants following stressed vowels become voiced (similar to Danish and North Low Saxon)
    # seemingly only /t/ > /d/, only in Mainland
    if not word.in_region(NorthFrisianIslands):
        word.sub(rf'([{VOWELS}]ː?([{VOWELS}]̯)?)t(?!$|[{CONSONANTS}])', r'\1d', description='/t/ > /d/ after stressed vowels')
    
    # /eː/ > /iː/ in open syllables
    word.sub_syl('eː', 'iː', syl_type='OPEN', description='/eː/ > /iː/ in open syllables')
    
    # Mainland: /iː/ palatalizes following coronal consonant
    if not word.in_region(NorthFrisianIslands):
        word.sub(r'(?<=ˈ[iɪyʏœø])(ː?[tdnl])(?!ʲ)', r'\1ʲ', description='Front vowels palatalize following final coronal consonant')
    # Palatalized coda fronts preceding vowel
    word.multisub(
        patterns=['[aɔ](?=.ʲ)'],
        repls=['œ'],
        description='Palatalized coda fronts preceding vowel'
    )
    # Insular: Palatalization subsequently lost after front vowels
    if word.in_region(NorthFrisianIslands):
        word.sub(r'([œ].)ʲ', r'\1', description='Palatalization lost after front vowels')

    # Mainland: Final obstruent devoicing
    # Final obstruent devoicing
    if not word.in_region(NorthFrisianIslands):
        northFrisianDevoiceMap = FRISIAN_DEVOICE_MAP.copy()
        northFrisianDevoiceMap['z'] = 'z̥'
        word.set_rule(finalDevoicing,
                    phones=['b', 'd', 'ɡ', 'v', 'z', 'ɣ'],
                    devoice_dict=northFrisianDevoiceMap,
                    description='Final obstruent devoicing'
        )

    return word


ProtoFrisian = Lect(
    name = "Proto-Frisian",
    ancestor = ProtoIngvaeonic,
    innovations = [toAngloFrisian, toProtoFrisian],
    regions = [Frisia],
)

OldFrisian = Lect(
    name = "Old Frisian",
    ancestor = ProtoFrisian,
    innovations = [toOldFrisian]
)

MiddleFrisian = Lect(
    name = "Middle Frisian",
    ancestor = OldFrisian,
    innovations = [toMiddleFrisian]
)

WestFrisian = Lect(
    name = "West Frisian",
    ancestor = MiddleFrisian,
    innovations = [toModernFrisian],
    regions = [WestFrisia]
)

SaterlandFrisian = Lect(
    name = "Saterland Frisian",
    ancestor = MiddleFrisian,
    innovations = [toModernFrisian],
    regions = [EastFrisia]
)

InsularNorthFrisian = Lect(
    name = "Insular North Frisian",
    ancestor = ProtoFrisian,
    innovations = [toInsularNorthFrisian, toMiddleFrisian, toModernFrisian],
    regions = [NorthFrisianIslands]
)

MainlandNorthFrisian = Lect(
    name = "Mainland North Frisian",
    ancestor = MiddleFrisian,
    innovations = [toModernFrisian],
    regions = [NorthFrisia]
)
