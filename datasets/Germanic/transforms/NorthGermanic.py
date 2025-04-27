import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import plosives, fricatives, liquids, nasals, velar
from phonUtils.phonTransforms import finalDevoicing
from histphon.reconstruction import Lect, Region
from histphon.constants import vowels, consonants, obstruents, sonorants
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.EarlyGermanic import toNorthwestGermanic

def toProtoNorse(word, pos='', regions=[], **kwargs):
    # TODO ifinstance str, convert to word obj make automatic in all transform functions
    word.set_stage('Proto-Norse') # c. 2nd-8th centuries CE

    # Vowel changes before /x/
    word.multisub(
        patterns=['iː?(?=[hx])', '(u|ɑu̯)(?=[hx])', 'ɑi̯(?=[hx])'],
        repls=['eː', 'oː', 'ɑː'],
        description='Vowel changes before /x/: /i, u, ɑu̯, ɑi̯/ > /eː, oː, oː, ɑː/'
    )

    # /x/ > /h/, then lost everywhere but word-initially
    # Labialized /xʷ/ remains distinct as /xw/
    word.sub('x(?!ʷ)', 'h', description='/x/ > /h/')
    word.sub('xʷ', 'xw')
    word.sub(rf'([^ː̯])h([{obstruents}])', r'\1\2\2', description='Loss of non-initial /h/ with gemination of following obstruent')
    word.sub('(?<!^)h', '', description='Loss of non-initial /h/')

    # /b, d, ɡ/ are fricatives [β, ð, ɣ] word medially and plosives when geminated or post-nasal
    word.multisub(
        patterns=[r'([bβ])(ː|\1)', rf'(?<=[{nasals}])[bβ]', rf'([{vowels}][ː̯̃]?)[bβ](?=ˈ?[{vowels}])',
                  r'([dð])(ː|\1)', rf'(?<=[{nasals}])[dð]', rf'([{vowels}][ː̯̃]?)[dð](?=ˈ?[{vowels}])',
                  r'([ɡɣ])(ː|\1)', rf'(?<=[{nasals}])[ɡɣ]', rf'([{vowels}][ː̯̃]?)[ɡɣ](?=ˈ?[{vowels}])',
                  ],
        repls=['bb', 'b', r'\1β', 'dd', 'd', r'\1ð', 'ɡɡ', 'ɡ', r'\1ɣ'],
        description='/b, d, ɡ/ are fricatives [β, ð, ɣ] word medially and plosives when geminated or post-nasal')

    # Word-final /b, d, ɡ/ are devoiced and merged with /p, t, k/
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ'], description='Word-final /b, d, ɡ/ are devoiced and merged with /p, t, k/')

    # /z/ > /ʀ/
    word.multisub(
        patterns=['z(?!$)', 'z$', '(?<=[ptkfɸθ])s$'],
        repls=['ʀ', 'ʀ̥', 'ʀ̥'],
        description='/z/ > /ʀ/')

    # /ɸ, β/ > /f, v/
    word.multisub(
        patterns=['ɸ', 'β'],
        repls=['f', 'v'],
        description='/ɸ, β/ > /f, v/')

    # Postvocalic /f, θ/ are voiced to /v, ð/
    word.multisub(
        patterns=[rf'([{sonorants}][ː̯̃]?)θ(?!$)',
                  rf'([{sonorants}][ː̯̃]?)f(?!$)'],
        repls=[r'\1ð', r'\1v'],
        description='Post-sonorant /f, θ/ voiced to /v, ð/'
    )

    # Loss of /-(j)ɑ̃/ suffix
    #word.sub(fr'(ɑ̃|(?<=[{vowels}])(ː̯)?jɑ̃)$', r'\2', description='Loss of  /-ɑ̃/ suffix')
    word.multisub(
        patterns=[rf'([{vowels}][ː̯]*)jɑ̃', 'ɑ̃$'],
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
        patterns=[rf'ɑ(?=(ː?[{consonants}]*([iu](?!̯)|[jw]))){2,}'],
        repls=[r'œ'],
        description='Simultaneous i-umlaut + u-umlaut of /a/ > /œ/'
    )
    # i-umlaut (c. 500 CE)
    for i in range(2):
        word.set_rule(
            patterns=[rf'ɑ(ː)?u̯(?=[{consonants}]*[eɛ]*[{consonants}]*(i(?!̯)|j))',
                    rf'ɑ(?=ː?[{consonants}]*[eɛ]*[{consonants}]*(i(?!̯)|j))',
                    rf'ɔ(?=ː?[{consonants}]*[eɛ]*[{consonants}]*(i(?!̯)|j))',
                    rf'u(?=[{consonants}]*[eɛ]*[{consonants}]*(i(?!̯)|j))'],
            repls=[r'ø\1y̯', 'ɛ', 'ø', 'y'],
            id='Norse i-umlaut',
            immediate=True,
            description='Proto-Norse i-umlaut: /ɑ, ɔ, u, ɑu̯/ > /ɛ, ø, y, øy̯/ when /i, j/ follow in the next syllable'
        )
    word.end_rule('Norse i-umlaut')

    # Final short /ɔ/ becomes /u/
    word.sub('ɔ$', 'u', description='Final short /ɔ/ becomes /u/')
    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # Elsewhere /ɔ/ > /o/
    word.sub('ɔ', 'o', description='/ɔ/ > /o/')

    # /w/ in coda lost and lengthens preceding vowel
    word.sub_syl(rf'(?<=[{vowels}̯])ː?w([^{vowels}ˈ])*$', r'ː\1', syl_type='ALL', description='/w/ in coda lost and lengthens preceding vowel')

    # /iu̯/ > /yː/ (when? does following /j/ get consumed also?)
    word.sub('iu̯j?', 'yː', description='/iu̯/ > /yː/')

    # /VwV/ > /Vː/
    word.sub(rf'([{vowels}])w\1', r'\1ː', description='/VwV/ > /Vː/')

    # Feminine nouns lose inflectional /-ʀ/, unless immediately preceded by a stressed vowel
    if word.pos == 'NOUN_FEM':
        word.sub('ʀ̥$', '',
                 exception=[rf'ˈ([{vowels}]ː?([{vowels}]̯)?)$'],
                 description='Feminine nouns lose inflectional /-ʀ/')

    # Loss of labialized series of consonants
    word.sub('ʷ', '', description='Loss of labialized series of consonants')

    return word

