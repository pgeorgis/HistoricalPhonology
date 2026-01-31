import re

from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import toNorthwestGermanic
from datasets.Germanic.transforms.regions import (ContinentalScandinavia,
                                                  Dalarna, Denmark,
                                                  EastScandinavia,
                                                  FaroeIslands,
                                                  InsularScandinavia,
                                                  Scandinavia, Sweden,
                                                  WestScandinavia)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FEMININE_TAG, MASCULINE_TAG,
                                NASALS, NEUTER_TAG, NOUN_TAG, OBSTRUENTS,
                                PLURAL_TAG, PRONOUN_TAG, SONORANTS, VERB_TAG, VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import finalDevoicing

RUNIC_R = "ɹ̝"

def toProtoNorse(word, **kwargs):
    word.set_stage('Proto-Norse') # c. 2nd-8th centuries CE

    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{VOWELS}]+̃?)ː(?!̯)', r'\1', description='Long vowels are shortened in unstressed syllables')

    # /xs/ > /ks/
    word.sub_syl('xs', 'ks', description='/xs/ > /ks/')

    # /b, d, ɡ/ are fricatives [β, ð, ɣ] word medially and plosives when geminated or post-nasal
    word.multisub(
        patterns=[r'([bβ])(ː|\1)', rf'(?<=[{NASALS}])[bβ]', rf'([{VOWELS}][ː̯̃]?)[bβ](?=ˈ?[{VOWELS}])',
                  r'([dð])(ː|\1)', rf'(?<=[{NASALS}])[dð]', rf'([{VOWELS}][ː̯̃]?)[dð](?=ˈ?[{VOWELS}])',
                  r'([ɡɣ])(ː|\1)', rf'(?<=[{NASALS}])[ɡɣ]', rf'([{VOWELS}][ː̯̃]?)[ɡɣ](?=ˈ?[{VOWELS}])',
                  ],
        repls=['bb', 'b', r'\1β', 'dd', 'd', r'\1ð', 'ɡɡ', 'ɡ', r'\1ɣ'],
        description='/b, d, ɡ/ are fricatives [β, ð, ɣ] word medially and plosives when geminated or post-nasal')

    # Word-final /b, d, ɡ/ are devoiced and merged with /p, t, k/
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ'], description='Word-final /b, d, ɡ/ are devoiced and merged with /p, t, k/')

    # /nnz/ > /ðz/
    word.sub('nnz', 'ðz')
    # /ɣm/ > /ðm/
    word.sub('ɣm', 'ðm')
    # /mɸ/ > /mm/
    word.sub('mɸ', 'mm')

    # /z/ > /ʀ/
    word.multisub(
        patterns=['z(?!$)', 'z$', '(?<=[ptkfɸθ])s$'],
        repls=[RUNIC_R, RUNIC_R, RUNIC_R],
        exception=[f'sˈek{RUNIC_R}'], # not <sex>, unsure how to distinguish /z/ from /s/ in this context
        description=f'/z/ > /{RUNIC_R}/')

    # /ɸ, β/ > /f, v/
    word.multisub(
        patterns=['ɸ', 'β'],
        repls=['f', 'v'],
        description='/ɸ, β/ > /f, v/')

    # Postvocalic /f, θ/ are voiced to /v, ð/
    word.multisub(
        patterns=[rf'([{SONORANTS}][ː̯̃]?)θ(?!$)',
                  rf'([{SONORANTS}][ː̯̃]?)f(?!$)'],
        repls=[r'\1ð', r'\1v'],
        description='Post-sonorant /f, θ/ voiced to /v, ð/'
    )

    # Loss of /-(j)ɑ̃/ suffix
    word.multisub(
        patterns=[rf'([{VOWELS}][ː̯]*)jɑ̃', '(?<!j)j?ɑ̃$', 'ɑ̃$'],
        repls=[r'\1', '', ''],
        description='Loss of /-(j)ɑ̃/ suffix'
    )

    # /-ɔ̃/ suffix becomes /-ɑ/
    word.sub('ɔ̃$', 'ɑ', description='/-ɔ̃/ suffix becomes /-ɑ/')

    # /j/ lost after labials
    word.sub(r'([bβpvfɸm])j', r'\1', description='/j/ lost after labials')

    # Labialized consonants become /Cw/ sequences
    word.sub('ʷ', 'w', description='Labialized consonants become /Cw/ sequences')

    # /x/ > /h/, then lost everywhere but word-initially
    # Labialized /xw/ remains distinct
    word.sub('x(?![ʷw])', 'h', description='/x/ > /h/')
    word.sub(rf'([^ː̯])h([{OBSTRUENTS}])', r'\1ː\2\2', description='Loss of non-initial /h/ with gemination of following obstruent and compensatory vowel lengthening')
    word.multisub(
        # /i(ː)h, uh~ɑu̯h, ɑi̯/ > /eː, oː, ɑː/
        patterns=['i(?=ː?[hx])', '(ɑu̯|u)(?=[hx])', 'ɑi̯(?=[hx])',  r'(?<=[^ː̯])ː?h', '(?<=̯)h'],
        repls=['eː', 'oː', 'ɑː', 'ː', ''],
        description='Loss of non-initial /h/ with compensatory vowel lengthening and vowel shifts'
    )
    
    # Hiatus resolution
    word.sub('[oɑ]ːɑ', 'ɑː', description='Hiatus resolution')

    # Gender changes
    # Neuter > masculine
    word.change_gender(
        NEUTER_TAG, MASCULINE_TAG,
        etyma=[
            "kˈɑlβɑz", # <kalfr> CALF
        ]
    )
    # Masculine > feminine
    word.change_gender(
        MASCULINE_TAG, FEMININE_TAG,
        etyma=[
            "slˈɑŋɡɔːː", # <slanga> SNAKE
        ]
    )
    # Feminine > neuter
    word.change_gender(
        FEMININE_TAG, NEUTER_TAG,
        etyma=[
            "tˈiɣulɔ̃ː",  # <tigl> TILE
        ],
        patterns=['(ɑ|ɔː)$'],
        repls=[''],
        description='Gender change: masculine > neuter'
    )
    if word.in_region(WestScandinavia):
        # DOUGH becomes neuter in West Scandinavian only
        # Masculine > neuter
        word.change_gender(
            MASCULINE_TAG, NEUTER_TAG,
            etyma=[
                "dˈɑi̯ɣɑz",  # <deig> DOUGH
            ]
        )

    if word.in_region(FaroeIslands, EastScandinavia):
        # Masculine > feminine
        word.change_gender(
            MASCULINE_TAG, FEMININE_TAG,
            etyma=[
                "ˈɑpɔːː",    # <apa> APE
                "blˈɔːmɔːː", # <blóm> FLOWER
            ]
        )
    else:
        # Masculine > neuter
        word.change_gender(
            MASCULINE_TAG, NEUTER_TAG,
            etyma=[
                "blˈɔːmɔːː", # <blóm> FLOWER
            ],
            patterns=['(ɑ|ɔː)$'],
            repls=[''],
            description='Gender change: masculine > neuter'
        )

    # Feminine and neuter nouns lose inflectional /-ʀ/
    # unless immediately preceded by a stressed vowel
    if word.in_region(EastScandinavia):
        exception = [rf'ˈ([ɑ]ː?([{VOWELS}]̯)?)$']
    else:
        exception = [rf'ˈ([{VOWELS}]ː?([{VOWELS}]̯)?)$']
    if word.is_pos(NOUN_TAG) and word.is_morph(FEMININE_TAG, NEUTER_TAG, all=False) and not word.is_morph(PLURAL_TAG):
        if word.is_morph(FEMININE_TAG):
            gender = 'Feminine'
        else:
            gender = 'Neuter'
        word.multisub(
            # short, unstressed /ɑ, i/ lost together with /-ʀ/ but other pre-/ʀ/ vowels remain
            patterns=[rf'((?<!ˈ)[ɑi]){RUNIC_R}$', fr'([{CONSONANTS}ʲʷːu]){RUNIC_R}$'],
            repls=['', r'\1'],
            exception=exception,
            description=f'{gender} nouns lose inflectional /-(V)ʀ/'
        )

    # Further gender changes
    # Feminine > masculine
    word.change_gender(
        FEMININE_TAG, MASCULINE_TAG,
        etyma=[
            "mˈɑxtiz",  # <máttr> MIGHT
        ],
        patterns=['$'],
        repls=[RUNIC_R],
        description='Gender reversal: feminine > masculine'
    )

    # /-Vʀ̥/ ending on nouns lost after stem-final /r/
    if word.is_pos(NOUN_TAG, ADJECTIVE_TAG):
        word.set_property("final_r_stem", False, inheritable=True)
        if re.search(rf'(?<=r)[{VOWELS}ː̯]*{RUNIC_R}$', word.form):
            # required in order to later distinguish inflectional /r/ from stem-final /r/ in West Norse varieties that merged the two
            word.set_property("final_r_stem", True, inheritable=True)
        if word.is_pos(NOUN_TAG):
            word.sub(rf'(?<=r)[{VOWELS}]{RUNIC_R}$', '', description='/-Vʀ/ ending on nouns lost after stem-final /r/')
        # on adjectives, condenses to -rr
        elif word.is_pos(ADJECTIVE_TAG):
            word.sub(rf'(?<=r)[{VOWELS}]({RUNIC_R})$', r'\1', description='/-rVʀ/ ending on adjectives > /rʀ/')

    # Appearance of umlauts: i-mutation, a-mutation, u-mutation
    # Simultaneous i-mutation + u-mutation of /a/ > /œ/, e.g. gøra (gjǫra, geyra) < Proto-Germanic *garwijaną, søkkva < *sankwijaną
    word.set_rule(
        patterns=[rf'ɑ(?=(ː?[{CONSONANTS}]*([iu](?!̯)|[jw]))){2,}'],
        repls=[r'œ'],
        description='Simultaneous i-mutation + u-mutation of /a/ > /œ/'
    )
    # i-mutation (c. 500 CE)
    word.multisub(
        patterns=[
            rf'ɑ(ː)?u̯(?=[{CONSONANTS}]*(i(?!̯)|j))',
            rf'ɑː(?=[{CONSONANTS}]*(i(?!̯)|j)|j)',
            rf'ɑ([{CONSONANTS}])(?=[{CONSONANTS}]+(i(?!̯)|j)|j)',
            rf'ɔː(?=[{CONSONANTS}]*(i(?!̯)|j)|j)',
            rf'ɔ([{CONSONANTS}])(?=[{CONSONANTS}]+(i(?!̯)|j)|j)',
            rf'uː(?=[{CONSONANTS}]*(i(?!̯)|j)|j)',
            rf'u([{CONSONANTS}])(?=[{CONSONANTS}]+(i(?!̯)|j)|j)',
            rf'e(ː)?u̯(?=[{CONSONANTS}]*(i(?!̯)|j))',
        ],
        repls=[r'ø\1y̯', r'ɛː', r'ɛ\1', r'øː', r'ø\1', r'yː', r'y\1', r'i\1u̯'],
        use_context=True,
        syl_type='ALL',
        illegal_onset=[rf'[{CONSONANTS}]j'],
        # blocked by /x/ + obstruent or /r/ plus consonant
        exception=[fr'(øː?y̯|[øɛy]ː?)x[{OBSTRUENTS}]', fr'(øː?y̯|[øɛy]ː?)r[{CONSONANTS}]'],
        description='Proto-Norse i-mutation: /ɑ, ɔ, u, ɑu̯, eu̯/ > /ɛ, ø, y, øy̯, iu̯/ in heavy syllables when /i, j/ follow in the next syllable'
    )

    # /eu̯/ > /eo̯/ adjacent to dental consonants and /m/
    word.multisub(
        patterns=['ˈeu̯(?=[θðtdslnm])', '(?<=[θð])ˈeu̯'],
        repls=['ˈeo̯', 'ˈeo̯'],
        description='/eu̯/ > /eo̯/ adjacent to dental consonants and /m/'
    )

    # Holtzmann's Law: *jj and *ww of Proto-Germanic became ggj and ggw
    word.multisub(
        patterns=['jj$', 'jj', 'ww'],
        repls=['ɡɡ', 'ɡɡj', 'ɡɡw'],
        description="Holtzmann's Law: /jj, ww/ > /ɡɡ(j), ɡɡw/"
    )

    # /w/ in coda lost and lengthens preceding vowel
    word.sub_syl(rf'(?<=[{VOWELS}̯])ː?w([^{VOWELS}ˈ])*$', r'ː\1', syl_type='ALL', description='/w/ in coda lost and lengthens preceding vowel')

    # /VwV/ > /Vː/
    word.sub(rf'([{VOWELS}])w\1', r'\1ː', description='/VwV/ > /Vː/')

    # w-mutation
    word.multisub(
        patterns=[
            rf"ɑ(?=ː?[{CONSONANTS}̝]*w)",
            rf"[eɛ](?=ː?[{CONSONANTS}̝]*w)",
            rf"i(?=ː?[{CONSONANTS}̝]*w)",
            rf"ɛi̯(?=[{CONSONANTS}̝]*w)",
        ],
        repls=["ɔ", "ø", "y", "ɛy̯"],
        description='w-mutation: /ɑ, e~ɛ, i, ɛi̯/ > /ɔ, ø, y, ɛy̯/ when /w/ follows'
    )

    # /ʀw/ > /ð/
    word.sub(rf'{RUNIC_R}w' ,'ð', description='/ʀw/ > /ð/', uncertain=True)

    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # Elsewhere /ɔ/ > /o/
    word.sub('ɔ', 'o', description='/ɔ/ > /o/')

    # Liquid metathesis: /CLV/ > /CVL/
    word.sub(fr'(?<=[{CONSONANTS}])(?<!l)([l])([{VOWELS}])$', r'\2\1', description='Liquid metathesis')

    # Final /o/ > /u/ in feminine nouns
    if NOUN_TAG in word.pos and FEMININE_TAG in word.morph:
        word.sub('(?<!ˈ)o$', 'u', description='Final /o/ > /u/ in feminine nouns', uncertain=True)

    # /iu̯/ > /yː/ (when? does following /j/ get consumed also?)
    word.sub('iu̯j?', 'yː', description='/iu̯/ > /yː/')

    # NB: Needed for loanwords to/from English, would not exist in native words
    word.end_rule(id='Germanic umlaut', error_on_missing=False)

    return word


