import re

from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.Ingvaeonic.LowGerman import MiddleLowGerman
from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import OldEastNorse, RUNIC_R
from datasets.Germanic.transforms.NorthGermanic.WestScandinavian import toModernNorwegian
from datasets.Germanic.transforms.regions import (Dalarna, EastJutland, Jutland, Norway, 
                                                  SouthJutland, Sweden, WestJutland, Zealand)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FRICATIVES, GLIDES,
                                LIQUIDS, MASCULINE_TAG, NASALS, NEUTER_TAG, NOUN_TAG,
                                NUMERAL_TAG, OBSTRUENTS, PLOSIVES, PLURAL_TAG,
                                PRONOUN_TAG, SONORANTS, VERB_TAG,
                                VOICED_CONSONANTS, VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Dialect, Lect

oldDanish_label = "Old Danish"
oldSwedish_label = "Old Swedish"

def toDanish(word, **kwargs):
    word.set_stage(oldDanish_label) # ~ c. 1000

    # Vowel epenthesis between stem-final consonant and inflectional /ʀ/
    word.multisub(
        patterns=[fr'(?<=[{CONSONANTS}])({RUNIC_R})$'],
        repls=[r'e\1'],
        description='Epenthesis between stem-final consonant and inflectional /ʀ/'
    )

    # Intervocalic palatal coronals (except dentals?) become geminates
    word.sub(rf'([{VOWELS}][ː̯]*)([tdsl])ʲ(?=ˈ?[{VOWELS}])', r'\1\2\2', description='Intervocalic palatal coronals become geminates')

    # /øː/ > /uː/ before /l/ (uncertain)
    word.sub('øː(?=l)', 'uː', description='/øː/ > /uː/ before /l/', uncertain=True)
    
    # /øː, uː/ > /yː/ after palatals (but not preceding nasals)
    word.multisub(
        patterns=[r'j(ˈ)?[øu]ː(?![mnŋl])', r'(?<=[cɟçʝjʲ])(ˈ)?[øu]ː(?![mnŋl])'],
        repls=[r'\1yː', r'\1yː'],
        description='/øː, uː/ > /yː/ after palatals'
    )
    # /ɑː/ > /ɔː/ # c. 1200
    word.sub(r'ɑ(̃)?ː', r'ɔ\1ː', description='/ɑː/ > /ɔː/')

    # /rj/ simplifies to /r/ in onset
    word.sub_syl(fr'^([{CONSONANTS}]?)rj', r'\1r', description='/rj/ simplifies to /r/ in syllable onset')

    # /ɑ/ fronted to /a/ except before velar stops, and /r, m, ŋ/
    if not word.in_region(Norway):
        word.sub(fr'(?<!r)ɑ(?![kɡŋrm])', 'a', description='/ɑ/ fronted to /a/')

    # /tʲ/ > /ʨ/
    word.sub('tʲ', 'ʨ')

    # Loss of remaining palatalization (unsure when)
    word.sub('ʲ(?=ˈ[ɔouɑ])', 'j', description='/Cʲ/ > /Cj/ before back vowels')
    word.sub('ʝ', 'ɣ', description='/ʝ/ merges with /ɣ/')
    word.sub('ʲ', '', description='Loss of remaining palatalization')
    word.sub('mj', 'm', description='/mj/ simplified to /m/')
    word.end_rule("coronal palatalization", error_on_missing=False)

    if word.in_region(Norway):
        word.set_stage("Middle Dano-Norwegian")
    else:
        word.set_stage("Middle Danish")

    # Lengthening of stressed short vowels in open syllables
    word.sub_syl(
        rf'(ˈ[{VOWELS}])$',
        r'\1ː',
        #coda_glide_as_open=True,
        syl_type='OPEN',
        description='Lengthening of stressed short vowels in open syllables'
    )
    # Vowels lengthen if followed by only a single consonant
    # seemingly not before /ð/
    # does not affect pronouns
    if not word.is_pos(PRONOUN_TAG):
        word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', exception=['ːð'], description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Loss of inflectional /ʀ/ from masculine inflections
    if word.is_pos(NOUN_TAG, ADJECTIVE_TAG, PRONOUN_TAG, NUMERAL_TAG):
        if word.is_pos(NOUN_TAG) and not word.is_morph(MASCULINE_TAG):
            pass
        else:
            word.sub(f'e?{RUNIC_R}$', '', description='Loss of inflectional /ʀ/')
    # Remaining /ʀ/ merged with /r/
    word.sub(RUNIC_R, 'r', description='Remaining /ʀ/ merged with /r/')

    # /hw/ > /w/
    word.sub('h([wvʋ])', r'\1', description='/hw/ > /w/')

    # /w/ > /ʋ/
    word.sub('w', 'ʋ', description='/w/ > /ʋ/')

    # /θ/ > /ð/ in pronouns only
    if PRONOUN_TAG in word.pos:
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

    word.sub('θ', 't') # c. 1300s

    # Short /y/ > /ø/ before liquids
    word.sub_syl(fr'y(?=[rl])', 'ø', description='Short /y/ > /ø/ before liquids')

    # Borrowings from Middle Low German
    mlg_loanword_etyma=[
            "ɸˈelθuz", # FIELD
            "ɸrˈijɑz", # FREE
            "mˈɑxtiz", # MIGHT
            "plˈɑntu", # PLANT
            "plˈixti", # PLIGHT
            "plˈuːmɑː", # PLUM
            "sprˈɑːku", # SPEECH
    ]
    if not word.in_region(Norway):
        # SOAP also borrowed from Middle Low German in Danish but Dano-Norwegian retains earlier loanword from Old English
        mlg_loanword_etyma.extend([
            "sˈɑi̯pɔ̃ː", # SOAP
        ])
    word = word.loan_from(
        etyma=mlg_loanword_etyma,
        # Final devoiced obstruents of MGD reanalyzed as underlyingly voiceless,
        # since Danish did not have final obstruent devoicing 
        patterns=['b̥', 'd̥', 'ɡ̊', 'x'],
        repls=['p', 't', 'k', 'k'],
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    # Most unstressed vowels reduced to schwa, 11th to 14th centuries,
    word.sub(rf'(?<!ˈ)[{VOWELS}]ː?(?!̯)', r'ə', description='Unstressed vowels reduced to schwa')

    # /ɣ/ > /j/ adjacent to front vowels
    word.set_rule(
        patterns=[
            rf'([aeiøœɪʏɛæ]ː([{VOWELS}]̯)?)ɣ(?=$|[{SONORANTS}l])',
            rf'([eiøœɪyʏɛæ][ː̯̃]?)ɣ(?!ɣ)',
        ],
        repls=[
            r'\1j',
            r'\1j',
        ],
        exception=[r'iːj$'],
        description='/ɣ/ > /j/ adjacent to front vowels'
    )

    # /o/ > /ɔ/ before /v/
    # NB: must occur before merged with /w/ and before Bokmål diverges
    word.sub(r'ˈo(?=[ːˀ]?[ʋvw])', 'ˈɔ', description='/o/ > /ɔ/ before /v~ʋ~w/')

    # Danish lenition/occlusive weakening, c. 1375
    # /p, t, k/ following long stressed vowels become voiced
    # /ɣ/ becomes a glide, either /j/ or /w/ depending on preceding vowel
    # In Norway, only velars undergo lenition before sonorants
    danish_lenition_patterns = []
    danish_lenition_repls = []
    if not word.in_region(Norway):
        danish_lenition_patterns.extend([
            rf'([{VOWELS}]ː([{VOWELS}]̯)?)k(?=$|{SONORANTS})',
            rf'([ɑɒɐɔouʌʊy]ː([{VOWELS}]̯)?)ɣ(?=$|[{SONORANTS}l])',
            rf'([{VOWELS}]ː([{VOWELS}]̯)?)p(?=$|[{SONORANTS}l])',
            rf'([{VOWELS}]ː([{VOWELS}]̯)?)t(?=$|[{SONORANTS}l])',
            rf'([{VOWELS}]ː([{VOWELS}]̯)?)ʦ',
        ]),
        danish_lenition_repls.extend([
            r'\1ɡ',
            r'\1w',
            r'\1b',
            r'\1d',
            r'\1ʣ'
        ])
    danish_lenition_patterns.extend([
        rf'([{VOWELS}]ː([{VOWELS}]̯)?)k(?=[{NASALS}{LIQUIDS}{GLIDES}])',
    ])
    danish_lenition_repls.extend([
        r'\1ɡ',
    ])
    word.multisub(
        patterns=danish_lenition_patterns,
        repls=danish_lenition_repls,
        exception=['wj'],
        description='Danish lenition: /p, t, k, ʦ, ɣ/ following long stressed vowels > /b, d, ɡ, ʣ, w/'
    )
    
    # Postvocalic /ɡ/ merged with /ɣ/, except in Jutland
    if not word.in_region(Jutland):
        word.sub(rf"([{VOWELS}][ːˀ̯]?)ɡ(?!ɡ)", r"\1ɣ", description="Postvocalic /ɡ/ merged with /ɣ/")

    # /ç/ > /j/
    word.sub('ç', 'j')

    if VERB_TAG in word.pos:
        word.sub(rf'(?<=[{CONSONANTS}])j([ɑæaə])$', r'\1', description='Verbal infinitive /-Cjə/ simplifies to /-Cə/')

    # /j/ > /w/ after rounded high vowels
    word.sub(r'([uy]ː)j', r'\1w', description='/j/ > /w/ after rounded high vowels')
    if not word.in_region(Norway):
        # Postvocalic single /ʋ, d, ɡ~ɣ/ lenited to /w, ð, j~w/
        word.multisub(
            patterns=[rf'([{VOWELS}][ː̯̃ˀ]?)ʋ(?!v)',
                    rf'([{VOWELS}][ː̯̃ˀ]?)d(?!d)',
                    rf'([aeiøœɪyʏɛæ][ː̯̃ˀ]?l?)ɣ(?!ɣ)',
                    rf'([ɑɒɐɔouʌʊ][ː̯̃ˀ]?[lr]?)ɣ(?!ɣ)'],
            repls=[r'\1w', r'\1ð', r'\1j', r'\1w'],
            description='Postvocalic /ʋ, d, ɣ/ undergo lenition > /w, ð, j~w/'
        )

        # /uːw/ > /uː/ within a syllable
        word.sub_syl('uːw', 'uː')

    # /CWo, CWɔ/ sequences simplify to /Co, Cɔ/
    word.multisub(
        patterns=[r'(?!^)[ʋvw](ˈ)?o(?!r|i̯)', r'(?!^)[ʋvw](ˈ)?ɔ(?!r|i̯)'],
        repls=[r'\1o', r'\1ɔ'],
        description='/CWo, CWɔ/ sequences simplify to /Co, Cɔ/'
    )

    # Dano-Norwegian
    if word.in_region(Norway):
        return DanoNorwegian(word)

    # Postvocalic /ð/ undergoes lenition and velarization > /ð̞ˠ/
    word.sub(fr'([{VOWELS}r][ː̯]?)ð', r'\1ð̞ˠ', description='Postvocalic /ð/ undergoes lenition and velarization > /ð̞ˠ/')
    # /ð/ > /d/ elsewhere
    word.sub('ð(?![̞ˠ])', 'd', description='Non-postvocalic /ð/ > /d/')

    # /ɣ/ > /w/
    word.sub('ɣ', 'w')

    # Emergence of stød by 16th century (possibly as early as 1300s)
    # Heavy syllables according to stød:
    # Long vowel or diphthong with any coda: (C)VVC > (C)VVˀC
    # Any vowel with a complex coda: (C)V(V)CC > (C)V(V)CˀC
    # Short vowel with sonorant coda: (C)VS > (C)VˀS
    word.multisub(
        patterns=[
            rf'(ˈ[{VOWELS}])ː?([{CONSONANTS}])(?!\2)([{CONSONANTS}])',
            rf'(ˈ[{VOWELS}])ː([{VOICED_CONSONANTS}s])(?!ˀ)',
            rf'(ˈ[{VOWELS}])ː([{VOWELS}]̯)',
            rf'(ˈ[{VOWELS}][ː̯]?)([mnŋlrʁjwvʋðzɣ][̞ˠ]*)([{CONSONANTS}])',
            #rf'(ˈ[{vowels}]̯?)([mnŋlrjwvð])$',
            ],
        repls=[
            r'\1\2ˀ\3',
            r'\1ˀ\2' if word.in_region(Zealand, EastJutland) else r'\1ːˀ\2',
            r'\1ˀ' if word.in_region(Zealand, EastJutland) else r'\1ːˀ',
            r'\1\2ˀ\3'
            #r'\1ˀ\2',
            ],
        syl_type='ALL',
        # voiceless consonants in coda never trigger stød
        exception=['[sʦʣpbtdkɡ]ˀ', rf'ˀs(?=[{CONSONANTS}])', rf'ˀ[ʦʣ]', rf'rˀ[ptk]'],
        description='Heavy stressed syllables develop stød'
    )
    # Long final vowels also develop stød
    word.sub(rf'(ˈ[{VOWELS}])ː$', r'\1ˀ', description='Long final vowels develop stød')

    # Loss of any voiced plosives or fricatives in post-stød complex coda
    word.sub_syl(rf'(?<=[{CONSONANTS}]ˀ)[bdɡfvðszɣ]̞?ˠ?', r'', syl_type='ALL', description='Loss of voiced plosives or fricatives in post-stød complex coda')

    # /v/ merged with /ʋ/
    word.sub('v', 'ʋ', description='/v/ merged with /ʋ/')

    # Vowels lengthen if followed by only a single consonant
    # does not affect pronouns
    if not word.is_pos(PRONOUN_TAG):
        word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Long vowels shorten if followed by two consonants within a syllable
    word.sub_syl(rf'(ˈ[{VOWELS}])ː([{CONSONANTS}][{CONSONANTS}])', r'\1\2', description='Long vowels shorten if followed by two consonants') 

    # Loss of gemination
    word.sub(fr'([{CONSONANTS}])(ˀ)?\1', r'\1\2', description='Loss of gemination')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # /ə/ inserted between obstruent and final sonorant
    word.sub(fr'(?<=[{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$', r'ə\1', description='Schwa inserted between obstruent and final sonorant')

    # /ow/ > /u/ before a consonant
    word.sub(fr'[ou]w(?=ˀ?[{CONSONANTS}])', 'u', description='/ow, uw/ > /u/ before a consonant')

    # Lengthening of stressed short vowels in open syllables
    #word.sub_syl(rf'ˈ([{vowels}])$', r'ˈ\1ː', syl_type='OPEN', description='Lengthening of stressed short vowels in open syllables')

    word.set_stage('Modern Danish')

    # /y/ > /ø/ before nasals
    word.sub('y(?=[mnŋ])', 'ø', description='/y/ > /ø/ before nasals')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    # Voicing distinction lost on stops
    # Voiceless unaspirated stops reanalized and merged with devoiced unaspirated stops 
    word.multisub(
        patterns=['b|p(?!ʰ)', 'd|t(?!ʰ)', 'ɡ|k(?!ʰ)', 'ʣ'],
        repls=['b̥', 'd̥', 'ɡ̊', 'ʣ̥'],
        description='Voicing distinction lost on stops'
    )

    # Short /i/ > /e/
    word.multisub(
        patterns=['(?![ɐʁr])ɛ(?![ːˀɐʁr])', 'i(?![ː̯ˀɐ])'],
        repls=['e', 'e'],
        description='Short /i/ > /e/'
    )

    # /r/ > /ʁ/ (mid-18th century)
    word.sub('r', 'ʁ', description='skarre-R: /r/ > /ʁ/')

    # Postvocalic /ʁ/ is vocalized to /ɐ̯/
    word.multisub(
        patterns=['əʁ', rf'([{VOWELS}][ː̯ˀ]?)ʁ', fr'([{CONSONANTS}][̥̊ˀˠ]*)ʁə', 'ˀʁ', 'ɐə'],
        repls=['ɐ', r'\1ɐ', r'\1ɐ', 'ˀɐ', 'ɐ'],
        description='Postvocalic /ʁ/ is vocalized to /ɐ/')

    # Divergence of Jutlandic and Zealandic Danish
    # NB: currently randomly placed here, certainly not correct
    if word.in_region(Jutland):
        return toJutlandic(word, **kwargs)
    word.set_stage("Standard Zeelandic Danish")

    # /r/ affects surrounding vowels
    word.set_rule(
        patterns=[r'([rʁ]ˈ?)e', 'e(?=[rʁɐ])', r'([rʁ]ˈ?)ø', '[øy](?=[rʁɐ])', r'([rʁ]ˈ?)[øy](?!ː)', 'ɔ(?=[rʁɐ])', 'ɔɐˀ|ɔˀɐ'],
        repls=[r'\1ɛ', 'ɛ', r'\1œ', 'œ', r'\1œ', 'o', 'ɒˀ'],
        description='/r/ affects surrounding vowels'
    )

    # /ɛː/ > /eː/
    word.sub('ɛː', 'eː', description='/ɛː/ > /eː/')
    # /a/ > /æ/ except before /r/
    word.sub(r'(?<![rˈ])(ˈ)?a(?!r)', r'\1æ', description='/a/ > /æ/ except adjacent to /r/')
    # /æː/ > /ɛː/
    word.sub('æː', 'ɛː', description='/æː/ > /ɛː/')

    # Aspirated /tʰ/ becomes affricated
    word.sub('tʰ', 'ʦʰ', description='Aspirated /tʰ/ becomes affricated')
    
    # /tj~dj/ > /ʨ/
    word.sub('[td]̥?j', 'ʨ', description='/tj~dj/ > /ʨ/')
    # Vowel changes (when?)
    word.sub(r'ɔ(?=[jlmn])', r'ʌ', description='/ɔ/ > /ʌ/ before /j, l/ and nasals')
    word.multisub(
        patterns=[r'[ɛe]([ːˀ]*)?j', r'æ(ː)?j', r'[øœɔ](ˀ)?([ː]*)?j'],
        repls=[r'ɑ\1j', r'ɑ\1j', r'ʌ\1j'],
        description='Mid vowels lowered before /j/: /ɛj, ɔj~œj~øj/ > /ɑj, ʌj/')

    # /ɔ/ futher lowers to /ɒ/ before /ʋ/
    # NB: must occur before /ʋ/ merged with /w/, because /w/ from earlier /ɣ/ does not trigger this
    word.sub(r'ˈɔ(?=[ːˀ]?ʋ)', 'ˈɒ', description='/ɔ/ futher lowers to /ɒ/ before /ʋ/')

    # Cluster reduction
    word.multisub(
        patterns=[fr'([{FRICATIVES}][{NASALS}])([{PLOSIVES}][̥̊]?)',
                  fr'[ʦʣ]̥?(?=[{CONSONANTS}])',
                  'nd̥?(?!r)',
                  ],
        repls=[r'\1', r's', 'n'],
        description='Cluster reduction'
    )

    # Schwa/glide assimilation
    word.multisub(
        patterns=['ɑɐ̯?ˀ', 'ɑɐ̯?', r'([iy][ːˀ]*)j$', r'([uy][ːˀ]*)[w]$'],
        repls=['ɑˀ', 'ɑː', r'\1', r'\1'],
        description='Glides assimilate to preceding vowel'
    )

    # Post-vocalic /ʋ/ > /w/
    word.sub(rf'([{VOWELS}][ː̯ˀ]?)ʋ', r'\1w', description='/ʋ/ > /w/ except in syllable onset')

    return word


def toJutlandic(word, **kwargs):
    word.set_stage("Jutlandic Danish")
    
    # /ð̞ˠ/ > /j/
    word.sub('ð̞ˠ', 'j')

    # /nˀ/ > /ɲ/, > /jˀ/ in East Jutlandic
    if word.in_region(EastJutland):
        word.sub('nˀ', 'jˀ', description='/nˀ/ > /ɲˀ/ > /jˀ/')
    else:
        word.sub('nˀ', 'ɲ', description='/nˀ/ > /ɲ/')
    
    # SOUTH JUTLANDIC
    if word.in_region(SouthJutland):
        # /lˀ/ > /ʎ/
        word.sub('lˀ', 'ʎ')
    
    return word


def DanoNorwegian(word, **kwargs):
    word.set_stage("Dano-Norwegian")

    # Norwegian pronunciation reinstated
    # /a/ > /ɑ/
    word.sub('a', 'ɑ')
    
    # /ɛː/ > /eː/ except before /r/
    word.sub('ɛː(?!r)', 'eː')

    # # Danish lenition undone
    # # TODO should add word.undo() for reversing a sound change
    # word.if_inhistory(
    #     stage=oldDanish_label,
    #     hist_patterns=[rf"ˈ[{VOWELS}]+ː?[ptkʦɣ]"],
    #     patterns=[
    #         rf"(ˈ[{VOWELS}]+ː)b",
    #         rf"(ˈ[{VOWELS}]+ː)d",
    #         rf"(ˈ[{VOWELS}]+ː)[ɡɣ]",
    #         rf"(ˈ[{VOWELS}]+ː)ʣ",
    #         rf"(ˈ[{VOWELS}]+ː)[jw]",
    #     ],
    #     repls=[
    #         r"\1p",
    #         r"\1t",
    #         r"\1k",
    #         r"\1ʦ",
    #         r"\1ɡ",
    #     ],
    #     exception=['kn$'],
    #     description="Reversal of Danish lenition to reinstate Norwegian pronunciation"
    # )


    # Vowels lengthen before /r/ + voiced dental consonant
    word.sub_syl('ː?(?=r[θðdn])', 'ː', syl_type='CLOSED',
                 description='Vowels lengthen before /r/ + voiced dental consonant'
    )

    # Loss of intervocalic and postvocalic word-final dental fricatives with compensatory lengthening
    word.multisub(
        patterns=[fr'(?<![nlrː])ː?[θð]ə?(?=$|[{VOWELS}r])', 'əː'],
        repls=['ː', 'ə'],
        description='Loss of postvocalic and word-final dental fricatives with compensatory lengthening'
    )
    # Elsewhere dental and velar fricatives become stops /ð, ɣ/ > /d, ɡ/
    word.multisub(
        patterns=['ð', 'ɣ'],
        repls=['d', 'ɡ'],
        description='Dental and velar fricatives become stops /ð, ɣ/ > /d, ɡ/'
    )

    # /w, v/ > /ʋ/
    word.sub('[wv]', 'ʋ')

    # /ə/ inserted between obstruent and final sonorant
    word.sub(fr'(?<=[{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$', r'ə\1', description='Schwa inserted between obstruent and final sonorant')

    # Cluster reduction
    word.multisub(
        patterns=[fr'([{FRICATIVES}][{NASALS}])([{PLOSIVES}][̥̊]?)',
                  fr'[ʦʣ]̥?(?=[{CONSONANTS}])',
                  'nd(?!r)',
                  ],
        repls=[r'\1', r's', 'nn'],
        description='Cluster reduction'
    )

    # /kj/ > /c/
    word.multisub(
        patterns=['(?<!k)kʰ?j', '(?<!k)k(?=ʰ?ˈ?[iɪeɛyʏøœ])'],
        repls=['c', 'c'],
        description='/k/ palatalizes before front vowels and /j/'
    )

    # Stressed vowels lengthen in open syllables
    word.sub_syl(fr'(ˈ[{VOWELS}])$', r'\1ː', syl_type='OPEN', illegal_onset=['lj'], description='Vowels lengthen in open syllables')
    
    # /oː/ > /ʊː/
    word.sub('oː', 'ʊː')
    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː', description='/ɔː/ > /oː/')

    return word


def toOldSwedish(word, **kwargs):
    word.set_stage(oldSwedish_label) # c. 1225-1525

    # /rðr/ > /rr/ (needed for <norr> NORTH)
    if not word.in_region(Dalarna):
        word.sub('rðr', 'rr', description='/rðr/ > /rr/')

    # Inflectional R assimilated into stem-final /r/
    word.sub(f'r{RUNIC_R}$', 'r', description='Inflectional -ʀ assimilated into stem-final /r/')
    # Epenthesis before inflectional R
    word.multisub(
        patterns=[f'm(?={RUNIC_R})', f'n(?={RUNIC_R})'],
        repls=['mb', 'nd'],
        description='Stop epenthesis before inflectional /ʀ/'
    )
    word.sub(fr'(?<=[{CONSONANTS}])({RUNIC_R})$', r'e\1', description='Epenthesis between stem-final consonant and inflectional /ʀ/')

    # Vowel harmonic epenthesis before final /Cr/
    # /i/ when /i, y/ appears in preceding syllable, else /e/
    word.multisub(
        patterns=[fr'([iy]ː?[{CONSONANTS}]+)r$', fr'(?<=[{CONSONANTS}])r$'],
        repls=[r'\1ir', 'er'],
        exception=[r'r[ie]r'],
        description='Vowel harmonic epenthesis before final /Cr/'
    )

    # /y/ dipthongizes to /ju/ (before nasals?)
    if not word.in_region(Dalarna):
        word.sub('ˈy(?=[mnŋ])', 'jˈu', description='/y/ dipthongizes to /ju/')
    word.end_rule("coronal palatalization", error_on_missing=False)

    # /øː/ > /yː~uː/ after palatals
    # > /yː/ after /rj/, else /uː/
    word.multisub(
        patterns=[r'(r[jʲ]ˈ?)øː', r'(?<=[cɟçʝjʲ])(ˈ)?øː'],
        repls=[r'\1yː', r'\1uː'],
        description='/øː/ > /yː~uː/ after palatals'
    )
    word.sub(r'(?<=[cɟçʝjʲ])(ˈ)?øː', r'\1uː', description='/øː/ > /uː/ after palatals')

    # /rj/ simplifies to /r/ in onset
    if word.in_region(Dalarna):
        word.sub_syl(r'^rj', r'r', description='/rj/ simplifies to /r/ in syllable onset')
    else:
        word.sub_syl(fr'^([{CONSONANTS}]?)rj', r'\1r', description='/rj/ simplifies to /r/ in syllable onset')

    # /nð, lð/ > /nn, ll/,
    word.multisub(
        patterns=['nð', 'lð$'],
        repls=['nn', 'll'],
        description='/nð, lð/ > /nn, ll/'
    )
        
    # Intervocalic /lð/ > /ld/
    word.sub(fr'([{VOWELS}][ː̯]?)lð(?=ˈ?[j{VOWELS}])', r'\1ld', description='Intervocalic /lð/ > /ld/')

    # Short /ɔ/ merged with /o/
    word.sub('ɔ(?!ː)', 'o', description='Short /ɔ/ merged with /o/', uncertain=True)

    return word


def toMiddleSwedish(word, **kwargs):
    word.set_stage('Middle Swedish')

    # /hw/ > /w/
    word.sub('hw', 'w')

    # /rð/ > /rd/
    word.sub('rð', 'rd')

    # /θ/ > /ð/ in pronouns only
    if PRONOUN_TAG in word.pos:
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

    # /θ/ > /t/
    word.sub('θ', 't')

    # Intervocalic palatal coronals (except dentals?) become geminated
    word.sub(rf'([{VOWELS}][ː̯]*)([tdsl])ʲ(?=ˈ?[{VOWELS}])', r'\1\2\2ʲ', description='Intervocalic palatal coronals become geminated')

    # /tʲ, kʲ/ > /ʨ/
    # Only before stressed vowels in standard Swedish, everywhere in Elfdalian
    context = '(?=ˈ)' if not word.in_region(Dalarna) else ''
    word.multisub(
        patterns=[fr'(kk|tt)ʲ{context}', fr'[tk]ʰ?ʲʰ?{context}'],
        repls=['ʨʨ', 'ʨ'],
        description='/tʲ, kʲ/ > /ʨ/'
    )
    
    # /ɣj/ > /ʝ/
    word.sub('ɣj', 'ʝ')
    # /ɡʲ/ > /ʝ/
    word.sub('(?<!ɡ)ɡʲ', 'ʝ')
    
    if word.in_region(Dalarna):
        # /ʝ/ > /ʥ/
        word.sub('ʝ', 'ʥ')

    # /oː/ > /øː/ after /j/ or palatalized consonant
    word.sub(r'([jʲ]ˈ?)oː', r'\1øː', description='/oː/ > /øː/ after /j/ or palatalized consonant')

    # Unstressed /i/ > /e/ except adjacent to velars or palatals
    word.sub('(?<!ˈ)i(?!([ŋkɡçɕʨ]|sʨ))', 'e', description='Unstressed /i/ > /e/')

    # Epenthetic /b/ before inflectional /ʀ/ assimilates to preceding /m/
    word.multisub(
        patterns=[rf'mbe({RUNIC_R})$', rf'rmme({RUNIC_R})$'],
        repls=[r'mme\1', r'rme\1'],
        description='Epenthetic /b/ before inflectional /ʀ/ assimilates to preceding /m/'
    )
    # /mb/ > /mm/
    word.sub('mb', 'mm')

    # Loss of inflectional /ʀ/, along with epenthetic (C)V
    if not word.is_morph(PLURAL_TAG, NEUTER_TAG) and word.is_pos(NOUN_TAG, ADJECTIVE_TAG, PRONOUN_TAG):
        epenthetic_reversal_patterns = [
            rf'([ln])de{RUNIC_R}',
            r'([ln])\1\1'
        ]
        epenthetic_reversal_repls = [r'\1\1', r'\1\1']
        if oldSwedish_label in word.stages.keys():
            word.if_inhistory(
                stage=oldSwedish_label,
                hist_patterns=[rf"[mnl]{RUNIC_R}"],
                patterns=epenthetic_reversal_patterns,
                repls=epenthetic_reversal_repls,
                description="Loss of inflectional /ʀ/ and epenthetic consonants"
            )
        else:
            # workaround when deriving from Old Swedish, where there is no subsequent Old Swedish stage in derivation
            if re.search(fr"[mnl].?[z{RUNIC_R}]$", word.etymon):  # compare with Proto-Germanic or Old Norse form instead
                word.multisub(
                    patterns=epenthetic_reversal_patterns,
                    repls=epenthetic_reversal_repls,
                    description="Loss of inflectional /ʀ/ and epenthetic consonants"
                )
        word.sub(f'e?{RUNIC_R}$', '', 'Loss of inflectional /ʀ/')
    else:
        # Remaining inflectional /ʀ/ merges with /r/
        word.sub(RUNIC_R, 'r', description='/ʀ/ merges with /r/')
    if word.in_region(Dalarna):
        word.sub('mm$', 'm', description='Final geminate /mm/ simplifies')

    # <åtta> has /ɑː/ > /ɔː/ before VːCC shortening, else it would be */ˈatta/
    # but other nouns have VːCC shortening before /ɑː/ > /ɔː/
    if NUMERAL_TAG in word.pos:
        # /ɑː/ > /ɔː/
        word.sub(r'ɑ(̃)?ː', r'ɔ\1ː', description='/ɑː/ > /ɔː/')
        # Long vowels shortened before two consonants
        word.sub(
            rf'([{VOWELS}])ː([{CONSONANTS}][{CONSONANTS}])',
            r'\1\2',
            exception=[rf'([{VOWELS}])[{CONSONANTS}]j'],
            description='Long vowels shortened before two consonants'
        )
    else:
        # Long vowels shortened before two consonants
        word.sub(
            rf'([{VOWELS}])ː([{CONSONANTS}][{CONSONANTS}])',
            r'\1\2',
            exception=[rf'([{VOWELS}])[{CONSONANTS}]j'],
            description='Long vowels shortened before two consonants'
        )

        # /ɑː/ > /ɔː/
        word.sub(r'ɑ(̃)?ː', r'ɔ\1ː', description='/ɑː/ > /ɔː/')

    # First plosive of non-geminate consonant sequence /C_iC_j/ becomes geminated /C_iC_iC_j/
    word.sub(rf'([^{CONSONANTS}ː])([{PLOSIVES}])([{CONSONANTS}])(?![{CONSONANTS}])',
             r'\1\2\2\3',
             exception=[rf'([{PLOSIVES}])\1\1', rf'([{PLOSIVES}])\1([{PLOSIVES}{FRICATIVES}])(?=$)', 'ppn'],
             description='First plosive of non-geminate consonant sequence /C_iC_j/ becomes geminated /C_iC_iC_j/'
    )

    # Short /y/ > /ø/ except before velars/palatals
    word.sub(fr'y(?![slr]?[ː̯kɡʨʥçŋ])', 'ø', description='Short /y/ > /ø/ except before velars/palatals')
    # Short /i/ > /e/ except before nasals/palatals (not in Elfdalian)
    if not word.in_region(Dalarna):
        word.sub_syl('i(?!ː)', 'e', syl_type='OPEN', description='Short /i/ > /e/ in open syllables')

    # /ɣ/ assimilates to /ŋ/ before /n/
    word.sub('ɣ(?=n)', 'ŋ', description='/ɣ/ assimilates to /ŋ/ before /n/')

    # Break up illegal consonant clusters at end of words
    word.add_illegal_sequence(fr'([{OBSTRUENTS}])([{LIQUIDS}{NASALS}])$',
                              r'\1ɛ\2',
                              description='Insert /ɛ/ to break up illegal consonant clusters at end of words',
                              immediate=True
                              )

    # Long vowels shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{VOWELS}])ː', r'\1', description='Long vowels shortened in unstressed syllables')

    # Borrowings from Middle Low German
    word = word.loan_from(
        etyma=[
            "ɸˈelθuz", # FIELD
            "ɸrˈijɑz", # FREE
            "mˈɑxtiz", # MIGHT
            "plˈɑntu", # PLANT
            "plˈixti", # PLIGHT
            "plˈuːmɑː", # PLUM
            "sprˈɑːku", # SPEECH
        ],
        # Final devoiced obstruents of MGD reanalyzed as underlyingly voiceless,
        # since Swedish did not have final obstruent devoicing 
        patterns=['b̥', 'd̥', 'ɡ̊', 'x'],
        repls=['p', 't', 'k', 'k'],
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    # Vowels lengthen before /r/ + voiced dental consonant
    word.sub_syl('ː?(?=r[θðdn])', 'ː', syl_type='CLOSED',
                 description='Vowels lengthen before /r/ + voiced dental consonant'
    )
    
    # /ç/ merges with /ʝ/ (unsure when)
    word.sub('ç', 'ʝ', description='/ç/ merges with /ʝ/')

    return word

@loanword_source
def toModernSwedish(word, **kwargs):
    word.set_stage('Modern Swedish')

    if VERB_TAG in word.pos:
        word.sub(rf'(?<=[{OBSTRUENTS}])jɑ$', 'ɑ', description='Verbal infinitive /-Cjɑ/ simplifies to /-Cɑ/')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # /hj/ > /j/
    word.sub('hj', 'j', description='/hj/ > /j/')

    # Fricatives /ð, ɣ/ become stops /t, d, ɡ/
    word.multisub(
        patterns=['ð', 'ɣ'],
        repls=['d', 'ɡ'],
        description='Fricatives /θ, ð, ɣ/ become stops /d, ɡ/')

    # Late Old Swedish (Yngre fornsvenska), c. 1375-1525
    word.multisub(
        patterns=['uː', 'oː', 'ɔː'],
        repls=['ʉː', 'uː', 'oː'],
        description='Late Old Swedish vowel chain shift: /uː, oː, ɔː/ > /ʉː, uː, oː/'
    )

    # /lʲ/ merged with /j/ word initially, /l/ medially
    word.sub('^lʲ', 'j', description='/lʲ/ merged with /j/ word-initially')
    word.sub('l+ʲ', 'lj', description='/lʲ/ > /lj/ word-medially')
    word.sub('dʲ', 'ʝ')
    word.sub('sʲ', 'ʃ')

    # Loss of remaining palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    # Vowels lengthen in stressed open syllables
    word.sub_syl(
        fr'(ˈ[{VOWELS}])(?!ː|.?̯)',
        r'\1ː',
        illegal_onset=[f'[{CONSONANTS}][{CONSONANTS}]'],
        syl_type='OPEN',
        description='Vowels lengthen in stressed open syllables'
    )
    # Vowels lengthened in monosyllabic words ending in a lenis consonant (+ /s/?)
    word.sub_nsyl(
        rf'([{VOWELS}])(?=[bdɡvlrs]$)',
        r'\1ː',
        n_syl=1,
        op='=',
        description='Vowels lengthened in monosyllabic words ending in a lenis consonant'
    )

    # /ʨ/ > /ɕ/
    word.sub('ʨ', 'ɕ', description='/ʨ/ > /ɕ/')

    # /sk, skj, stj, sj/ > /sʧ/ > /sɕ/ > /ɧ/
    word.sub('(sɕ|ʃ)', 'ɧ', description='/sk, skj, stj, sj/ > /sɕ, ʃ/ > /ɧ/')

    # /ɡ/ undergoes lenition to /j/ following /r/
    word.sub('rɡ', 'rʝ', description='/ɡ/ undergoes lenition to /ʝ/ following /r/')

    # /ʝ/ merged with /j/
    word.sub('ʝ', 'j', description='/ʝ/ merged with /j/')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # Stressed /ɛ(ː), øː/ lower to /æ(ː), œː/ before /r/
    word.multisub(
        patterns=['ˈɛ(?=ː?r)', 'ˈøː(?=r)'],
        repls=['ˈæ', 'ˈœː'],
        description='Stressed /ɛ(ː), øː/ lower to /æ(ː), œː/ before /r/')

    # /r/ merges with following alveolar consonant as a retroflex (shared with Norwegian)
    word.multisub(
        patterns=['rd', 'rt', rf'rs(?=[{VOWELS}])', 'rs', 'rn', 'ː([ɖʈʂɳ])'],
        repls=['ɖɖ', 'ʈʈ', 'ʂʂ', 'ʂ', 'ɳɳ', 'ː'],
        description='/r/ merges with following alveolar consonant as a retroflex: /rd, rt, rs, rn/ > /ɖ, ʈ, ʂ, ɳ/'
    )
    
    # /t/ > /ʈ/ after /ʂ/
    word.sub('ʂt', 'ʂʈ', description='/t/ > /ʈ/ after /ʂ/')

    # Swedish complementary quality in stressed syllables
    # Stressed vowels must either be long and followed by a single consonant, else short and followed by a geminate consonant or cluster
    # Single consonants become geminated in stressed syllables after short vowels
    word.sub(fr'(ˈ[{VOWELS}])([{CONSONANTS}])(?![{CONSONANTS}])', r'\1\2\2', description='Single consonants become geminated in stressed syllables after short vowels')

    # Short high and mid vowels vowels laxen and/or centralize
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'ʉ(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'ø(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'ɑ(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ɵ', 'ɵ', 'ɔ', 'œ', 'ɛ', 'a'],
        description='Short high and mid vowels laxen and/or centralize'
    )

    return word


def toElfdalian(word, **kwargs):
    word.set_stage('Elfdalian')

    # Loss of remaining palatalization
    word.sub(r'([lrds])ʲ', r'\1j', description='Palatalized coronals /l, r, d, s/ > /Cj/')
    word.sub('ʲ', '', description='Loss of remaining palatalization')
    
    # /h/ is elided
    word.sub('h', '', description='/h/ is elided')
    
    # /ʝ/ merges with /j/
    word.sub('ʝ', 'j', description='/ʝ/ merges with /j/')
    
    # Stressed /ɛ/ > /æ/ after palatals (unsure)
    word.sub('(?<=[jʲʥʨ])ˈɛ', 'ˈæ', description='Stressed /ɛ/ > /æ/ after palatals', uncertain=True)
    # /e/ > /ɛ/
    word.sub('e(?!ː)', 'ɛ')
    # /iː/ > /ɑːi̯/
    word.sub('iː', 'ɑːi̯')
    # /uː/ > /ɑːʉ̯/
    word.sub('(?<!j)ˈuː', 'ˈɑːʉ̯', description='/uː/ > /ɑːʉ̯/')
    # /yː/ > /ɔːy̯/
    word.sub('yː(?!r)', 'ɔːy̯')
    # /oː/ > /ʉːə̯/
    word.sub('oː', 'ʉːə̯', description='/oː/ > /ʉːə̯/')
    # /øː/ > /yːœ̯/
    word.sub('øː', 'yːœ̯')
    # /øy̯/ > /ei̯/ > /æː/
    word.sub('øy̯', 'æː', description='/øy̯/ > /ei̯/ > /æː/')
    # /ɑu̯, ɒu̯/ > /oː/
    word.sub('[ɑɒ]u̯', 'oː', description='/ɑu̯/ > /oː/')
    # /joː/ > /jʉːə̯/
    word.sub('(?<=[jʨʥ])(ˈ)?[uo]ː', r'\1ʉːə̯', description='/juː~joː/ > /jʉːə̯/')
    # /eː/ > /iːe̯/
    word.sub('eː', 'iːe̯')
    # /ø/ > /œ/
    word.sub('ø', 'œ')
    # /u/ > /ʉ/
    word.sub('u(?![ː̯])', 'ʉ', description='/u/ > /ʉ/')

    # /sl/ > /l̥/
    word.sub('sl', 'l̥')
    
    # /rn/ > /nn/
    word.sub('rn', 'nn')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ɑl/ > /ɔː/
    word.sub('ɑl', 'ɔː')
    
    # /l/ > /ɽ/
    word.sub('(?<!l)l(?![l̥])', 'ɽ', description='/l/ > /ɽ/')

    # /i/ > /ɪ/
    word.sub(rf'i(?!ː.̯|̯)', 'ɪ', description='/i/ > /ɪ/')
    # /y/ > /ʏ/
    word.sub(rf'y(?!ː.̯|̯)', 'ʏ', description='/y/ > /ʏ/')

    # Borrowings from Modern Swedish
    word = word.loan_from(
        etyma=[
            "drˈɑu̯mɑz", # DREAM (noun)
            "drˈɑu̯mijɑnɑ̃", # DREAM (verb)
        ],
        patterns=['øː', 'a'],
        repls=['œː', 'ɑ'],
        source=Swedish,
        description="Loaned from Modern Swedish"
    )

    return word


OldSwedish = Lect(
    name = "Old Swedish",
    ancestor=OldEastNorse,
    innovations=[toOldSwedish],
    regions = [Sweden]
)

MiddleSwedish = Lect(
    name = "Middle Swedish",
    ancestor=OldSwedish,
    innovations=[toMiddleSwedish],
) 

Elfdalian = Lect(
    name = "Elfdalian",
    ancestor = MiddleSwedish,
    innovations = [toElfdalian],
    regions = [Dalarna]
)

Swedish = Lect(
    name = "Swedish",
    ancestor = MiddleSwedish,
    innovations = [toModernSwedish]
)

Danish = Lect(
    name = "Danish",
    ancestor = OldEastNorse,
    innovations = [toDanish],
    regions = [Zealand]
)

SouthJutlandic = Dialect(
    Danish,
    name = "South Jutlandic",
    regions=[SouthJutland],
)

EastJutlandic = Dialect(
    Danish,
    name = "East Jutlandic",
    regions=[EastJutland],
)

WestJutlandic = Dialect(
    Danish,
    name = "West Jutlandic",
    regions=[WestJutland],
)

Bokmal = Lect(
    name = "Bokmål",
    ancestor = Danish,
    innovations = [toModernNorwegian],
    regions = [Norway]
)