def toOldNorse(word, pos='', regions=[], **kwargs):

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
    word.sub(rf'w(?=[{consonants}])', '', description='/w/ lost before another consonant')
    # Word-initial /j/ lost
    word.sub('^j', '', description='Word-initial /j/ lost')

    # Holtzmann's Law: *jj and *ww of Proto-Germanic became ggj and ggv
    word.multisub(
        patterns=['jj$', 'jj', 'ww'],
        repls=['ɡɡ', 'ɡɡj', 'ɡɡv'],
        description="Holtzmann's Law: /jj, ww/ > /ɡɡ(j), ɡɡv/"
    )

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
    if word.pos == 'VERB':
        word.sub('(ij)?[ɑɔo]n$', 'ɑ', description='Verb infinitive suffixes simplify to /-ɑ/')
        word.sub('ɑɑ', 'ɑː')
    # /n/ also lost in syllable coda and lengthens preceding vowel
    #word.sub_syl(rf'(?<=[{vowels}])n$', 'ː', syl_type='CLOSED', description='/n/ lost in syllable coda and lengthens preceding vowel')
    # /n/ lost word-finally and lengthens preceding vowel
    word.sub(rf'(?<=[{vowels}])n$', 'ː', description='/n/ lost word-finally and lengthens preceding vowel')

    # Irregularity: <bátr> loaned from Old English <bāt>
    word.add_irregularity(
        etymons=["bˈɑi̯tɑz"],
        patterns=["ɑi̯"],
        repls=["ɑː"],
        description="Loaned from Old English <bāt>"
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
            patterns=[rf'i(?=ː?[{consonants}]*(u(?!̯)|w))',
                    rf'ɛ(?=ː?[{consonants}]*(u(?!̯)|w))',
                    rf'ɑ(?=ː?[{consonants}]*(u(?!̯)|w))',
                    rf'ɑu̯(?=ː?[{consonants}]*(u(?!̯)|w))',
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
            patterns=[rf'(?<![wlʀˈ])(ˈ)?e(?=ː?[{consonants}]*r[{consonants}]*[ɑoɔu](?!̯))',
                      rf'([^wlʀˈ])(ˈ)?e(?=ː?[{consonants}]*[ɑoɔu](?!̯))',
                      ],
            repls=[r'j\1ɑ', r'\1j\2ɑ'],
            description='Vowel breaking: /e, eu̯/ > /jɑ, jɒu̯/ when a back vowel follows in the next syllable'
        )
        word.sub(r'(ˈ)?eu̯', r'j\1ɒu̯', description='Vowel breaking: /eu̯/ > /jɒu̯/')

    # Old West Norse
    if word.in_region("West Scandinavia") and not word.in_region("East Scandinavia"):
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
    if word.pos != 'VERB':
        vowels_to_drop = re.sub('ɑ', '', vowels) # exclude /ɑ/ from elided vowels, except before inflectional /ʀ/
        for i in range(2):
            word.multisub(
                patterns=[rf'(?<!ˈ)[{vowels_to_drop}]([{consonants}]+)([{vowels_to_drop}])',
                        rf'(?<!ˈ)[{vowels_to_drop}](?!̃?[ː̯]|.̯)',
                        rf'(?<!ˈ)([{vowels}])ʀ'
                        ],
                repls=[r'\1\2', '', 'ʀ'],
                exception=[r'ðr',
                           r'[pb]l$',
                           r'[v][ðθ]',
                           rf'[{consonants}][{consonants}][{consonants}][{consonants}]'],
                description='Most short unstressed vowels are lost')

            # Subsequent reduction of consonant clusters
            # /ðs/ > /ds/ > /ts/
            word.multisub(
                patterns=[rf'ð([ln])(?!ˈ?[{vowels}])', rf'([{consonants}])j([ʀr]̥?)$', 'ðs'],
                repls=[r'\1', r'\1\2', 'ʦ'],
                description='Consonant cluster reduction'
            )

    # /w/ > /v/ (when?)
    word.sub_syl(rf'(?<=^)([{consonants}])*w',
                 r'\1v',
                 syl_type='ALL',
                 g_open=False,
                 exception=['xv'],
                 description='/w/ > /v/ in syllable onset')

    # Assimilation or elision of inflectional /ʀ/
    #if word.pos in ('NOUN', 'PRON', 'ADJ', 'VERB'):
    word.sub(rf'(ˈ[{vowels}](ː|[{vowels}]̯).*)(?<![{consonants}])([lns])[rʀ]̥?$',
             r'\1\3\3',
             description='Inflectional /ʀ/ is assimilated to stem-final /l, n, s/ when long vowel or diphthong is in accented syllable')
    word.sub(rf'(ˈ[{vowels}][{consonants}]*[{vowels}]*.*)(?<![lns])([lns])[rʀ]̥?$',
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

    if word.in_region("East Scandinavia"):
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
        word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

        # /i/ lowers to /e/ before /m/ in closed syllables (needed for <fem>)
        word.sub_syl(
            rf'i(?=[m][^m{vowels}])',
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

    if word.in_region("West Scandinavia") and not word.in_region("East Scandinavia"):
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
                    ],
            repls=['c', r'\1\2c', 'ɟ', 'ç', 'ç', 'ʝ', r'\1', r'cc'],
            description='Palatalization of velars before front vowels'
        )

        # /ð/ must have been devoiced word-finally, unless immediately preceded by a vowel
        # or else the next word won't produce <gull> 'gold'
        word.sub(rf'(?<=[{consonants}])ð$', 'θ', exception=['rθ$'], description='/ð/ devoiced word-finally, unless immediately preceded by a vowel')

        # Cluster simplification: /lθ, nθ/ > /ll, nn/
        word.sub(r'([ln])θ', r'\1\1', description='Cluster simplification: /lθ, nθ/ > /ll, nn/')
        # /lð, nð/ > /ld, nd/
        word.sub(r'([ln])ð', r'\1d', description='/lð, nð/ > /ld, nd/')

        # /ɒu̯/ > /oː/
        word.sub('ɒu̯', 'oː')

        # Geminate voiceless stops become preaspirated
        word.multisub(
            patterns=['pp', 'tt', 'kk'],
            repls=['ʰpp', 'ʰtt', 'ʰkk'],
            description='Geminate voiceless stops develop preaspiration'
        )

    # End umlaut rules
    word.end_rule('Norse u-umlaut')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    return word

def ContinentalScandinavian(word, pos='', regions=[], **kwargs):
    # /θ/ > /ð/ in pronouns only
    if 'PRON' in word.pos:
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

    return word

def toDanish(word, pos='', regions=[], **kwargs):
    word = ContinentalScandinavian(word, pos, regions, **kwargs)
    old_danish = "Old Danish"
    word.set_stage(old_danish) # ~ c. 1000

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # Word final /eː/ diphthongizes to /eːi̯/ (allows for stød in <træ>, <knæ>)
    # possibly the same thing happens with /o/ with /u/ off-glide (<to>)
    word.sub('ɛː$', 'ɛːi̯', description='Word final /ɛː/ diphthongizes to /ɛːi̯/', uncertain=True)

    # /jøː/ > /yː/
    word.sub(r'j(ˈ)?øː', r'\1yː', description='Monophthongization: /jøː/ > /yː/')

    # /ɑ/ fronted to /a/ except before velars, and /r, m, ŋ/
    word.sub(fr'(?<!r)ɑ(?![{velar}rmŋ])', 'a', description='/ɑ/ fronted to /a/')

    word.sub('θ', 't') # c. 1300s

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    # Most unstressed vowels reduced to schwa, 11th to 14th centuries,
    word.sub(rf'(?<!ˈ)[{vowels}]ː?(?!̯)', r'ə', description='Unstressed vowels reduced to schwa')

    # Danish lenition/occlusive weakening, c. 1375
    # /p, t, k/ following long stressed vowels become voiced
    # /ɣ/ becomes a glide, either /j/ or /w/ depending on preceding vowel
    word.multisub(
        patterns=[rf'([aeiøœɪʏɛæ]ː([{vowels}]̯)?)ɣ(?=$|[{sonorants}l])',
                  rf'([ɑɒɐɔouʌʊy]ː([{vowels}]̯)?)ɣ(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)p(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)t(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)k(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)ʦ',
                  ],
        repls=[r'\1j', r'\1w', r'\1b', r'\1d', r'\1ɣ', r'\1ʣ'],
        exception=['wj'],
        description='Danish lenition: /p, t, k, ʦ, ɣ/ following long stressed vowels > /b, d, ɣ, ʣ, j~w/'
    )
    # /v/ weakens to /ʋ/ in all positions
    word.sub('v', 'ʋ', description='/v/ weakens to /ʋ/')

    if not word.in_region("West Scandinavia"):
        # Postvocalic single /ʋ, d, ɡ~ɣ/ lenited to /w, ð, j~w/
        word.multisub(
            patterns=[rf'([{vowels}][ː̯̃ˀ]?)ʋ(?!v)',
                    rf'([{vowels}][ː̯̃ˀ]?)d(?!d)',
                    rf'([aeiøœɪyʏɛæ][ː̯̃ˀ]?l?)ɣ(?!ɣ)',
                    rf'([ɑɒɐɔouʌʊ][ː̯̃ˀ]?l?)ɣ(?!ɣ)'],
            repls=[r'\1w', r'\1ð', r'\1j', r'\1w'],
            description='Postvocalic /ʋ, d, ɣ/ undergo lenition > /w, ð, j~w/'
        )

        # Loss of voiced geminates
        word.sub(fr'([bdɡ])(ˀ)?\1', r'\1\2', description='Loss of voiced plosive geminates')

    # /CWo, CWɔ/ sequences simplify to /Co, Cɔ/
    word.multisub(
        patterns=[r'(?!^)[ʋvw](ˈ)?o(?!r|i̯)', r'(?!^)[ʋvw](ˈ)?ɔ(?!r|i̯)'],
        repls=[r'\1o', r'\1ɔ'],
        description='/CWo, CWɔ/ sequences simplify to /Co, Cɔ/'
    )
    
    # /hj/ > /j/
    word.sub('hj', 'j')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Dano-Norwegian
    if word.in_region("West Scandinavia"):
        word.set_stage("Dano-Norwegian")

        # Norwegian pronunciation reinstated
        # /a/ > /ɑ/
        word.sub('a', 'ɑ')

        # Danish lenition undone
        # TODO should add word.undo() for reversing a sound change
        word.if_inhistory(
            stage=old_danish,
            hist_patterns=[rf"ˈ[{vowels}]+ː[ptkʦɣ]"],
            patterns=[
                rf"(ˈ[{vowels}]+ː)b",
                rf"(ˈ[{vowels}]+ː)d",
                rf"(ˈ[{vowels}]+ː)[ɡɣ]",
                rf"(ˈ[{vowels}]+ː)ʣ",
                rf"(ˈ[{vowels}]+ː)[jw]",
            ],
            repls=[
                r"\1p",
                r"\1t",
                r"\1k",
                r"\1ʦ",
                r"\1ɡ",
            ],
            exception=['kn$'],
            description="Reversal of Danish lenition to reinstate Norwegian pronunciation"
        )

        # Loss of postvocalic word-final dental fricatives
        word.sub('(?<![nlr])[θð]$', '', description='Loss of postvocalic word-final dental fricatives')
        # Elsewhere dental and velar fricatives become stops /ð, ɣ/ > /d, ɡ/
        word.multisub(
            patterns=['ð', 'ɣ'],
            repls=['d', 'ɡ'],
            description='Dental and velar fricatives become stops /ð, ɣ/ > /d, ɡ/'
        )

        # /kj/ > /c/
        word.multisub(
            patterns=['kʰ?j', 'k(?=ʰ?ˈ?[iɪeɛyʏøœ])'],
            repls=['c', 'c'],
            description='/k/ palatalizes before front vowels and /j/'
        )

        # # Danish stød lost or reinstated vowel length
        # word.multisub(
        #     patterns=[fr'(?<=[{vowels}])ˀ', 'ˀ'],
        #     repls=['ː', ''],
        #     description="Danish stød lost or reinstated vowel length"
        # )

        return word

    # /ð/ undergoes lenition and velarization > /ð̞ˠ/
    word.sub('ð', 'ð̞ˠ', description='/ð/ undergoes lenition and velarization > /ð̞ˠ/')

    # Emergence of stød by 16th century (possibly as early as 1300s)
    # Heavy syllables according to stød:
    # Long vowel or diphthong with any coda: (C)VVC > (C)VVˀC
    # Any vowel with a complex coda: (C)V(V)CC > (C)V(V)CˀC
    # Short vowel with sonorant coda: (C)VS > (C)VˀS
    word.set_rule(
        patterns=[
            rf'(ˈ[{vowels}])ː?([{consonants}])(?!\2)([{consonants}])',
            rf'(ˈ[{vowels}])ː([{consonants}])(?!ˀ)',
            rf'(ˈ[{vowels}])ː([{vowels}]̯)',
            rf'(ˈ[{vowels}][ː̯]?)([mnŋlrʁjwvʋðzɣ][̞ˠ]*)([{consonants}])',
            #rf'(ˈ[{vowels}]̯?)([mnŋlrjwvð])$',
            ],
        repls=[
            r'\1\2ˀ\3',
            r'\1ˀ\2',
            r'\1ˀ',
            r'\1\2ˀ\3'
            #r'\1ˀ\2',
            ],
        syl_type='ALL',
        # /s/ in coda never triggers stød
        exception=['[sʦʣpbtdkɡ]ˀ', rf'ˀs(?=[{consonants}])', rf'ˀ[ʦʣ]'],
        description='Heavy stressed syllables develop stød'
    )
    # Long final vowels also develop stød
    word.sub(rf'(ˈ[{vowels}])ː$', r'\1ˀ', description='Long final vowels develop stød')

    # Loss of any voiced plosives or fricatives in post-stød complex coda
    word.sub_syl(rf'(?<=[{consonants}]ˀ)[bdɡfvðszɣ]̞?ˠ?', r'', syl_type='ALL', description='Loss of voiced plosives or fricatives in post-stød complex coda')

    # /ə/ inserted between obstruent and final sonorant
    word.sub(fr'(?<=[{obstruents}])([{nasals.union(liquids)}])$', r'ə\1', description='Schwa inserted between obstruent and final sonorant')

    # /ow/ > /u/ before a consonant
    word.sub(fr'ow(?=ˀ?[{consonants}])', 'u', description='/ow/ > /u/ before a consonant')

    # Loss of gemination
    word.sub(fr'([{consonants}])(ˀ)?\1', r'\1\2', description='Loss of gemination')

    # Lengthening of stressed short vowels in open syllables
    #word.sub_syl(rf'ˈ([{vowels}])$', r'ˈ\1ː', syl_type='OPEN', description='Lengthening of stressed short vowels in open syllables')

    word.set_stage('Modern Danish')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    # /r/ affects surrounding vowels
    word.set_rule(
        patterns=[r'([rʁ]ˈ?)e', 'e(?=[rʁɐ])', r'([rʁ]ˈ?)ø', 'ø(?=[rʁɐ])', 'ɔ(?=[rʁɐ])'],
        repls=[r'\1ɛ', 'ɛ', r'\1œ', 'œ', 'o'],
        description='/r/ affects surrounding vowels'
    )

    # /ɛː/ > /eː/
    word.sub('ɛː', 'eː', description='/ɛː/ > /eː/')
    # /a/ > /æ/ except before /r/
    word.sub(r'(?<!r)(ˈ)?a(?!r)', r'\1æ', description='/a/ > /æ/ except adjacent to /r/')
    # /æː/ > /ɛː/
    word.sub('æː', 'ɛː', description='/æː/ > /ɛː/')

    # Aspirated /tʰ/ becomes affricated
    word.sub('tʰ', 'ʦʰ', description='Aspirated /tʰ/ becomes affricated')

    # Voicing distinction lost on stops
    # Voiceless unaspirated stops reanalized and merged with devoiced unaspirated stops 
    word.multisub(
        patterns=['b|p(?!ʰ)', 'd|t(?!ʰ)', 'ɡ|k(?!ʰ)', 'ʣ'],
        repls=['b̥', 'd̥', 'ɡ̊', 'ʣ̥'],
        description='Voicing distinction lost on stops'
    )

    # /r/ > /ʁ/ (mid-18th century)
    word.sub('r', 'ʁ', description='skarre-R: /r/ > /ʁ/')
    # Postvocalic /ʁ/ is vocalized to /ɐ̯/
    word.multisub(
        patterns=['əʁ', rf'([{vowels}][ː̯ˀ]?)ʁ'],
        repls=['ɐ', r'\1ɐ'],
        description='Postvocalic /ʁ/ is vocalized to /ɐ/')

    # Vowel changes (when?)
    word.sub(r'ɔ(?=[jlmn])', r'ʌ', description='/ɔ/ > /ʌ/ before /j, l/ and nasals')
    word.multisub(
        patterns=['(?![ɐʁr])ɛ(?![ːɐʁr])', 'i(?![ː̯ˀɐ])', 'y(?![ː̯ˀɐ])'],
        repls=['e', 'e', 'ø'],
        description='Danish vowel reduction'
    )
    word.multisub(
        patterns=[r'[ɛe]([ːˀ]*)?j', r'[øœɔ](ˀ)?([ː]*)?j'],
        repls=[r'ɑ\1j', r'ʌ\1j'],
        description='Mid vowels lowered before /j/: /ɛj, ɔj~œj~øj/ > /ɑj, ʌj/')

    # Cluster reduction
    word.multisub(
        patterns=[fr'([{fricatives}][{nasals}])([{plosives}][̥̊]?)',
                  fr'[ʦʣ]̥?(?=[{consonants}])',
                  'nd̥',
                  ],
        repls=[r'\1', r's', 'n'],
        description='Cluster reduction'
    )

    # Schwa/glide assimilation # TODO not everything yet here
    word.multisub(
        patterns=['ɑɐ̯?', r'(i[ːˀ]*)j$'],
        repls=['ɑ', r'\1'],
        description='Glides assimilate to preceding vowel'
    )

    return word

def toOldSwedish(word, pos='', regions=[], **kwargs):
    word = ContinentalScandinavian(word, pos, regions, **kwargs)
    word.set_stage('Old Swedish') # c. 1225-1525

    # /jøː/ > /yː/
    word.sub(r'j(ˈ)?øː', r'j\1ʉː', description='/jøː/ > /jʉː/')

    # /wj/ > /j/
    word.sub('wj', 'j')

    # /θ/ > /t
    word.sub('θ', 't')

    # Old Swedish palatalization before /j/
    # Velars also palatalized before front vowels
    word.multisub(
        patterns=[
            r't(ʰ)?j',
            r'k(ʰ)?j', r'k(ʰ)?(?=ˈ?[æɛeiɪøœyʏ])',
            'ɡj', 'ɡ(?=ˈ?[æɛeiɪøœyʏ])',
            ],
        repls=[r't\1ʲ',
               r'k\1ʲ', r'k\1ʲ',
               'ɡʲ', 'ɡʲ',
        ],
        description='Palatalization: /tj, kj, ɡj/ > /tʲ, kʲ, ɡʲ/'
    )

   # Palatal strengthening/spirantization
    word.multisub(
       patterns=['[tk]ʰ?ʲ', 'ɡʲ'],
       repls=['ʨ', 'ʥ'],
       description='Palatal spirantization: /tʲ~kʲ, ɡʲ/ > /ʨ, ʥ/'
    )

    # /nð, lð/ > /nn, ll/
    word.sub(r'([nl])ð', r'\1\1', description='/nð, lð/ > /nn, ll/')
    # /rð/ > /rd/
    word.sub('rð', 'rd')

    return word

def toModernSwedish(word, pos='', regions=[], **kwargs):

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # Short /ɔ/ merged with /o/ (needed for <jord>)
    word.sub('ɔ(?!ː)', 'o', description='Short /ɔ/ merged with /o/', uncertain=True)

    # Vowels lengthen before /r/ + voiced dental consonant
    word.sub_syl('ː?(?=r[θðdn])', 'ː', syl_type='CLOSED',
                 description='Vowels lengthen before /r/ + voiced dental consonant',
                 uncertain=True)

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

    # Swedish palatalization before /j/
    # Velars also palatalized before front vowels
    word.multisub(
        patterns=[
            'dj',
            #'ɡj', 'ɡ(?=ˈ?[æɛeiɪøœyʏ])',
            'sj',
            'lj'
            ],
        repls=['dʲ',
               #'ɡʲ', 'ɡʲ',
               'sʲ', 'lʲ'],
        description='Palatalization: /dj, sj, lj/ > /dʲ, sʲ, lʲ/'
    )
    word.sub('sʲ', 'ʃ')
    word.sub('lʲ', 'ʎ')

    word.set_stage('Modern Swedish')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ʨ, ʥ/ undergo lenition to /ɕ, ʝ/
    word.multisub(
        patterns=['[ʧʨ]', 'dʲ', 'ʥ'],
        repls=['ɕ', 'ʝ', 'ʝ'],
        description='/ʨ, dʲ~ʥ/ undergo lenition to /ɕ, ʝ/'
    )

    # /sk, skj, stj, sj/ > /sʧ/ > /sɕ/ > /ɧ/
    word.sub('(sɕ|ʃ)', 'ɧ', description='/sk, skj, stj, sj/ > /sɕ, ʃ/ > /ɧ/')

    # /ɡ/ undergoes lenition to /j/ following /r/
    word.sub('rɡ', 'rʝ', description='/ɡ/ undergoes lenition to /ʝ/ following /r/')

    # /ʝ, ʎ/ merged with /j/
    word.sub('[ʝʎ]', 'j', description='/ʝ, ʎ/ merged with /j/')

    # /ɡ/ nasalizes to /ŋ/ before /n/
    word.sub('ɡ(?=n)', 'ŋ', description='/ɡ/ nasalizes to /ŋ/ before /n/')
    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # /r/ merges with following alveolar consonant as a retroflex (shared with Norwegian)
    word.multisub(
        patterns=['rd', 'rt', 'rs', 'rn'],
        repls=['ɖ', 'ʈ', 'ʂ', 'ɳ'],
        description='/r/ merges with following alveolar consonant as a retroflex: /rd, rt, rs, rn/ > /ɖ, ʈ, ʂ, ɳ/'
    )

    # Swedish complementary quality in stressed syllables
    # Stressed vowels must either be long and followed by a single consonant, else short and followed by a geminate consonant or cluster
    # Single consonants become geminated in stressed syllables after short vowels
    word.sub(fr'(ˈ[{vowels}])([{consonants}])(?![{consonants}])', r'\1\2\2', description='Single consonants become geminated in stressed syllables after short vowels')

    # Short high and mid vowels vowels laxen and/or centralize
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'ʉ(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'ɑ(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ɵ', 'ɵ', 'ɔ', 'ɛ', 'a'],
        description='Short high and mid vowels laxen and/or centralize'
    )

    # /ɛ(ː), øː/ lower to /æ(ː), œː/ before /r/
    word.multisub(
        patterns=['ɛ(?=ː?r)', 'øː(?=r)'],
        repls=['æ', 'œː'],
        description='/ɛ(ː), øː/ lower to /æ(ː), œː/ before /r/')

    return word

def toElfdalian(word, pos='', regions=[], **kwargs):
    word.set_stage('Elfdalian')
    
    # /h/ is elided
    word.sub('h', '', description='/h/ is elided')
    
    # /iː/ > /ɑːi̯/
    word.sub('iː', 'ɑːi̯')
    # /uː/ > /ɑːu̯/
    word.sub('uː', 'ɑːu̯')
    # /oː, ʉː/ > /ʉːə̯/
    word.sub('[oʉ]ː', 'ʉːə̯', description='/oː, ʉː/ > /ʉːə̯/')
    # /eː/ > /iːe̯/
    word.sub('eː', 'iːe̯')
    # /ø/ > /œ/
    word.sub('ø', 'œ')
    # /u/ > /ʉ/
    word.sub('u(?![ː̯])', 'ʉ', description='/u/ > /ʉ/')
    
    # /ɑl/ > /ɔː/
    word.sub('ɑl', 'ɔː')
    
    # /sl/ > /l̥/
    word.sub('sl', 'l̥')
    
    # /l/ > /ɽ/
    word.sub('(?<!l)l(?![l̥])', 'ɽ', description='/l/ > /ɽ/')

    # Short /i/ > /ɪ/
    word.sub(rf'i(?![ː̯]|.̯)', 'ɪ', description='Short /i/ > /ɪ/')
    
    return word

def toOldNorwegian(word, pos='', regions=[], **kwargs):
    word = ContinentalScandinavian(word, pos, regions, **kwargs)
    word.set_stage('Old Norwegian')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # Loss of inflectional /ʀ/
    # word.if_inhistory(
    #     hist_patterns=[rf'([^rj{vowels}](i?j)?[{vowels}]?)(z|(?<=[pfθtθkx])s)$'],
    #     stage='Proto-Norse',
    #     patterns=[r'r$'],
    #     repls=[''],
    #     match=True,
    #     description='Loss of inflectional /r/')
    word.sub('[rʀ]̥$', '', description='Loss of inflectional /ʀ/')

    # Voiceless sonorants merged with voiced equivalents
    word.sub(r'([mnŋɲlr])̥', r'\1', description='Voiceless sonorants merged with voiced equivalents')
    word.end_rule('sonorant devoicing')

    # /ɑː/ > /ɔː/ (c. 1200)
    word.sub('ɑː', 'ɔː')

    # Loss of postvocalic word-final dental fricatives
    word.sub('(?<![nlr])[θð]$', '', description='Loss of postvocalic word-final dental fricatives')
    # Elsewhere dental and velar fricatives become stops /θ, ð, x, ɣ/ > /t, d, k, ɡ/
    word.multisub(
        patterns=['θ', 'ð', 'x', 'ɣ'],
        repls=['t', 'd', 'k', 'ɡ'],
        description='Dental and velar fricatives become stops /θ, ð, x, ɣ/ > /t, d, k, ɡ/'
    )

    # Unstressed vowels reduce to /ə/
    # word.sub(rf'(?<![ˈː{vowels}])[{vowels}]', 'ə', description='Unstressed vowels reduce to /ə/')

    # /lj/ > /ʎ/ > /j/
    word.sub(f'(^|[{vowels}][ː̯]?)lj', r'\1ʎ', description='/lj/ > /ʎ/')
    word.sub('ʎ', 'j')

    # TODO In Norwegian a kind of vocalic harmony developed, in which a syllable after a stressed syllable with a high vowel ([i], [u]) exhibited only a high vowel (systir 'sister', cf. Icelandic systir), while a syllable after a stressed syllable with a mid vowel ([e], [o]) showed only a mid vowel (broþer "brother", cf. Icelandic bróðir). Such innovation was only accepted in eastern Norwegian and in Swedish (Mod. Norwegian, Swedish bro[de]r), while in Icelandic there is no trace of it.

    # Monophthongization: /ɑu̯, øy̯/ > /øː/ (but seemingly not before velars or nasals: <eik>, <stein>, <røyk>)
    # word.sub(rf'(ɑː?u̯|øː?y̯)(?![{velar+nasals}])', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
    # word.sub('ɛi̯(?![{velar+nasals}])', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')
    return word

def toModernNorwegian(word, pos='', regions=[], **kwargs):
    word.set_stage('Modern Norwegian')

    # /sc, c/ > /ʃ, ɕ/
    word.sub('sc', 'ʃ')
    word.sub('cʰ?', 'ç', description='/c > ç/')
    # /tj, kj/ > /ç~ɕ/
    word.sub('[tk]ʰ?j', 'ç', description='/tj, kj/ > /ç~ɕ/')
    # /sɕ, ʃ/ > /ʂ/
    word.sub('s[ɕç]|ʃ', 'ʂ', description='/sç, ʃ/ > /ʂ/')

    # /ə/ inserted between obstruent and final sonorant
    word.sub(fr'(?<=[ptdkfsʂçɕh])([{nasals.union(liquids)}])$', r'ə\1', description='Schwa inserted between obstruent and final sonorant')

    # Clusters /ld, rd, nd/ simplify in syllable coda
    word.multisub(
        patterns=[r'([lnr])d$', r'(ŋ)ɡ$', r'(m)b$', 'rj$'],
        repls=[r'\1\1', r'\1\1', r'\1\1', 'r'],
        syl_type='CLOSED',
        description='Clusters simplify in syllable coda'
    )

    # /r, v/ soften to /ɾ, ʋ/ (unsure when or if correlated)
    word.sub('r+', 'ɾ')
    word.sub('v', 'ʋ')

    if word.in_region("East Scandinavia"):  # Bokmål / East Norwegian
        # /r/ merges with following alveolar consonant as a retroflex (shared with Swedish)
        word.multisub(
            patterns=['[rɾ]d', '[rɾ]t', '[rɾ]s', '[rɾ]n'],
            repls=['ɖ', 'ʈ', 'ʂ', 'ɳ'],
            description='/r/ merges with following alveolar consonant as a retroflex: /rd, rt, rs, rn/ > /ɖ, ʈ, ʂ, ɳ/'
        )

        # /ɡ/ > /j/ following /i, e, ɛ/
        word.sub(r'([ieɛøœ]ː?)ɡ(?!ɡ)', r'\1j', description='/ɡ/ > /j/ following front vowels')

    # Stressed vowels lengthen in open syllables
    word.sub_syl(fr'(ˈ[{vowels}])$', r'\1ː', syl_type='OPEN', description='Vowels lengthen in open syllables')
    # Stressed vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ɛi̯/ > /æɪ̯/
    word.sub('[ɛe]ː?(i̯|j)', 'æɪ̯', description='/ɛi̯~ei̯/ > /æɪ̯/')
    # /ɛː/ > /æː/
    word.sub('ɛː', 'æː')

    # /ɑu̯/ > /æʉ̯/
    word.sub('ɑu̯', 'æʉ̯')
    # /øy̯/ > /œʏ̯/
    word.sub('øy̯', 'œʏ̯')

    # /u/ > /ʉ/
    word.sub('u', 'ʉ', description='/u/ > /ʉ/')

    # /o/ > /u/
    word.sub('o', 'u')
     # /ɔ/ merged with /o/
    word.sub('ɔ', 'o', description='/ɔ/ merged with /o/')

    # /ju/ > /y/
    word.sub(r'(?<!^)j(ˈ)?u', r'\1y', description='/ju/ > /y/')

    # Short high and mid vowels vowels laxen and/or centralize
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ'],
        description='Short high and mid vowels laxen and/or centralize'
    )

    return word

