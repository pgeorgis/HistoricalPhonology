import os
import re
import sys
from importlib import import_module
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import toNorthwestGermanic
from datasets.Germanic.transforms.regions import (ContinentalScandinavia,
                                                  EastScandinavia,
                                                  InsularScandinavia,
                                                  Scandinavia, WestScandinavia)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FEMININE_TAG,
                                NOUN_TAG, OBSTRUENTS, PRONOUN_TAG, SONORANTS,
                                VERB_TAG, VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect
from phonUtils.initPhoneData import nasals
from phonUtils.phonTransforms import finalDevoicing


def toProtoNorse(word, **kwargs):
    word.set_stage('Proto-Norse') # c. 2nd-8th centuries CE

    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{VOWELS}]+̃?)ː(?!̯)', r'\1', description='Long vowels are shortened in unstressed syllables')

    # Vowel changes before /x/
    word.multisub(
        patterns=['iː?(?=[hx])', '(u|ɑu̯)(?=[hx])', 'ɑi̯(?=[hx])'],
        repls=['eː', 'oː', 'ɑː'],
        description='Vowel changes before /x/: /i, u, ɑu̯, ɑi̯/ > /eː, oː, oː, ɑː/'
    )

    # /xs/ > /ks/
    word.sub_syl('xs', 'ks', description='/xs/ > /ks/')

    # /x/ > /h/, then lost everywhere but word-initially
    # Labialized /xʷ/ remains distinct as /xw/
    word.sub('x(?!ʷ)', 'h', description='/x/ > /h/')
    word.sub('xʷ', 'xw')
    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        word.sub(rf'([^ː̯])h([{OBSTRUENTS}])', r'\1ː\2\2', description='Loss of non-initial /h/ with gemination of following obstruent and compensatory vowel lengthening')
    else:
        word.sub(rf'([^ː̯])h([{OBSTRUENTS}])', r'\1\2\2', description='Loss of non-initial /h/ with gemination of following obstruent')
    word.sub('(?<!^)h', '', description='Loss of non-initial /h/')

    # /b, d, ɡ/ are fricatives [β, ð, ɣ] word medially and plosives when geminated or post-nasal
    word.multisub(
        patterns=[r'([bβ])(ː|\1)', rf'(?<=[{nasals}])[bβ]', rf'([{VOWELS}][ː̯̃]?)[bβ](?=ˈ?[{VOWELS}])',
                  r'([dð])(ː|\1)', rf'(?<=[{nasals}])[dð]', rf'([{VOWELS}][ː̯̃]?)[dð](?=ˈ?[{VOWELS}])',
                  r'([ɡɣ])(ː|\1)', rf'(?<=[{nasals}])[ɡɣ]', rf'([{VOWELS}][ː̯̃]?)[ɡɣ](?=ˈ?[{VOWELS}])',
                  ],
        repls=['bb', 'b', r'\1β', 'dd', 'd', r'\1ð', 'ɡɡ', 'ɡ', r'\1ɣ'],
        description='/b, d, ɡ/ are fricatives [β, ð, ɣ] word medially and plosives when geminated or post-nasal')

    # Word-final /b, d, ɡ/ are devoiced and merged with /p, t, k/
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ'], description='Word-final /b, d, ɡ/ are devoiced and merged with /p, t, k/')

    # /z/ > /ʀ/
    word.multisub(
        patterns=['z(?!$)', 'z$', '(?<=[ptkfɸθ])s$'],
        repls=['ʀ', 'ʀ̥', 'ʀ̥'],
        exception=['sˈekʀ̥'], # not <sex>, unsure how to distinguish /z/ from /s/ in this context
        description='/z/ > /ʀ/')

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
    #word.sub(fr'(ɑ̃|(?<=[{vowels}])(ː̯)?jɑ̃)$', r'\2', description='Loss of  /-ɑ̃/ suffix')
    word.multisub(
        patterns=[rf'([{VOWELS}][ː̯]*)jɑ̃', 'ɑ̃$'],
        repls=[r'\1', ''],
        description='Loss of /-(j)ɑ̃/ suffix'
    )

    # /-ɔ̃/ suffix becomes /-ɑ/
    word.sub('ɔ̃$', 'ɑ', description='/-ɔ̃/ suffix becomes /-ɑ/')

    # Word final /-ij/ reduces to /i/
    #word.sub('ij$', 'i', description='Word final /ij/ reduces to /i/')

    # Appearance of umlauts: i-umlaut, a-umlaut, u-umlaut
    # Simultaneous i-umlaut + u-umlaut of /a/ > /œ/, e.g. gøra (gjǫra, geyra) < Proto-Germanic *garwijaną, søkkva < *sankwijaną
    word.set_rule(
        patterns=[rf'ɑ(?=(ː?[{CONSONANTS}]*([iu](?!̯)|[jw]))){2,}'],
        repls=[r'œ'],
        description='Simultaneous i-umlaut + u-umlaut of /a/ > /œ/'
    )
    # i-umlaut (c. 500 CE)
    for i in range(2):
        word.set_rule(
            patterns=[rf'ɑ(ː)?u̯(?=[{CONSONANTS}]*[eɛ]*[{CONSONANTS}]*(i(?!̯)|j))',
                    rf'ɑ(?=ː?[{CONSONANTS}]*[eɛ]*[{CONSONANTS}]*(i(?!̯)|j))',
                    rf'ɔ(?=ː?[{CONSONANTS}]*[eɛ]*[{CONSONANTS}]*(i(?!̯)|j))',
                    rf'u(?=[{CONSONANTS}]*[eɛ]*[{CONSONANTS}]*(i(?!̯)|j))'],
            repls=[r'ø\1y̯', 'ɛ', 'ø', 'y'],
            id='Norse i-umlaut',
            immediate=True,
            description='Proto-Norse i-umlaut: /ɑ, ɔ, u, ɑu̯/ > /ɛ, ø, y, øy̯/ when /i, j/ follow in the next syllable'
        )
    word.end_rule('Norse i-umlaut')

    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # Elsewhere /ɔ/ > /o/
    word.sub('ɔ', 'o', description='/ɔ/ > /o/')

    # Final /o/ lost
    word.sub('(?<!ˈ)o$', 'u', description='Final /o/ > /u/', uncertain=True)

    # Holtzmann's Law: *jj and *ww of Proto-Germanic became ggj and ggv
    word.multisub(
        patterns=['jj$', 'jj', 'ww'],
        repls=['ɡɡ', 'ɡɡj', 'ɡɡv'],
        description="Holtzmann's Law: /jj, ww/ > /ɡɡ(j), ɡɡv/"
    )

    # /w/ in coda lost and lengthens preceding vowel
    word.sub_syl(rf'(?<=[{VOWELS}̯])ː?w([^{VOWELS}ˈ])*$', r'ː\1', syl_type='ALL', description='/w/ in coda lost and lengthens preceding vowel')

    # /iu̯/ > /yː/ (when? does following /j/ get consumed also?)
    word.sub('iu̯j?', 'yː', description='/iu̯/ > /yː/')

    # /VwV/ > /Vː/
    word.sub(rf'([{VOWELS}])w\1', r'\1ː', description='/VwV/ > /Vː/')

    # Feminine nouns lose inflectional /-ʀ/, unless immediately preceded by a stressed vowel
    if NOUN_TAG in word.pos and FEMININE_TAG in word.morph:
        word.sub('ʀ̥$', '',
                 exception=[rf'ˈ([{VOWELS}]ː?([{VOWELS}]̯)?)$'],
                 description='Feminine nouns lose inflectional /-ʀ/')

    # Loss of labialized series of consonants
    word.sub('ʷ', '', description='Loss of labialized series of consonants')
    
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

    # /ɣ/ > /ɡ/ word-initially
    word.sub('^ɣ', 'ɡ', description='/ɣ/ > /ɡ/ word-initially')
    # /ɣj/ > /ɡɡ/
    word.sub('ɣj', 'ɡɡ')

    # Nasals lost preceding certain consonants
    # Nasalizes and lengthens vowel (before fricatives?), geminates following /k/ (stops?)
    word.multisub(
        patterns=[rf'ː?([{nasals}])([k])', rf'ː?([{nasals}])([s])'],
        repls=[r'̃\2\2', r'̃ː\2'],
        description='Nasals lost preceding certain consonants: /VNC/ > /ṼCC, ṼːC/'
    )

    # /-n/ of verbal infinitives is lost
    if VERB_TAG in word.pos:
        word.multisub(
            patterns=[r'(?<=[kɡɣ])i?j[ɑɔo]n$', r'(ij)?[ɑɔo]n$', r'j[ɑɔo]n$'], 
            repls=[r'jɑ', r'ɑ', r'jɑ'],
            description='Verb infinitive suffixes simplify to /-(j)ɑ/'
        )
        word.sub('ɑɑ', 'ɑː')
    # /n/ also lost in syllable coda and lengthens preceding vowel
    #word.sub_syl(rf'(?<=[{vowels}])n$', 'ː', syl_type='CLOSED', description='/n/ lost in syllable coda and lengthens preceding vowel')
    # /n/ lost word-finally and lengthens preceding vowel
    word.sub(rf'(?<=[{VOWELS}])n$', 'ː', description='/n/ lost word-finally and lengthens preceding vowel')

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
        borrowing_repls.append("ʀ̥")
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT
            "kˈirikɑː", # CHURCH
            "sˈɑi̯pɔ̃ː", # SOAP
        ],
        source=OldEnglish,
        # /ʀ̥/ suffix added back upon borrowing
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

    # /ɑi̯/ > /ɛi̯/
    word.sub('ɑi̯', 'ɛi̯')

    # Unstressed /ɛ/ raised to /i/ (needed for <faðir>, <bróðir>, <móðir>)
    word.sub('(?<!ˈ)ɛ', 'i', description='Unstressed /ɛ/ raised to /i/', uncertain=True)

    # Norse u-umlaut, r-umlaut, and vowel breaking appear to have occurred in different sequences in East vs. West Old Norse
    # u-umlaut primarily occurs in Old West Norse (seems to emerge earlier than in the Eastern dialect), only sparse examples in Old East Norse, e.g. Swedish <jord>, <mjölk>
    # r-umlaut occurs after u-umlaut
    def Norse_U_umlaut():
        word.set_rule(
            patterns=[rf'i(?=ː?[{CONSONANTS}]*(u(?!̯)|w))',
                    rf'ɛ(?=ː?[{CONSONANTS}]*(u(?!̯)|w))',
                    rf'ɑ(?=ː?[{CONSONANTS}]*(u(?!̯)|w))',
                    rf'ɑu̯(?=ː?[{CONSONANTS}]*(u(?!̯)|w))',
                    ],
            repls=['y', 'ø', 'ɔ', 'ɒu̯'],
            id='Norse u-umlaut',
            description='Proto-Norse u-umlaut: /i, e, ɑ, ɑu̯/ > /y, ø, ɔ, ɒu̯/ when /u, w/ follow in the next syllable'
        )

    def Norse_R_umlaut():
        # ʀ-umlaut also primarily in OWN
        word.multisub(
            patterns=[rf'ˈɑ(ː)?u̯(?=ʀ)',
                      rf'ˈɑ(?=ʀ)',
                      rf'ˈu(?=ː?ʀ)',
                      ],
            repls=[r'ˈø\1y̯', 'ˈɛ', 'ˈy'],
            #id='Norse ʀ-umlaut',
            description='Proto-Norse ʀ-umlaut: /u, ɑ, ɑu̯/ > /y, ɛ, øy̯/ when immediately followed by Runic /ʀ/'
        )

    # Vowel breaking: front vowel split into a semivowel-vowel sequence before a back vowel in the following syllable; blocked by preceding /w, l, ʀ/
    def Norse_vowel_breaking():
        word.multisub(
            patterns=[rf'(?<![wlʀˈ])(ˈ)?e(?=ː?[{CONSONANTS}]*r[{CONSONANTS}]*[ɑoɔu](?!̯))',
                      rf'([^wlʀˈ])(ˈ)?e(?=ː?[{CONSONANTS}]*[ɑoɔu](?!̯))',
                      ],
            repls=[r'j\1ɑ', r'\1j\2ɑ'],
            description='Vowel breaking: /e, eu̯/ > /jɑ, jɒu̯/ when a back vowel follows in the next syllable'
        )
        word.sub(r'(ˈ)?eu̯', r'j\1ɒu̯', description='Vowel breaking: /eu̯/ > /jɒu̯/')
        # Resulting /xwj/ > /xj/ > /hj/
        word.sub('xwj', 'hj', description='/xwj/ > /xj/ > /hj/')

    # Old West Norse
    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        word.set_stage('Old West Norse')
        Norse_U_umlaut()
        # Vowel breaking
         # Old West Norse: only /e/ breaks
        Norse_vowel_breaking()
        Norse_R_umlaut()

    # Old East Norse
    else:
        word.set_stage('Old East Norse')

        # Vowel breaking
        # Old East Norse: both /e/ and /i/ break
        # TODO what does /i/ break to? example?
        Norse_vowel_breaking()
        Norse_U_umlaut()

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
                        rf'(?<!ˈ)([{VOWELS}])ʀ'
                        ],
                repls=[r'\1\2', '', 'ʀ'],
                exception=[r'ðr',
                           r'[pb]l$',
                           r'[v][ðθ]',
                           rf'[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}][{CONSONANTS}]'],
                description='Most short unstressed vowels are lost')

            # Subsequent reduction of consonant clusters
            # /ðs/ > /ds/ > /ts/
            word.multisub(
                patterns=[rf'ð([ln])(?!ˈ?[{VOWELS}])', rf'([{CONSONANTS}])j([ʀr]̥?)$', 'ðs'],
                repls=[r'\1', r'\1\2', 'ʦ'],
                description='Consonant cluster reduction'
            )

    # /w/ > /v/ (when?)
    word.sub_syl(rf'(?<=^)([{CONSONANTS}])*w',
                 r'\1v',
                 syl_type='ALL',
                 g_open=False,
                 exception=['xv'],
                 description='/w/ > /v/ in syllable onset')

    # Assimilation or elision of inflectional /ʀ/
    word.sub(rf'(ˈ[{VOWELS}](̃?ː|[{VOWELS}]̯).*)(?<![{CONSONANTS}])([lns])[rʀ]̥?$',
             r'\1\3\3',
             description='Inflectional /ʀ/ is assimilated to stem-final /l, n, s/ when long vowel or diphthong is in accented syllable')
    word.sub(rf'(ˈ[{VOWELS}][{CONSONANTS}]*[{VOWELS}]*.*)(?<![lns])([lns])[rʀ]̥?$',
             r'\1\2',
             exception=[r'([lns])\1$'],
             description='Inflectional /ʀ/ is elided after stem-final /l, n, s/ when short vowel is in accented syllable'
    )

    # Nasal vowels merge with oral vowels
    word.sub('̃', '', description='Nasal vowels merge with oral vowels')

    # Sequence of /h/ plus sonorant yields voiceless sonorant: /hr, hl, hn/ > /r̥, l̥, n̥/
    word.set_rule(
        patterns=[r'h([rln])'],
        repls=[r'\1̥'],
        id='sonorant devoicing',
        description='/h/ plus sonorant yields voiceless sonorant: /hr, hl, hn/ > /r̥, l̥, n̥/')

    if word.in_region(EastScandinavia):
        # /ɑː/ > /ɔː/
        word.sub(r'ɑ(̃)?ː', r'ɔ\1ː', description='/ɑː/ > /ɔː/')
        word.sub('uːʀ', 'oːʀ', description='/uː/ > /oː/ before /ʀ/')

        # Loss of inflectional /ʀ/
        # word.if_inhistory(
        #     hist_patterns=[r'(z|(?<=[pfθtθkx])s)$'],
        #     stage='Proto-Norse',
        #     patterns=[r'ʀ$'],
        #     repls=[''],
        #     match=True,
        #     description='Loss of inflectional /ʀ/')
        word.sub('ʀ̥$', '', description='Loss of inflectional /ʀ/')
        Norse_R_umlaut()

        # Vowels lengthen if followed by only a single consonant
        word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

        # /i/ lowers to /e/ before /m/ in closed syllables (needed for <fem>)
        word.sub_syl(
            rf'i(?=[m][^m{VOWELS}])',
            'e',
            syl_type='CLOSED',
            use_context=True,
            description='/i/ lowers to /e/ before /m/',
            uncertain=True
        )

        # /eː/ > /ɛː/
        word.sub('eː', 'ɛː')

        # Monophthongization: /ɑu̯, øy̯/ > /øː/
        word.sub('([ɑɒ]ː?u̯|øː?y̯)', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
        # /CWe, CWɛ/ sequences round mid-vowel to /CWo, CWɔ/
        word.multisub(
            patterns=[r'(?!^)([ʋvw])(ˈ)?e(?!r)', r'(?!^)([ʋvw])(ˈ)?ɛ(?!r)'],
            repls=[r'\1\2o', r'\1\2ɔ'],
            description='/CWe, CWɛ/ sequences round mid-vowel to /CWo, CWɔ/'
        )
        word.sub('ɛi̯', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')

        # /xw/ simplified to /w/
        word.sub('xw', 'w', description='/xw/ simplified to /w/')

        # Voiceless sonorants merged with voiced equivalents
        word.sub(r'([mnŋɲlr])̥', r'\1', description='Voiceless sonorants merged with voiced equivalents')
        word.end_rule('sonorant devoicing')


    # /ʀ/ from former /z/ merged with /r/ (when? occurs earlier in Old East Norse than in Old West Norse)
    word.sub('ʀ', 'r', description='/ʀ/ from Proto-Germanic /z/ merged with /r/')

    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        # Palatalization of velars before front vowels in Old West Norse
        word.multisub(
            patterns=['k(?=ˈ?[jiɪeɛyʏæ])',
                      r'([jiɪeɛyʏæ]ː?)([rl]̥?)?k(?!r?[̥̊]?$)',
                    '(?<!ɡ)ɡ(?=ˈ?[jiɪeɛyʏæ])',
                    'x(?=ˈ?[jiɪeɛyʏæ])',
                    'h(?=j)',
                    'ɣ(?=ˈ?[jiɪeɛyʏæ])',
                    r'([cɟçʝ])j',
                    r'ck',
                    'ŋ(?=[ɟc])',
                    ],
            exception=['[cɟçʝ]s'],
            repls=['c', r'\1\2c', 'ɟ', 'ç', 'ç', 'ʝ', r'\1', r'cc', 'ɲ'],
            description='Palatalization of velars before front vowels'
        )

        # /ð/ must have been devoiced word-finally, unless immediately preceded by a vowel
        # or else the next word won't produce <gull> 'gold'
        word.sub(rf'(?<=[{CONSONANTS}])ð$', 'θ', exception=['rθ$'], description='/ð/ devoiced word-finally, unless immediately preceded by a vowel')

        # Cluster simplification: /lθ, nθ/ > /ll, nn/
        word.sub(r'([ln])θ', r'\1\1', description='Cluster simplification: /lθ, nθ/ > /ll, nn/')
        # /lð, nð/ > /ld, nd/
        word.sub(r'([ln])ð', r'\1d', description='/lð, nð/ > /ld, nd/')

        # /ɒu̯/ > /oː/
        word.sub('ɒu̯', 'oː')

        # Geminate voiceless stops become preaspirated
        word.multisub(
            patterns=['pp', 'tt', 'kk', 'cc'],
            repls=['ʰpp', 'ʰtt', 'ʰkk', 'ʰcc'],
            description='Geminate voiceless stops develop preaspiration'
        )

    # End umlaut rules
    word.end_rule('Norse u-umlaut')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    return word


def toLateOldNorse(word, **kwargs):
    word.set_stage("Late Old Norse")

    # /ʦ/ > /s/
    word.sub('ʦ', 's')

    # Continental Scandinavian
    if word.in_region(ContinentalScandinavia):
        # /θ/ > /ð/ in pronouns only
        if PRONOUN_TAG in word.pos:
            word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')
    
    # Insular Old West Norse
    if word.in_region(InsularScandinavia):
        return InsularWestNorse(word, **kwargs)

    return word


def InsularWestNorse(word, **kwargs):
    word.set_stage('Insular West Norse')

    # /xw~xv/ > /kv/
    word.sub(r'^x([wvʋ])', r'kv', description='/xw/ > /kv/')

    # /u/ is inserted between a consonant and word-final /r/
    word.sub(fr'(?<=[{CONSONANTS}])r(̥)?$', r'ur\1', description='/u/ is inserted between a consonant and word-final /r/')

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

    # Loss of gemination in preaspirated plosives
    word.sub(r'ʰ([ptkc])\1', r'ʰ\1', description='Loss of gemination in preaspirated plosives')

    # /y/ merged with /i/
    word.sub('y', 'i', description='/y/ merged with /i/')
    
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