@loanword_source
def toOldNorse(word, pos='', **kwargs):

    word.set_stage('Old Norse') # c. 800 CE

    # Non-initial /wo, wɔ/ > /ø, œ/
    word.multisub(
        patterns=[r'(?<=.)w(ˈ)?o', r'(?<=.)w(ˈ)?ɔ'],
        repls=[r'\1ø', r'\1œ'],
        syl_type='ALL',
        description='Non-initial /wo, wɔ/ > /ø, œ/'
    )

    # /w/ lost before rounded vowels
    word.sub('w(?=ˈ?[uʊʉyʏoøɔœɒ])', '', description='/w/ lost before rounded vowels')
    # /w/ lost before another consonant
    word.sub(rf'w(?=[{CONSONANTS}])', '', description='/w/ lost before another consonant')
    # Word-initial /j/ lost
    word.sub('^j', '', description='Word-initial /j/ lost')

    # /md/ > /nd/
    word.sub('md', 'nd')


    # Nasals lost preceding certain consonants
    # Nasalizes and lengthens vowel (before fricatives?), geminates before stops
    # Old East Norse: seemingly only geminated /k/ and not when followed by /w/
    context = ""
    if word.in_region(EastScandinavia):
        stops_to_geminate = "k"
        if not word.in_region(Dalarna):
            context = "(?!w)"
        else:
            stops_to_geminate = "pk"
    else:
        stops_to_geminate = "ptk"
    word.multisub(
        patterns=[rf'ː?([{NASALS}̃])(ː?)([{stops_to_geminate}]){context}', rf'ː?([{NASALS}])([s])'],
        repls=[r'̃\2\3\3', r'̃ː\2'],
        description='Nasals lost preceding certain consonants: /VNC/ > /ṼCC, ṼːC/'
    )

    # /-n/ of verbal infinitives is lost
    if VERB_TAG in word.pos:
        word.multisub(
            patterns=[r'(?<=[kɡɣ])i?j[ɑɔo](ː)?n$', r'(ij)?[ɑɔo](ː)?n$', r'j[ɑɔo](ː)?n$'], 
            repls=[r'jɑ\1', r'ɑ\2', r'jɑ\1'],
            description='Verb infinitive suffixes simplify to /-(j)ɑ/'
        )
        word.sub('ɑːɑ', 'ɑː')
    # /n/ also lost in syllable coda and lengthens preceding vowel
    #word.sub_syl(rf'(?<=[{vowels}])n$', 'ː', syl_type='CLOSED', description='/n/ lost in syllable coda and lengthens preceding vowel')
    # /n/ lost word-finally and lengthens preceding vowel
    word.sub(rf'(?<=[{VOWELS}])n$', 'ː', description='/n/ lost word-finally and lengthens preceding vowel')

    # Intervocalic /ɣj/ > /ɡɡʲ/
    word.sub(f'(?<![{CONSONANTS}ʲ])ɣj(?=ˈ?[{VOWELS}])', 'ɡɡʲ', description='Intervocalic /ɣj/ > /ɡɡʲ/')

    # OLD ENGLISH <-> OLD NORSE BORROWINGS
    # <bátr> 'BOAT' loaned from Old English <bāt>
    from datasets.Germanic.transforms.Ingvaeonic.English import OldEnglish
    borrowing_patterns = ["ʧ"]
    borrowing_repls = ["c"]
    if NOUN_TAG in word.pos and FEMININE_TAG in word.morph:
        borrowing_patterns.append("e$")
        borrowing_repls.append("ɑ")
    else:
        borrowing_patterns.append("$")
        borrowing_repls.append(RUNIC_R)
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT
            "kˈirikɑː", # CHURCH
            "sˈɑi̯pɔ̃ː", # SOAP
        ],
        source=OldEnglish,
        # Runic -ʀ suffix added back upon borrowing
        patterns=borrowing_patterns,
        repls=borrowing_repls,
        description="Borrowed from Old English"
    )
    word.loan_into(
        etyma=[
            "ˈɑjjɑ̃", # EGG
            "ɣˈeβɑnɑ̃", # GIVE
            "ɣˈɑstiz", # GUEST
            "wrˈɔːts", # ROOT
            "wˈɑi̯kʷɑz", # WEAK
        ],
        target_lects=["Middle English"]
    )

    # /ɑi̯w/ > /ɛːw/
    word.sub(r"[ɑɛ]i̯w", "ɛːw", description='/ɑi̯w/ > /ɛːw/')

    # /ɑi̯/ > /ɛi̯/
    word.sub('ɑi̯', 'ɛi̯')

    # Norse u-mutation, r-mutation, and vowel breaking appear to have occurred in different sequences in East vs. West Old Norse
    # u-mutation primarily occurs in Old West Norse (seems to emerge earlier than in the Eastern dialect), only sparse examples in Old East Norse, e.g. Swedish <jord>, <mjölk>
    # r-mutation occurs after u-mutation
    def Norse_U_umlaut():
        word.set_rule(
            patterns=[
                #rf'i(?=ː?[{CONSONANTS}]*(u(?!̯)|w))',
                rf'ɛ(?=ː?[{CONSONANTS}]*(u(?!̯)))',
                rf'ɑ(?=ː?[{CONSONANTS}]*(u(?!̯)))',
                rf'ɑu̯(?=ː?[{CONSONANTS}]*(u(?!̯)))',
            ],
            repls=[
                #'y',
                'ø',
                'ɔ',
                'ɔu̯'
            ],
            id='Norse u-mutation',
            description='Proto-Norse u-mutation: /e, ɑ, ɑu̯/ > /ø, ɔ, ɔu̯/ when /u/ follow in the next syllable'
        )

    def Norse_R_umlaut():
        # ʀ-mutation also primarily in OWN
        word.multisub(
            patterns=[rf'ˈɑ(ː)?u̯(?={RUNIC_R})',
                      rf'ˈɑ(?={RUNIC_R})',
                      rf'(?<!j)ˈu(?=ː?{RUNIC_R})',
                      rf'ˈeu̯(?=ː?{RUNIC_R})',
                      ],
            repls=[r'ˈø\1y̯', 'ˈɛ', 'ˈy', 'ˈyː'],
            #id='Norse ʀ-mutation',
            description='Proto-Norse ʀ-mutation: /u, ɑ, ɑu̯, ˈeu̯/ > /y, ɛ, øy̯, ˈyː/ when immediately followed by Runic /ʀ/'
        )

    # Vowel breaking: front vowel split into a semivowel-vowel sequence before a back vowel in the following syllable; blocked by preceding /w, l, ʀ/
    def Norse_vowel_breaking(exception=None):
        word.multisub(
            patterns=[
                rf'([^wlrˈ]|^)ˈe(?=[{CONSONANTS}]*r[{CONSONANTS}]*[ɑoɔu](?!̯))',
                rf'([^wlrˈ])ˈe(?=[{CONSONANTS}]*[ɑoɔu](?!̯))',
                rf'([^wlrˈ]|^)ˈeː(?=[{CONSONANTS}]*r[{CONSONANTS}]*[ɑoɔu](?!̯))',
                rf'([^wlrˈ])ˈeː(?=[{CONSONANTS}]*[ɑoɔu](?!̯))',
            ],
            repls=[r'\1jˈɑ', r'\1jˈɑ', r'\1jˈɔ', r'\1jˈɔ'],
            exception=exception,
            description='Vowel breaking: /e, eː/ > /jɑ, jɔ/ when a back vowel follows in the next syllable'
        )
        word.sub(r'ˈeo̯', r'jˈɒu̯', exception=exception, description='Vowel breaking: /ˈeo̯/ > /jɒu̯/')
        word.sub(r'ˈeu̯', r'jˈuː', exception=exception, description='Vowel breaking: /eu̯/ > /juː/')
        # Resulting /xwj/ > /xj/ > /hj/
        word.sub('xwj', 'hj', description='/xwj/ > /xj/ > /hj/')

    # Old West Norse
    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        word.set_stage('Old West Norse')
        Norse_U_umlaut()
        # Vowel breaking
         # Old West Norse: only /e/ breaks
        Norse_R_umlaut()
        Norse_vowel_breaking(exception=["^rj"])

        # West Norse: Nasal high vowels lower
        word.multisub(
            patterns=['ỹ', 'ĩ', 'ũ'],
            repls=['ø̃', 'ẽ', 'õ'],
            description='Nasal high vowels lower'
        )

    # Old East Norse
    else:
        word.set_stage('Old East Norse')

        # Vowel breaking
        # Old East Norse: both /e/ and /i/ break
        # TODO what does /i/ break to? example?
        Norse_vowel_breaking()
        word.sub(f'(ˈ)?e(?=[kɡɣ])', r'j\1ɑ', exception=['[mbvwf]j'], description='/e/ breaks to /jɑ/ before velars')
        
        # u-mutation occurs only sporadically in specific words in Old East Norse
        # Danish/Bokmål: skjold, hånd
        # Swedish: sköld (<Old Swedish skiøld), mjölk
        # both: jord
        east_norse_u_umlaut = [
            "ˈerθɔː",  # EARTH <jord>
            "skˈelduz",  # SHIELD <skjold>
        ]
        danish_u_umlaut_etyma = [
            "xˈɑnduz",  # HAND <hånd>
        ]
        swedish_u_umlaut_etyma = [
            "mˈeluks",  # MILK <mjölk>
            "θˈekuz",  # THICK <tjock>
        ]
        if word.in_region(Denmark):
            east_norse_u_umlaut.extend(danish_u_umlaut_etyma)
        elif word.in_region(Sweden):
            east_norse_u_umlaut.extend(swedish_u_umlaut_etyma)
        if word.etymon in east_norse_u_umlaut:
            Norse_U_umlaut()

    # Progressive umlaut: only parts of continental Scandinavia
    if word.in_region(ContinentalScandinavia):
        # Progressive umlaut: /jɑ/ > /jɛ/
        word.sub(r'jˈɑ', r'jˈɛ', description='Progressive umlaut: /jɑ/ > /jɛ/')
    
        # Progressive umlaut: /jɔ/ > /jø/ (not in Danish)
        if not word.in_region(Denmark):
            word.set_rule(
                patterns=[r'(?<!^)([jʲ])ˈɔ'],
                repls=[r'\1ˈø'],
                id='Progressive umlaut: /jɔ/ > /jø/',
                description='Progressive umlaut: /jɔ/ > /jø/'
            )

    if word.in_region(EastScandinavia):
        # East Norse: Nasal high vowels lower
        word.multisub(
            patterns=['ỹ(?![kɡcj])', 'ĩ(?![kɡcj])', 'ũ'],
            repls=['ø̃', 'ẽ', 'õ'],
            description='Nasal high vowels lower'
        )

        # Borrowings from Old Saxon
        from datasets.Germanic.transforms.Ingvaeonic.LowGerman import OldSaxon
        word = word.loan_from(
            etyma=[
                "mˈɑnniskɑz", # PERSON
                "θˈiu̯ðiskɑz", # TEUTONIC
            ],
            source=OldSaxon,
            patterns=['æ', 'iu̯',fr'(?<=[{CONSONANTS}])$', fr'(?<=[{VOWELS}])$', '([kɡ])(?=[ˈæeiyøɪɛʏ])'],
            repls=['ɛ', 'yː', f'e{RUNIC_R}', RUNIC_R, r'\1ʲ'],
            description="Loaned from Old Saxon"
        )
    
    # Short /ɑ̃/ > /ɔ̃/ (but not before /k/?)
    word.sub('ɑ̃(?![ːk])', 'ɔ̃', description='/ɑ̃/ > /ɔ̃/')

    # /tw/ > /t/ in coda
    word.sub('tw$', 't', description='/tw/ > /t/ in coda')
    
    # /ɛːw/ > /joː/
    word.sub('ˈɛːw', 'jˈoː', description='/ɛːw/ > /joː/')

    # Loss of post-tonic medial vowels, except where this causes an illegal cluster
    word.sub(
        rf"(ˈ[{VOWELS}].*?)[{VOWELS}](?!̯)j?(?=.*[{VOWELS}])",
        r"\1",
        exception=[
            fr"{VOWELS}]{VOWELS}]{VOWELS}]̥?$",
            r'lɣ',
        ],
        description='Loss of post-tonic medial vowels'
    )

    # Old Norse i-mutation
    word.multisub(
        patterns=[
            rf'ɑ(ː)?u̯(?=[^{VOWELS}]*(i(?!̯)))',
            rf'e(ː)?u̯(?=[^{VOWELS}]*(i(?!̯)))',
            rf'ɑ(?=[^{VOWELS}]*(i(?!̯)))',
            rf'ɔ(?=[^{VOWELS}]*(i(?!̯)))',
            rf'u(?=[^{VOWELS}]*(i(?!̯)))',
        ],
        repls=[r'ø\1y̯', r'i\1u̯', r'ɛ', r'ø', r'y'],
        exception=[
            # -lik/lig suffix does not trigger i-mutation
            fr'(øː?y̯|[øɛy]ː?).*li[kɣ][{VOWELS}]?{RUNIC_R}$',
            # blocked by /r/ plus consonant
            fr'(øː?y̯|[øɛy]ː?)r[{CONSONANTS}]',
        ],
        description='Old Norse i-mutation: /ɑ, ɔ, u, ɑu̯, eu̯/ > /ɛ, ø, y, øy̯, iu̯/ in when /i, j/ follow in the next syllable'
    )

    # Intervocalic /k/ in post-tonic syllables > /ɣ/
    word.sub(fr'(?<!ˈ)([{VOWELS}])k(?=[{VOWELS}])', r'\1ɣ', description='Intervocalic /k/ in post-tonic syllables > /ɣ/')

    # Unstressed /ɛ/ raised to /i/ (needed for <faðir>, <bróðir>, <móðir>)
    word.sub('(?<!ˈ)ɛ(?!.̯|ː)', 'i', description='Unstressed /ɛ/ raised to /i/', uncertain=True)

    # /u/ > /o/ before /r/
    word.sub('u(?=r)', 'o', description='/u/ > /o/ before /r/')

    # Both dialects
    # Most short unstressed vowels are lost
    # exceptions:
    #   - verbal infinitive /-ɑ/
    #   - final /-ɑ/ on (feminine) nouns
    #   - where an illegal consonant cluster would be produced: *ðr
    if VERB_TAG not in word.pos:
        vowels_to_drop = re.sub('ɑ', '', VOWELS) # exclude /ɑ/ from elided vowels, except before inflectional /ʀ/
        for i in range(2):
            word.multisub(
                patterns=[rf'(?<!ˈ)[{vowels_to_drop}]([{CONSONANTS}]+)([{vowels_to_drop}])',
                        rf'(?<!ˈ)[{vowels_to_drop}](?!̃?[ː̯]|.̯)',
                        rf'(?<!ˈ)([{VOWELS}]){RUNIC_R}',
                        rf'ʲ({RUNIC_R})?$',
                        ],
                repls=[r'\1\2', '', RUNIC_R, r'\1'],
                exception=[r'ðr',
                           r'lɣ',
                           r'[pb]l$',
                           r'[v][ðθ]',
                           rf'([{CONSONANTS}])\1[lr]$',
                           rf'[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}][{CONSONANTS}]'],
                description='Most short unstressed vowels are lost')

            # Subsequent reduction of consonant clusters
            # /ðs/ > /ds/ > /ts/
            word.multisub(
                patterns=[
                    rf'ð([ln])(?!ˈ?[{VOWELS}])',
                    rf'([{CONSONANTS}])j({RUNIC_R})$',
                    rf'r{RUNIC_R}{RUNIC_R}$',
                    '[ðd]s',
                    rf'([{CONSONANTS}])\1([lr])',
                    rf'([{CONSONANTS}])w([{CONSONANTS}])'
                ],
                repls=[
                    r'\1',
                    r'\1\2',
                    f'r{RUNIC_R}',
                    'ʦ',
                    r'\1\2',
                    r'\1\2'
                ],
                description='Consonant cluster reduction'
            )

    # /lf/ > /lv/
    word.sub('lf', 'lv')

    # /ɣ/ > /ɡ/ word-initially
    word.sub('^ɣ', 'ɡ', description='/ɣ/ > /ɡ/ word-initially')
    # /ɣ/ > /ɡ/ before nasals and /l/
    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        word.sub(f'ɣ(?=[{NASALS}l])', 'ɡ', description='/ɣ/ > /ɡ/ before nasals and /l/')

    # /w/ > /v/ in syllable onset except when preceded by a consonant
    if word.in_region(WestScandinavia):
        word.sub_syl(rf'(?<=^)w',
                    r'v',
                    syl_type='ALL',
                    coda_glide_as_open=False,
                    exception=['xv'],
                    description='Initial /w/ > /v/')
        
        # Short /o/ > /u/ in open syllables
        word.sub_syl('o(?!ː)', 'u', syl_type='OPEN', description="Short /o/ > /u/ in open syllables")

    # Assimilation or elision of inflectional /ʀ/
    word.sub(rf'(ˈ[{VOWELS}](̃?ː|[{VOWELS}]̯).*)(?<![{CONSONANTS}])([lns]){RUNIC_R}$',
             r'\1\3\3',
             description='Inflectional /ʀ/ is assimilated to stem-final /l, n, s/ when long vowel or diphthong is in accented syllable')
    word.multisub(
        patterns=[
            rf'(ˈ[{VOWELS}][{CONSONANTS}]*[{VOWELS}]*.*)(?<![lns])([ns]){RUNIC_R}$',
            rf'(ˈ[{VOWELS}][{CONSONANTS}]*[{VOWELS}]*.*)([{CONSONANTS}]l){RUNIC_R}$',
        ],
        repls=[
            r'\1\2',
            r'\1\2',
        ],
        exception=[r'([lns])\1$'],
        description='Inflectional /ʀ/ is elided after stem-final /l, n, s/ when short vowel is in accented syllable'
    )

    # Sequence of /h/ plus sonorant yields voiceless sonorant: /hr, hl, hn/ > /r̥, l̥, n̥/
    word.set_rule(
        patterns=[r'h([rln])'],
        repls=[r'\1̥'],
        id='sonorant devoicing',
        description='/h/ plus sonorant yields voiceless sonorant: /hr, hl, hn/ > /r̥, l̥, n̥/')

    if word.in_region(EastScandinavia):
        # Word-final /uː/ > /oː/ in nouns
        if NOUN_TAG in word.pos:
            word.sub('uː$', 'oː', description='Word-final /uː/ > /oː/')

        Norse_R_umlaut()

        # /i/ lowers to /e/ before /m/ in closed syllables (needed for <fem>)
        word.sub_syl(
            rf'i(?=[m][^m{VOWELS}])',
            'e',
            syl_type='CLOSED',
            use_context=True,
            description='/i/ lowers to /e/ before /m/',
            uncertain=True
        )

    # /CWe, CWɛ/ sequences round mid-vowel to /CWo, CWɔ/
    word.multisub(
        patterns=[r'(?!^)([ʋvw])(ˈ)?e(?!r|.̯)', r'(?!^)([ʋvw])(ˈ)?ɛ(?!r|.̯)'],
        repls=[r'\1\2o', r'\1\2ɔ'],
        description='/CWe, CWɛ/ sequences round mid-vowel to /CWo, CWɔ/'
    )
    # /wo, wɔ/ > /o, ɔ/
    word.sub(r'w(ˈ)?([oɔ])', r'\1\2', description='/wo, wɔ/ > /o, ɔ/')
    
    if word.in_region(EastScandinavia):
        # /kw, ɡw/ > /k, ɡ/
        word.sub(r'([kɡ])w', r'\1', description='/kw, ɡw/ > /k, ɡ/')

        # /e/ > /ɛ/
        word.sub('e', 'ɛ', description='/e/ > /ɛ/')

        # Swedish/Danish: Monophthongization: /ɑu̯, øy̯/ > /øː/
        # other vocalism in Elfdalian and Gutnish
        if not word.in_region(Dalarna):
            word.sub('([ɑɒ]ː?u̯|øː?y̯)', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
        word.sub('ɛi̯', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')

        # /xw/ > /hw/
        word.sub('xw', 'hw', description='/xw/ > /hw/')

        # Voiceless sonorants merged with voiced equivalents
        word.sub(r'([mnŋɲlr])̥', r'\1', description='Voiceless sonorants merged with voiced equivalents')
        word.end_rule('sonorant devoicing')

    # /ʀ/ from former /z/ merged with /r/ (occurs earlier in Old West Norse than in Old East Norse)
    if not word.in_region(EastScandinavia):
        word.multisub(
            patterns=[RUNIC_R, 'rr+'],
            repls=['r', 'rr'],
            description=f'Runic /ʀ/ [{RUNIC_R}] from Proto-Germanic /z/ merged with /r/'
        )

    # Palatalization of velars adjacent to front vowels in Old West Norse
    word.multisub(
        patterns=[
            fr'([jiɪyʏæ]ː?[{CONSONANTS}]*)w',
            'k(?=ˈ?[jiɪeɛyʏæø])',
            rf'([jiɪyʏæ]ː?)([rl]̥?)?k(?!k?([rl]?[̥̊]?|({RUNIC_R})?)s?$)',
            'kkj',
            '(?<!ɡ)ɡʲ?(?=ˈ?[jiɪeɛyʏæø])',
            'ɡɡj',
            rf'([jiɪyʏæ]ː?)([rl]̥?)?ɡʲ?(?!ɡ?([rl]?[̥̊]?|({RUNIC_R})?)s?$)',
            'x(?=ˈ?[jiɪeɛyʏæø])',
            'h(?=j)',
            'ɣ(?=ˈ?[jiɪeɛyʏæø])',
            r'([cɟçʝ]|[kɡ]ʲ)j',
            r'ck',
            r'ɟɡ',
            'ŋ(?=[ɟc]|.ʲ)',
            r'([ɟc]|[kɡ]ʲ)ʲ',
            r'([kɡ])ʲ([kɡ]ʲ)'
        ],
        exception=[f'([cɟçʝ]|[kɡ]ʲ)([srln]|{RUNIC_R})'],
        repls=[
            r'\1j',
            'kʲ',
            r'\1\2kʲ',
            'kkʲ',
            'ɡʲ',
            'ɡɡʲ',
            r'\1\2ɡʲ',
            'ç',
            'ç',
            'ʝ',
            r'\1',
            r'cc',
            'ɟɟ',
            'ɲ',
            r'\1',
            r'\1\2'
        ],
        description='Palatalization of velars adjacent to front vowels'
    )

    # Nasal vowels merge with oral vowels
    if word.in_region(Dalarna):
        word.sub('̃(?!ː)', '', description='Short nasal vowels merge with oral vowels')
    else:
        word.sub('̃', '', description='Nasal vowels merge with oral vowels')
    

    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        # /ɡw/ > /ɡ/
        word.sub(r'ɡw', r'ɡ', description='/ɡw/ > /ɡ/')

        # Cluster simplification: /lθ~lð, nθ~nð/ > /ll, nn/
        word.multisub(
            patterns=['n[θð]', r'l[θð]$'],
            repls=['nn', 'll'],
            description='Cluster simplification: /lθ~lð, nθ~nð/ > /ll, nn/'
        )
        # /lð/ > /ld/
        word.sub(r'lð', r'ld', description='/lð/ > /ld/')

        # /ɒu̯/ > /oː/
        word.sub('ɒu̯', 'oː')

        # Geminate voiceless stops become preaspirated
        word.multisub(
            patterns=['pp', 'tt', 'kk', 'cc'],
            repls=['ʰpp', 'ʰtt', 'ʰkk', 'ʰcc'],
            description='Geminate voiceless stops develop preaspiration'
        )

        # Masculine nouns in /-ɑ/ > /-i/
        if word.is_pos(NOUN_TAG) and word.is_morph(MASCULINE_TAG):
            word.sub('ɑ$', 'i', description='Masculine nouns in /-ɑ/ > /-i/')

    # End umlaut rules
    word.end_rule('Norse u-mutation', error_on_missing=False)

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    return word


def toLateOldNorse(word, **kwargs):
    if word.in_region(EastScandinavia):
        dialect = "East"
    else:
        dialect = "West"
    word.set_stage(f"Late Old {dialect} Norse")

    # Postvocalic /k, t/ in pronouns > /ɣ, ð/
    if word.is_pos(PRONOUN_TAG):
        word.multisub(
            patterns=[fr'([{VOWELS}])k', fr'([{VOWELS}])t'],
            repls=[r'\1ɣ', r'\1ð'],
            description='Postvocalic /k, t/ in pronouns > /ɣ, ð/'
        )

    # /ʦ/ > /s/
    word.sub('ʦ', 's')

    # /o/ > /u/ before velars
    if word.in_region(WestScandinavia):
        word.sub('o(?=[kɡɣŋ])', 'u', description='/o/ > /u/ before velars')

    # Palatal strengthening: /kʲ, ɡʲ/ > /c, ɟ/
    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        word.multisub(
            patterns=[r'kʲ?k(ʰ)?ʲ(ʰ)?', r'k(ʰ)?ʲ(ʰ)?', 'ɡʲ?ɡʲ', 'ɡʲ'],
            repls=[r'cc\1\2', r'c\1\2', 'ɟɟ', 'ɟ'],
            description='Palatal strengthening: /kʲ, ɡʲ/ > /c, ɟ/'
        )
    
    elif word.in_region(EastScandinavia):
        # Coronal palatalization before /j/
        word.set_rule(
            patterns=[r'([tdθðsln])(ʰ)?j'],
            repls=[r'\1\2ʲ'],
            syl_type='ALL',
            illegal_coda=[r'([tdθðsln])(ʰ)?j'],
            id='coronal palatalization',
            description='Coronal palatalization before /j/'
        )

    word.end_rule(id="Progressive umlaut: /jɔ/ > /jø/", error_on_missing=False)

    # Insular Old West Norse
    if word.in_region(InsularScandinavia):
        return InsularWestNorse(word, **kwargs)

    return word


def InsularWestNorse(word, **kwargs):
    word.set_stage('Insular West Norse')

    # /xw~xv/ > /kv/
    word.sub(r'^x([wvʋ])', r'kv', description='/xw/ > /kv/')
    
    # /w/ > /v/
    word.sub('w', 'v')

    # Stressed vowels lengthen before /lC/
    # but seemingly not before /ld, lt/
    word.sub_syl(rf'(ˈ[{VOWELS}])(?=l[{OBSTRUENTS}])', r'\1ː', exception=['ːl[td]'], description='Stressed vowels lengthen before /lC/')
    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː')

    # /u/ is inserted between a consonant and word-final /r/
    word.sub(fr'(?<=[{CONSONANTS}])(?<!r)r(̥)?$', r'ur\1', description='/u/ is inserted between a consonant and word-final /r/')

    # Voiceless stops preaspirated also before /n, l, r/
    word.sub(rf'(?<!ʰ)(?=[ptk][nlr])', 'ʰ', description='Voiceless stops preaspirated before /n, l, r/')

    # Dissimilation: /ll, nn, rn/ > /dl, dn, rdn/ > /tl, tn, rtn/
    # /nn/ only dissimilates word-finally
    word.multisub(
        patterns=[r'll', r'nn$', r'rn'],
        repls=[r't͡l̥', r't͡n̥', r'rt͡n̥'],
        description='Dissimilation: /ll, nn, rn/ > /dl, dn, rdn/ > /t͡l̥, t͡n̥, rt͡n̥/')

    # /ɣ/ > /ɡ/ after consonants
    word.sub(rf'(?<=[{CONSONANTS}])ɣ', 'ɡ', description='/ɣ/ > /ɡ/ after consonants')

    # Geminates become singletons after long vowels: VːC_iC_i > VːC
    word.sub(rf'ː([{CONSONANTS}])\1', r'ː\1', description='Geminates become singletons after long vowels')

    # Loss of gemination in preaspirated plosives
    word.sub(r'ʰ([ptkc])\1', r'ʰ\1', description='Loss of gemination in preaspirated plosives')

    # /y/ merged with /i/
    word.sub('y(?!̯)', 'i', description='/y/ merged with /i/')

    # 2PL pronoun <ér> reanalyzed as <þér> due to preceding <-ð> 2PL verb inflection 
    word.add_irregularity(
            etyma=['jˈuːz'],
            patterns=['^'],
            repls=['θ'],
            description='2PL pronoun <ér> reanalyzed as <þér> due to preceding <-ð> 2PL verb inflection'
        )

    return word


ProtoNorse = Lect(
    name = "Proto-Norse",
    innovations = [toNorthwestGermanic, toProtoNorse],
    regions = [Scandinavia],
)


OldWestNorse = Lect(
    name = "Old West Norse",
    ancestor = ProtoNorse,
    innovations = [toOldNorse],
    regions = [WestScandinavia]
)


OldEastNorse = Lect(
    name = "Old East Norse",
    ancestor = ProtoNorse,
    innovations = [toOldNorse, toLateOldNorse],
    regions = [EastScandinavia, ContinentalScandinavia]
)