def InsularScandinavian(word, pos='', regions=[], **kwargs):
    word.set_stage('Insular West Norse')

    # /u/ is inserted between a consonant and word-final /r/
    word.sub(fr'(?<=[{consonants}])r(̥)?$', r'ur\1', description='/u/ is inserted between a consonant and word-final /r/')

    # Voiceless stops preaspirated also before /n, l, r/
    word.sub(rf'(?<!ʰ)(?=[ptk][nlr])', 'ʰ', description='Voiceless stops preaspirated before /n, l, r/')

    # Dissimilation: /ll, nn, rn/ > /dl, dn, rdn/ > /tl, tn, rtn/
    # /nn/ only dissimilates word-finally
    word.multisub(
        patterns=[r'll', r'nn$', r'rn'],
        repls=[r't͡l̥', r't͡n̥', r'rt͡n̥'],
        description='Dissimilation: /ll, nn, rn/ > /dl, dn, rdn/ > /t͡l̥, t͡n̥, rt͡n̥/')

    # Loss of gemination in preaspirated plosives
    word.sub(r'ʰ([ptk])\1', r'ʰ\1', description='Loss of gemination in preaspirated plosives')

    # /y/ merged with /i/
    word.sub('y', 'i', description='/y/ merged with /i/')

    return word

def toFaroese(word, pos='', regions=[], **kwargs):
    word = InsularScandinavian(word, pos, regions, **kwargs)
    word.set_stage('Faroese')

    # Paradigm leveling: <-ur> suffix generalized to all masculine nouns
    if re.match('NOUN(?!_(FEM|NEU))', word.pos):
        word.if_inhistory(
            hist_patterns=['z$'],
            patterns=[rf'([{consonants}])$'],
            repls=[r'\1ur'],
            exception=['urur$'],
            description='Paradigm leveling: <-ur> suffix generalized to all masculine nouns')
    elif re.search('MASC', word.pos):
        word.sub(rf'([{consonants}])$', r'\1ur',
                 exception=['urur$'],
                 description='Paradigm leveling: <-ur> suffix generalized to all masculine nouns')
    elif word.pos == 'ADJ':
        word.sub('(?<!ur̥)$', 'ur', description='Paradigm leveling: <-ur> suffix added to all adjectives')

    # /ɑː/ > /ɔ̯aː/ (originally long /ɑː/ in Old Norse)
    word.sub('ɑː', 'ɔ̯aː')

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯ʰ])', r'\1ː',
                 syl_type='OPEN',
                 g_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{vowels}]̯)?([{consonants}])(?=$|[{vowels}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Palatal spirantization: /c, ɟ, sc/ > /ʧ, ʤ, ʃ/
    word.multisub(
        patterns=['c', 'ɟ', 's[cʧ]'],
        repls=['ʧ', 'ʤ', 'ʃ'],
        description='Palatal spirantization: /c, ɟ, sc/ > /ʧ, ʤ, ʃ/'
    )

    # Voicing distinction lost on stops and affricates
    word.multisub(
        patterns=['b', 'd', 'ɡ', 'ʤ'],
        repls=['b̥', 'd̥', 'ɡ̊', 'ʤ̊'],
        description='Voicing distinction lost on stops and affricates'
    )

    # /r, r̥/ > /ɹ/
    word.sub('r̥?', 'ɹ', description='/r, r̥/ > /ɹ/')

    # /ɹt͡n/ cluster simplifies to /t͡n/
    word.sub('ɹt͡n', 't͡n', description='/ɹt͡n/ cluster simplifies to /t͡n/')

    # /ð/ in coda deletes and compensatorily lengthens a preceding stressed vowel
    # /ð/ > /w/ elsewhere
    word.multisub(
        patterns=[rf'(ˈ[{vowels}])ː?([{sonorants}]̯?)?ð', rf'((?<!ˈ)[{vowels}]ː?)([{sonorants}]̯?)?ð', 'ð'],
        repls=[r'\1ː\2', r'\1\2', 'w'],
        syl_type='ALL',
        description='/ð/ > /w/ or deleted'
    )
    # /θ/ merged with /t/
    word.sub('θ', 't', description='/θ/ merged with /t/')

    # Long vowels diphthongize: /ɔː, ɑː/ > /ɔːu̯, ɛːa̯/
    word.multisub(
        patterns=['[ɔo]ː', 'ɑː', 'iː'],
        repls=['ɔːu̯', 'ɛːa̯', 'ʊ̯iː'],
        description='Long vowels diphthongize: /ɔː, ɑː, iː/ > /ɔːu̯, ɛːa̯, ʊ̯iː/'
    )

    # /t͡l/ from <ll> is always /t͡l̥/ [tɬ], including medially
    word.sub('t͡l(?!̥)', 't͡l̥', description='Sonorants devoice adjacent to a voiceless plosive')
    # Other sonorants also devoice adjacent to a voiceless (not devoiced) plosive in the same syllable
    word.set_rule(
        patterns=[r'([mnɲŋlr])(?=([ptk]))'],
        repls=[r'\1̥'],
        description='Sonorants devoice adjacent to a voiceless plosive'
    )
    word.set_rule(
        patterns=[r'([ptk]ʰ?)([mnɲŋlr])(?!̥)$'],
        repls=[r'\1\2̥'],
        syl_type='ALL',
        description='Sonorants devoice adjacent to a voiceless plosive'
    )

    # Short high and mid vowels vowels laxen and/or centralize
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'ɑ(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ', 'a'],
        description='Short high and mid vowels laxen and/or centralize'
    )

    return word

def toIcelandic(word, pos='', regions=[], **kwargs):
    word = InsularScandinavian(word, pos, regions, **kwargs)

    # OLD ICELANDIC
    word.set_stage('Old Icelandic')

    # /kn/ > /hn/
    word.sub('kʰ?n', 'hn', description='/kn/ > /hn/')

    # /ll/ > /t͡l̥/
    word.sub('ll', 't͡l̥')
    # /sl/ > /stl/
    word.sub('sl', 'st͡l̥')

    # Short /ɔ/ > /œ/
    word.sub('ɔ(?!ː)', 'œ', description='Short /ɔ/ > /œ/')

    # /hj/ > /ç/ (when?)
    word.sub('hj', 'ç')

    # MODERN ICELANDIC
    word.set_stage('Modern Icelandic')

    # /au̯/ > /œy̯/
    word.sub(r'[aɑ](ː)?u̯', r'œ\1y̯', description='/au̯/ > /œy̯/')

    # Short /i, u, o, ɑ/ > /ɪ, ʏ, ɔ, a/
    word.multisub(
        patterns=['i(?![ː̯])', 'u(?![ː̯])', 'o(?![ː̯])', 'ɑ(?![ː̯])'],
        repls=['ɪ', 'ʏ', 'ɔ', 'a'],
        description='Short /i, u, o, ɑ/ > /ɪ, ʏ, ɔ, a/'
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯ʰ])', r'\1ː',
                 syl_type='OPEN',
                 g_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{vowels}]̯)?([{consonants}])(?=$|[{vowels}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ɑː, oː, eː, øː/ diphthongize to /ɑːu̯, oːu̯, jɛː, aːi̯/
    word.multisub(
        patterns=['ɑː', 'oː', r'(ˈ)?eː', 'øː'],
        repls=['ɑːu̯', 'oːu̯', r'j\1ɛː', 'aːi̯'],
        description='/ɑː, oː, eː, øː/ diphthongize to /ɑːu̯, oːu̯, jɛː, aːi̯/'
    )

    # Vowel changes before dorsal nasals
    word.multisub(
        patterns=[r'a(ː)?(?=[ŋɲ])', r'e(ː)?(?=[ŋɲ])', r'ɪ(ː)?(?=[ŋɲ])',
                  r'o(ː)?(?=[ŋɲ])', r'u(ː)?(?=[ŋɲ])', r'æ(ː)?(?=[ŋɲ])', r'œ(ː)?(?=[ŋɲ])'],
        repls=[r'ɑ\1u̯', r'e\1i̯', r'i\1', r'o\1u̯', r'u\1', r'a\1i̯', r'œ\1i̯'],
        description='Vowel changes before dorsal nasals: /a, e, ɪ, o, u, æ, œ/ > /ɑu̯, ei̯, i, ou̯, u, ai̯, œi̯/'
    )

    # Voicing distinction lost on stops
    word.multisub(
        patterns=['b', 'd', 'ɡ'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='Voicing distinction lost on stops'
    )

    # /tl/ from <ll> is always /tl̥/ [tɬ], including medially
    word.sub('tl(?!̥)', 'tl̥', description='Sonorants devoice adjacent to a voiceless plosive')
    # Other sonorants also devoice adjacent to a voiceless (not devoiced) plosive in the same syllable
    word.set_rule(
        patterns=[r'([mnɲŋlr])(?=([ptk]))'],
        repls=[r'\1̥'],
        description='Sonorants devoice adjacent to a voiceless plosive'
    )
    word.set_rule(
        patterns=[r'([ptkc]ʰ?)([mnɲŋlr])(?!̥)$'],
        repls=[r'\1\2̥'],
        syl_type='ALL',
        description='Sonorants devoice adjacent to a voiceless plosive'
    )
    word.set_rule(
        patterns=[r'([mnɲŋlr])([ptkc]ʰ?)'],
        repls=[r'\1̥\2'],
        description='Sonorants devoice adjacent to a voiceless plosive'
    )

    # /r/ is devoiced word-finally
    word.sub('r$', 'r̥', description='/r/ is devoiced word-finally')

    return word

# Define regions
UpperGerman = Region(name='Upper German')
CentralGerman = Region(name='Central German')
EastScandinavia = Region(name='East Scandinavia')
WestScandinavia = Region(name='West Scandinavia')
ContinentalScandinavia = Region(name='Continental Scandinavia')
InsularScandinavia = Region(name='Insular Scandinavia')

# Define lects
ProtoNorse = Lect(
    name = "Proto-Norse",
    innovations = [toNorthwestGermanic, toProtoNorse]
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
    innovations = [toOldNorse],
    regions = [EastScandinavia, ContinentalScandinavia]
)

OldSwedish = Lect(
    name = "Old Swedish",
    ancestor=OldEastNorse,
    innovations=[toOldSwedish],
)

Elfdalian = Lect(
    name = "Elfdalian",
    ancestor = OldSwedish,
    innovations = [toElfdalian]
)

Swedish = Lect(
    name = "Swedish",
    ancestor = OldSwedish,
    innovations = [toModernSwedish]
)

Danish = Lect(
    name = "Danish",
    ancestor = OldEastNorse,
    innovations = [toDanish]
)

SouthJutlandic = Lect(
    name = "South Jutlandic",
    ancestor = OldEastNorse,
    innovations = [toDanish]
)

WestJutlandic = Lect(
    name = "West Jutlandic",
    ancestor = OldEastNorse,
    innovations = [toDanish]
)

EastJutlandic = Lect(
    name = "East Jutlandic",
    ancestor = OldEastNorse,
    innovations = [toDanish]
)

Bokmal = Lect(
    name = "Bokmål",
    ancestor = Danish,
    innovations = [toModernNorwegian],
    regions = [WestScandinavia]
)

Nynorsk = Lect(
    name = "Nynorsk",
    ancestor = OldWestNorse,
    innovations = [toOldNorwegian, toModernNorwegian],
    regions = [ContinentalScandinavia]
)

Faroese = Lect(
    name = "Faroese",
    ancestor = OldWestNorse,
    innovations = [toFaroese],
    regions = [InsularScandinavia]
)

Icelandic = Lect(
    name = "Icelandic",
    ancestor = OldWestNorse,
    innovations = [toIcelandic],
    regions = [InsularScandinavia]
)