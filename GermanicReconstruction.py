import argparse
import re
from reconstruction import Reflex, Lect, Region, load_reconstruction_file, test_forms
from phonUtils.initPhoneData import vowels, consonants, obstruents, sonorants, plosives, fricatives, nasals, liquids, velar
from phonUtils.phonTransforms import finalDevoicing, degeminate, devoice_dict 

# Designate some sound class strings for reference in regexes
consonants = ''.join(consonants)
vowels = ''.join(vowels)
sonorants = ''.join(sonorants)
obstruents = ''.join(obstruents)

def RegressiveVoicingAssimilation(form, 
                                  devoice_dict=devoice_dict, 
                                  to_voiceless=True,
                                  to_voiced=True,
                                  exception=[], 
                                  verbose=False):
    original = form[:]
    voicing_dict = {devoice_dict[p]:p for p in devoice_dict}
    all_voiced = devoice_dict.keys()
    voiced_str = ''.join(all_voiced)
    all_voiceless = devoice_dict.values()
    voiceless_str = ''.join(all_voiceless)

    # Voiced C1, voiceless C2
    if to_voiceless:
        for voiced, voiceless in devoice_dict.items():
            form = re.sub(rf'{voiced}(?=ʲ?[{voiceless_str}])', voiceless, form)

    # Voiceless C1, voiced C2
    if to_voiced:
        for voiceless, voiced in voicing_dict.items():
            form = re.sub(rf'{voiceless}(?=ʲ?[{voiced_str}])', voiced, form)

    # Cancel the assimilationn if it results in an illegal sequence
    for exc in exception:
        if re.search(exc, form):
            if not re.search(exc, original):
                return original

    if verbose and form != original:
        print(f'Applying rule: /{original}/ > /{form}/')
    
    return form

def GermanicAspiration(word):
    # Aspirate initial voiceless plosives
    word = re.sub(r'^([ptck])(?![ʰ͡])', r'\1ʰ', word)

    # Aspirate voiceless plosives before a stressed syllable
    word = re.sub(rf'(?<![szʃ])([ptck])(?=[^{vowels}{nasals}{obstruents}ˈʰ͡]*ˈ)', r'\1ʰ', word)

    return word

def toNorthwestGermanic(word, pos='', regions=[], **kwargs):
    word = Reflex(word, pos=pos)
    word.set_stage('Northwest Germanic')

    # /a/-mutation: stressed /u/ is lowered to /o/ when a non-high vowel follows in the next syllable
    # West Germanic version
    if 'East Scandinavia' not in regions and 'West Scandinavia' not in regions:
        word.sub(rf'(?<=ˈ)u(?=[{consonants}]*ˈ?[ɑæaɛeoɔ])', 'o', 
                exception=[rf'o[{nasals}][{consonants}]', rf'o[{consonants}]*j'],
                description='/a/-mutation: /u/ is lowered to /o/ when a non-high vowel follows in the next syllable')
    else:
        # Norse version doesn't seem to occur before /l/ (unsure though)
        word.sub(rf'(?<=ˈ)u(?=[{consonants}]*ˈ?[ɑæaɛeoɔ])', 'o', 
                exception=[rf'o[{nasals}][{consonants}]', rf'o[{consonants}]*j', 'ol'],
                description='/a/-mutation: /u/ is lowered to /o/ when a non-high vowel follows in the next syllable')


    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{vowels}]+̃?)ː(?!̯)', r'\1', description='Long vowels are shortened in unstressed syllables')

    # /ɛː/ > /aː/
    word.sub('ɛː', 'ɑː')

    return word

def toProtoNorse(word, pos='', regions=[], **kwargs):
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
        patterns=['z', '(?<=[ptkfɸθ])s$'],
        repls=['ʀ', 'ʀ'],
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
        word.sub('ʀ$', '', 
                 exception=[rf'ˈ([{vowels}]ː?([{vowels}]̯)?)$'],
                 description='Feminine nouns lose inflectional /-ʀ/')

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

    # Nasals lost preceding certain consonants
    # Nasalizes and lengthens vowel (before fricatives?), geminates following /k/ (stops?)
    word.multisub(
        patterns=[rf'ː?([{nasals}])([k])', rf'ː?([{nasals}])([s])'],
        repls=[r'̃\2\2', r'̃ː\2'],
        description='Nasals lost preceding certain consonants: /VNC/ > /ṼCC, ṼːC/'
    )

    # /-n/ of verbal infinitives is lost
    if word.pos == 'VERB':
        word.sub('[ɑɔo]n$', 'ɑ', description='Verb infinitive suffixes simplify to /-ɑ/')

    # /ɑi̯/ > /ɛi̯/
    word.sub('ɑi̯', 'ɛi̯')

    # Unstressed /ɛ/ raised to /i/ (unsure, but makes <faðir>, <bróðir>, <móðir> work)
    word.sub('(?<!ˈ)ɛ', 'i', description='Unstressed /ɛ/ raised to /i/')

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
                      r'(ˈ)?eu̯'],
            repls=[r'j\1ɑ', r'\1j\2ɑ',  r'j\1ɒu̯'],
            description='Vowel breaking: /e, eu̯/ > /jɑ, jɒu̯/ when a back vowel follows in the next syllable'
        )

    # Old West Norse
    if 'West Scandinavia' in regions:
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
                        rf'([{vowels}])ʀ'
                        ], 
                repls=[r'\1\2', '', 'ʀ'], 
                exception=[r'ðr', r'[pb]l$', rf'[{consonants}][{consonants}][{consonants}][{consonants}]'],
                description='Most short unstressed vowels are lost')
        
            # Subsequent reduction of consonant clusters
            # /ðs/ > /ds/ > /ts/
            word.multisub(
                patterns=[rf'ð([ln])(?!ˈ?[{vowels}])', rf'([{consonants}])j([ʀr])$', 'ðs'],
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
    word.sub(rf'(ˈ[{vowels}](ː|[{vowels}]̯).*)(?<![{consonants}])([lns])[rʀ]$', r'\1\3\3', description='Inflectional /ʀ/ is assimilated to stem-final /l, n, s/ when long vowel or diphthong is in accented syllable')
    word.sub(rf'(ˈ[{vowels}][{consonants}]*[{vowels}]*.*)([lns])[rʀ]$', r'\1\2', exception=[r'([lns])\1$'], description='Inflectional /ʀ/ is elided after stem-final /l, n, s/ when short vowel is in accented syllable')

    # Nasal vowels merge with oral vowels
    word.sub('̃', '', description='Nasal vowels merge with oral vowels')

    # Sequence of /h/ plus sonorant yields voiceless sonorant: /hr, hl, hn/ > /r̥, l̥, n̥/
    word.set_rule(
        patterns=[r'h([rln])'], 
        repls=[r'\1̥'],
        id='sonorant devoicing', 
        description='/h/ plus sonorant yields voiceless sonorant: /hr, hl, hn/ > /r̥, l̥, n̥/')

    if 'East Scandinavia' in regions:
        # /ɑː/ > /ɔː/
        word.sub(r'ɑ(̃)?ː', r'ɔ\1ː', description='/ɑː/ > /ɔː/')

        # Loss of inflectional /ʀ/ 
        # No good way to distinguish inflectional /ʀ/ from former word-medial /z/: use if_inhistory
        word.if_inhistory(
            hist_patterns=[r'z.+$'],
            stage='Proto-Norse',
            patterns=[r'ʀ$'],
            repls=[''],
            match=False,
            description='Loss of inflectional /ʀ/')
        Norse_R_umlaut()

        # Vowels lengthen if followed by only a single consonant
        word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

        # /i/ lowers to /e/ before /m/ in closed syllables (unsure? needed for <fem>)
        word.sub_syl(rf'i(?=[m][^m{vowels}])', 'e', syl_type='CLOSED', use_context=True, description='/i/ lowers to /e/ before /m/')

        # /eː/ > /ɛː/
        word.sub('eː', 'ɛː')

        # Monophthongization: /ɑu̯, øy̯/ > /øː/
        word.sub('([ɑɒ]ː?u̯|øː?y̯)', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
        word.sub('ɛi̯', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')
        
        # /xw/ simplified to /w/
        word.sub('xw', 'w', description='/xw/ simplified to /w/')

        # Voiceless sonorants merged with voiced equivalents
        word.sub(r'([mnŋɲlr])̥', r'\1', description='Voiceless sonorants merged with voiced equivalents')
        word.end_rule('sonorant devoicing')


    # /ʀ/ from former /z/ merged with /r/ (when? occurs earlier in Old East Norse than in Old West Norse)
    word.sub('ʀ', 'r', description='/ʀ/ from Proto-Germanic /z/ merged with /r/')

    if 'West Scandinavia' in regions:
        # Palatalization of velars before front vowels in Old West Norse
        word.multisub(
            patterns=['k(?=ˈ?[jiɪeɛyʏæ])',
                    '(?<!ɡ)ɡ(?=ˈ?[jiɪeɛyʏæ])',
                    'x(?=ˈ?[jiɪeɛyʏæ])',
                    'h(?=j)',
                    'ɣ(?=ˈ?[jiɪeɛyʏæ])',
                    r'([cɟçʝ])j'
                    ],
            repls=['c', 'ɟ', 'ç', 'ç', 'ʝ', r'\1'],
            description='Palatalization of velars before front vowels'
        )

        # /ð/ must have been devoiced word-finally, unless immediately preceded by a vowel
        # or else the next word won't produce <gull> 'gold'
        word.sub(rf'(?<=[{consonants}])ð$', 'θ', exception=['rθ$'], description='/ð/ devoiced word-finally, unless immediately preceded by a vowel')

        # Cluster simplification: /lθ, nθ/ > /ll, nn/
        word.sub(r'([ln])θ', r'\1\1', description='Cluster simplification: /lθ, nθ/ > /ll, nn/')
        # /lð, nð/ > /ld, nd/
        word.sub(r'([ln])ð', r'\1d', description='/lð, nð/ > /ld, nd/')

    # End umlaut rules
    word.end_rule('Norse u-umlaut')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    return word

def toContinentalScandinavian(word, pos='', regions=[], **kwargs):
    word.set_stage('Continental Scandinavian')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # Fricatives /θ, ð, ɣ/ become stops /t, d, ɡ/
    word.multisub(
        patterns=['θ', 'ð', 'ɣ'],
        repls=['t', 'd', 'ɡ'],
        description='Fricatives /θ, ð, ɣ/ become stops /t, d, ɡ/')

    return word

def toDanish(word, pos='', regions=[], **kwargs):
    word.set_stage('Old Danish') # ~ c. 1000


    # Word final /eː/ diphthongizes to /eːi̯/ (unsure, but allows for stød in <træ>, <knæ>)
    # possibly the same thing happens with /o/ with /u/ off-glide (<to>)
    word.sub('ɛː$', 'ɛːi̯', description='Word final /ɛː/ diphthongizes to /ɛːi̯/')

    # /jøː/ > /yː/
    word.sub(r'j(ˈ)?øː', r'\1yː', description='Monophthongization: /jøː/ > /yː/')

    # /ɑ/ fronted to /a/ except before velars, and /r, m, ŋ/
    word.sub(fr'ɑ(?![{velar}rmŋ])', 'a', description='/ɑ/ fronted to /a/')

    word.sub('θ', 't') # c. 1300s

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    # Danish lenition/occlusive weakening, c. 1375
    # /p, t, k/ following long stressed vowels become voiced
    # /ɣ/ becomes a glide, either /j/ or /w/ depending on preceding vowel
    word.multisub(
        patterns=[rf'([aeiøœɪyʏɛæ]ː([{vowels}]̯)?)ɣ(?=$|[{sonorants}l])',
                  rf'([ɑɒɐɔouʌʊ]ː([{vowels}]̯)?)ɣ(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)p(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)t(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)k(?=$|[{sonorants}l])',
                  rf'([{vowels}]ː([{vowels}]̯)?)ʦ',
                  ],
        repls=[r'\1j', r'\1w', r'\1b', r'\1d', r'\1ɡ', r'\1ʣ'],
        description='Danish lenition: /p, t, k, ʦ, ɣ/ following long stressed vowels > /b, d, ɡ, ʣ, j~w/'
    )
    # /v/ weakens to /ʋ/ in all positions
    word.sub('v', 'ʋ', description='/v/ weakens to /ʋ/')

    # Postvocalic single /ʋ, d, ɡ/ lenited to /w, ð, j~w/
    word.multisub(
        patterns=[rf'([{vowels}][ː̯̃ˀ]?)ʋ(?!v)',
                  rf'([{vowels}][ː̯̃ˀ]?)d(?!d)',
                  rf'([aeiøœɪyʏɛæ][ː̯̃ˀ]?)ɡ(?!ɡ)',
                  rf'([ɑɒɐɔouʌʊ][ː̯̃ˀ]?)ɡ(?!ɡ)'],
        repls=[r'\1w', r'\1ð', r'\1j', r'\1w'],
        description='Postvocalic /ʋ, d, ɡ/ undergo lenition > /w, ð, j~w/'
    )

    # Loss of voiced geminates
    word.sub(fr'([bdɡ])(ˀ)?\1', r'\1\2', description='Loss of voiced plosive geminates')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ɑ/ fronted to /æ/ before /j/ (unsure)
    word.sub(r'a([ːˀ]*)?j', r'æ\1j', description='/a/ fronted to /æ/ before /j/')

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
        exception=['[sʦʣ]ˀ', rf'ˀs(?=[{consonants}])', rf'ˀ[ʦʣ]'],
        description='Heavy stressed syllables develop stød'
    )

    # Loss of any voiced plosives or fricatives in post-stød complex coda
    word.sub_syl(rf'(?<=[{consonants}]ˀ)[bdɡfvsz]', r'', syl_type='ALL', description='Loss of voiced plosives or fricatives in post-stød complex coda')

    # /ow/ > /u/ before a consonant
    word.sub(fr'ow(?=ˀ?[{consonants}])', 'u', description='/ow/ > /u/ before a consonant')

    # Loss of gemination
    word.sub(fr'([{consonants}])(ˀ)?\1', r'\1\2', description='Loss of gemination')

    # Lengthening of stressed short vowels in open syllables
    #word.sub_syl(rf'ˈ([{vowels}])$', r'ˈ\1ː', syl_type='OPEN', description='Lengthening of stressed short vowels in open syllables')

    # Most unstressed vowels reduced to schwa, 11th to 14th centuries,
    word.sub(rf'(?<!ˈ)[{vowels}]ː?(?!̯)', r'ə', description='Unstressed vowels reduced to schwa')

    word.set_stage('Modern Danish')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Aspiration of voiceless stops before stressed syllables')

    # /r/ affects surrounding vowels
    word.multisub(
        patterns=[r'(rˈ?)e'],
        repls=[r'\1ɛ'],
        description='/r/ affects surrounding vowels'
    )

    # Aspirated /tʰ/ becomes affricated
    word.sub('tʰ', 'ʦʰ', description='Aspirated /tʰ/ becomes affricated')

    # Voicing distinction lost on stops
    word.multisub(
        patterns=['b', 'd', 'ɡ', 'ʣ'],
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
    word.multisub(
        patterns=[r'(?<![rʁˈ])(ˈ)?e(ː)?(?![ˀrʁ])', 'ɛˀ(?!ɐ)', 'i(?![ː̯ˀɐ])', r'ø(ˀ)?(?![ː̯ɐ])', r'ɔ(?![ːˀ])'],
        repls=[r'\1ɛ\2', 'eˀ', 'e', r'œ\1', r'ʌ'],
        description='Danish vowel reduction'
    )
    word.multisub(
        patterns=[r'[ɛe]([ːˀ]*)?j', r'[øœɔ](ˀ)?([ː]*)?j'], 
        repls=[r'ɑ\1j', r'ʌ\1j'], 
        description='Mid vowels lowered before /j/: /ɛj, ɔj~œj~øj/ > /ɑj, ʌj/')
    
    # Cluster reduction
    word.multisub(
        patterns=[fr'([{fricatives}][{nasals}])([{plosives}][̥̊]?)',
                  fr'[ʦʣ]̥?(?=[{consonants}])'], 
        repls=[r'\1', r's'], 
        description='Cluster reduction'
    )
    
    # Schwa/glide assimilation # TODO not everything yet here
    word.multisub(
        patterns=['ɑɐ̯?', r'(i[ːˀ]*)j$'],
        repls=['ɑ', r'\1'],
        description='Glides assimilate to preceding vowel'
    )

    return word

def toSwedish(word, pos='', regions=[], **kwargs):
    word.set_stage('Old Swedish') # c. 1225-1525 

    # Short /ɔ/ merged with /o/ (unsure, needed for <jord>)
    word.sub('ɔ(?!ː)', 'o', description='Short /ɔ/ merged with /o/')

    # Vowels lengthen before /r/ + voiced dental consonant (unsure)
    word.sub_syl('ː?(?=r[dn])', 'ː', syl_type='CLOSED', description='Vowels lengthen before /r/ + voiced dental consonant')

    # Late Old Swedish (Yngre fornsvenska), c. 1375-1525
    word.multisub(
        patterns=['uː', 'oː', 'ɔː'],
        repls=['ʉː', 'uː', 'oː'],
        description='Late Old Swedish vowel chain shift: /uː, oː, ɔː/ > /ʉː, uː, oː/'
    )
    # /jøː/ > /yː/
    word.sub(r'j(ˈ)?øː', r'j\1ʉː', description='/jøː/ > /jʉː/')

    # Swedish palatalization before /j/
    # Velars also palatalized before front vowels
    word.multisub(
        patterns=[
            r't(ʰ)?j', 
            'dj', 
            r'k(ʰ)?j', r'k(ʰ)?(?=ˈ?[æɛeiɪøœyʏ])',
            'ɡj', 'ɡ(?=ˈ?[æɛeiɪøœyʏ])',
            'sj',
            'lj'
            ],
        repls=[r't\1ʲ', 'dʲ', r'k\1ʲ', r'k\1ʲ', 'ɡʲ', 'ɡʲ', 'sʲ', 'lʲ'],
        description='Palatalization: /tj, dj, kj, ɡj, sj, lj/ > /tʲ, dʲ, kʲ, ɡʲ, sʲ, lʲ/'
    )

    #The Modern Swedish tje-sound ([ɕ]) and sje-sound ([ɧ]) were probably [ʧ] and [ʃ], respectively
    # Palatal strengthening/spirantization
    word.sub('[tk]ʰ?ʲ', 'ʧ', description='Palatal spirantization: /tʲ, kʲ/ merged as /ʧ/')
    word.sub('[dɡ]ʲ', 'ʤ', description='Palatal spirantization: /dʲ, ɡʲ/ merged as /ʤ/')
    word.sub('sʲ', 'ʃ')
    word.sub('lʲ', 'ʎ')

    word.set_stage('Modern Swedish')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{consonants}])(?=$|[{vowels}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ʧ, ʤ/ undergo lenition to /ɕ, ʝ/
    word.multisub(
        patterns=['ʧ', 'ʤ'],
        repls=['ɕ', 'ʝ'],
        description='/ʧ, ʤ/ undergo lenition to /ɕ, ʝ/'
    )

    # /sk, skj, stj, sj/ > /sʧ/ > /sɕ/ > /ɧ/
    word.sub('(sɕ|ʃ)', 'ɧ', description='/sk, skj, stj, sj/ > /sɕ, ʃ/ > /ɧ/')
    
    # /ɡ/ undergoes lenition to /j/ following /r/
    word.sub('rɡ', 'rʝ', description='/ɡ/ undergoes lenition to /ʝ/ following /r/')

    # /ʝ, ʎ/ merged with /j/
    word.sub('[ʝʎj]', 'j', description='/ʝ, ʎ/ merged with /j/')

    # /ɡ/ nasalizes to /ŋ/ before /n/
    word.sub('ɡ(?=n)', 'ŋ', description='/ɡ/ nasalizes to /ŋ/ before /n/')
    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # /r/ merges with following alveolar consonant as a retroflex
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

def toNorwegian(word, pos='', regions=[], **kwargs):
    word.set_stage('Norwegian')

    # TODO In Norwegian a kind of vocalic harmony developed, in which a syllable after a stressed syllable with a high vowel ([i], [u]) exhibited only a high vowel (systir 'sister', cf. Icelandic systir), while a syllable after a stressed syllable with a mid vowel ([e], [o]) showed only a mid vowel (broþer "brother", cf. Icelandic bróðir). Such innovation was only accepted in eastern Norwegian and in Swedish (Mod. Norwegian, Swedish bro[de]r), while in Icelandic there is no trace of it.

    # Monophthongization: /ɑu̯, øy̯/ > /øː/ (but seemingly not before velars or nasals: <eik>, <stein>, <røyk>)
    # word.sub(rf'(ɑː?u̯|øː?y̯)(?![{velar+nasals}])', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
    # word.sub('ɛi̯(?![{velar+nasals}])', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')

    # /r, v/ soften to /ɾ, ʋ/ (unsure when or if correlated)
    word.sub('r', 'ɾ')
    word.sub('v', 'ʋ')

    return word

def toInsularScandinavian(word, pos='', regions=[], **kwargs):
    word.set_stage('Insular West Norse')

    # /u/ is inserted between a consonant and word-final /r/
    word.sub(fr'(?<=[{consonants}])r$', 'ur', description='/u/ is inserted between a consonant and word-final /r/')

    # Geminate voiceless stops become preaspirated
    word.multisub(
        patterns=['pp', 'tt', 'kk'],
        repls=['ʰpp', 'ʰtt', 'ʰkk'],
        description='Geminate voiceless stops develop preaspiration'
    )
    # Voiceless stops preaspirated also before /n, l, r/
    word.sub(rf'(?<!ʰ)(?=[ptk][nlr])', 'ʰ', description='Voiceless stops preaspirated before /n, l, r/')

    # Dissimilation: /ll, nn, rn/ > /dl, dn, rdn/ > /tl, tn, rtn/
    # /nn/ only dissimilates word-finally
    word.multisub(
        patterns=[r'll', r'nn$', r'rn'], 
        repls=[r'tl', r'tn', r'rtn'], 
        description='Dissimilation: /ll, nn, rn/ > /dl, dn, rdn/ > /tl, tn, rtn/')
    
    # /y/ merged with /i/
    word.sub('y', 'i', description='/y/ merged with /i/')

    return word 

def toFaroese(word, pos='', regions=[], **kwargs):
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

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯ʰ])', r'\1ː', 
                 syl_type='OPEN', 
                 g_open=True, 
                 use_context=True, 
                 illegal_onset=['tl'],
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

    # /r/ > /ɹ/
    word.sub('r', 'ɹ', description='/r/ > /ɹ/')

    # /ɹtn/ cluster simplifies to /tn/
    word.sub('ɹtn', 'tn', description='/ɹtn/ cluster simplifies to /tn/')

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

    # /tl/ from <ll> is always /tl̥/ [tɬ], including medially
    word.sub('tl(?!̥)', 'tl̥', description='Sonorants devoice adjacent to a voiceless plosive')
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

    # OLD ICELANDIC
    word.set_stage('Old Icelandic')

    # /kn/ > /hn/
    word.sub('kʰ?n', 'hn', description='/kn/ > /hn/')

    # /ll/ > /tɬ/
    word.sub('ll', 'tɬ')

    # Short /ɔ/ > /œ/
    word.sub('ɔ(?!ː)', 'œ', description='Short /ɔ/ > /œ/')

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯ʰ])', r'\1ː', 
                 syl_type='OPEN', 
                 g_open=True, 
                 use_context=True, 
                 illegal_onset=['tl'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{vowels}])([{vowels}]̯)?([{consonants}])(?=$|[{vowels}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /hj/ > /ç/ (when?)
    word.sub('hj', 'ç')

    # MODERN ICELANDIC
    word.set_stage('Modern Icelandic')

    # Loss of gemination in preaspirated plosives
    word.sub(r'ʰ([ptk])\1', r'ʰ\1', description='Loss of gemination in preaspirated plosives')

    # /au̯/ > /œy̯/
    word.sub(r'[aɑ](ː)?u̯', r'œ\1y̯', description='/au̯/ > /œy̯/')

    # Short /i, u, o, ɑ/ > /ɪ, ʏ, ɔ, a/
    word.multisub(
        patterns=['i(?![ː̯])', 'u(?![ː̯])', 'o(?![ː̯])', 'ɑ(?![ː̯])'], 
        repls=['ɪ', 'ʏ', 'ɔ', 'a'], 
        description='Short /i, u, o, ɑ/ > /ɪ, ʏ, ɔ, a/'
    )

    # /ɑː, oː, eː, øː/ diphthongize to /ɑu̯, ɔu̯, jɛː, aːi̯/
    word.multisub(
        patterns=['ɑː', 'oː', r'(ˈ)?eː', 'øː'],
        repls=['ɑu̯', 'ɔu̯', r'j\1ɛː', 'aːi̯'],
        description='/ɑː, oː, eː, øː/ diphthongize to /ɑu̯, ɔu̯, jɛː, aːi̯/'
    )

    # Vowel changes before dorsal nasals
    word.multisub(
        patterns=[r'a(ː)(?=[ŋɲ])', r'e(ː)?(?=[ŋɲ])', r'ɪ(ː)?(?=[ŋɲ])', 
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
        patterns=[r'([ptk]ʰ?)([mnɲŋlr])(?!̥)$'],
        repls=[r'\1\2̥'],
        syl_type='ALL',
        description='Sonorants devoice adjacent to a voiceless plosive'
    )

    # /r/ is devoiced word-finally
    word.sub('r$', 'r̥', description='/r/ is devoiced word-finally')

    return word

def toWestGermanic(word, pos='', regions=[], **kwargs):
    word.set_stage('West Germanic')

    # Unstressed /ɑi̯, ɑu̯/ > /ɛː, ɔː/
    word.multisub(
        patterns=[r'(?<!ˈ)ɑi̯', r'(?<!ˈ)ɑu̯'],
        repls=['ɛː', 'ɔː'],
        description='Unstressed /ɑi̯, ɑu̯/ > /ɛː, ɔː/'
    )

    # Loss of word-final /-(i)z/ suffix
    # Adjectives lose only /-z/, others (= nouns) lose /-iz/
    if word.pos == 'ADJ':
        word.sub(fr'(z|(?<=[ptkfɸθ])s)$', '', description='Loss of word final /-z/ suffix')
    else:
        word.sub(fr'i?(z|(?<=[ptkfɸθ])s)$', '', description='Loss of word final /-(i)z/ suffix')
    # Loss of /-ɑ/ and /-ɑ̃/ suffixes
    word.sub(f'ɑ̃?$', '', description='Loss of /-ɑ/ and /-ɑ̃/ suffixes')
    # (unsure) /ɔ̃/ suffix > /ɑ/
    word.sub('ɔ̃$', 'ɑ', description='/ɔ̃, ɔ/ suffix > /ɑ/')

    # Adjectival /u/ suffix > /iː/
    if word.pos == 'ADJ':
        word.multisub(
            patterns=['(?<=[kɡ])u$', 'u$'],
            repls=['ʷiː', 'iː'],
            description='Adjectival /u/ suffix > /iː/'
        )

    # /zw, ðw/ > /ww/
    word.sub(r'[zð]w', 'ww', description='/zw, ðw/ > /ww/')

    # /x/ > /h/ except before obstruents
    word.multisub(
        patterns=['^xʷ', f'xʷ?(?![{obstruents}]|$)'], 
        repls=['hw', 'h'],
        description='/x/ > /h/ except before obstruents or word-finally')

    # /ɸ/ > /f/
    word.sub('ɸ', 'f')

    # /ð/ > /d/
    word.sub('ð', 'd')

    # /hr, hl, hn/ > voiceless /r̥, l̥, n̥/
    word.sub(r'h([rln])', r'\1̥', description='/hr, hl, hn/ > voiceless /r̥, l̥, n̥/')
    # Then merged with voiced sonorants except in the North Sea Germanic languages
    if 'North Sea' not in regions:
        word.sub(r'([rln])̥', r'\1', description='Voiceless sonorants /r̥, l̥, n̥/ merged with voiced equivalents')

    # /z/ > /r/
    word.sub('z', 'r')

    # West Germanic gemination: consonants (but not /r/) after a short vowel and before /j/ are geminated
    word.sub(rf'(?<={[vowels]})([^{vowels}jrː̯̃])j', r'\1\1j', description='West Germanic gemination before /j/')
    
    # West Germanic gemination: inconsistently before /l/ (e.g. EN apple, NL appel, DE Apfel - all require double /p/)
    word.sub(rf'(?<={[vowels]})([pb])l', r'\1\1l', description='West Germanic gemination before /l/')

    # /ij/ > /iː/
    word.multisub(
        patterns=[rf'(?<!ˈ)ij(?=ˈ?[{vowels}])', 'ij'], 
        repls=['j', 'iː'],
        description='/ij/ > /iː~j/'
    )

    return word

def toIngvaeonic(word, pos='', regions=[], **kwargs):
    word.set_stage('North Sea Germanic')

    # TODO this is copied from where it originally was within West Germanic stage, need to adapt to specific Ingvaeonic or Anglo-Frisian + Low German umlaut
    # Germanic allophonic umlaut: /ɑ, o, u/ > [æ, ø, y] when /i~j/ follow in the next syllable'
    word.set_rule(
        patterns=[rf'ɑ(?=ː?[{consonants}]*(i(?!̯)|j))', rf'ɔ(?=ː?[{consonants}]*(i(?!̯)|j))', rf'u(?=ː?[{consonants}]*(i(?!̯)|j))'],
        repls=['e', 'ø', 'y'],
        id='Germanic umlaut',
        immediate=True,
        description='Germanic allophonic umlaut: /ɑ, o, u/ > [æ, ø, y] when /i~j/ follow in the next syllable'
    )

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    return word

def toLowGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Old Saxon')

    # /ɑi̯, ɑu̯/ > /eː, oː/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯'],
        repls=['eː', 'oː'],
        description='/ɑi̯, ɑu̯/ > /eː, oː/'
    )

    # /θ/ > /d/
    word.sub('θ', 'd')

    # /β/ > /v/
    word.sub('β', 'v')

    # Final obstruent devoicing (fricatives first, later stops)
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ɣ'], description='Final obstruent devoicing (fricatives first, later stops)')

    word.set_stage('Middle Low German')

    # /w/ > /v/
    word.sub('w', 'v')

    # /sk, sʧ(i)/ > /ʃ/
    word.sub(rf'sk(i(ˈ?[{vowels}]|$))?', 'ʃ', description='/sk/ > /ʃ/')

    word.set_stage('Modern Low German')

    # Lengthening of (non-low?) vowels before /r/ + dental consonant (shared with Dutch)
    word.sub(rf'([oɔuʊyʏiɪeɛøœ])r([tdn])', r'\1ːr\2', description='Lengthening of vowels before /r/ + dental consonant')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # /eː, oː, øː/ > /eɪ̯, ɔʊ̯/
    word.multisub(
        patterns=['eː', 'oː', 'øː'],
        repls=['eɪ̯', 'ɔʊ̯', 'øʏ̯'],
        description='/eː, oː, øː/ > /eɪ̯, ɔʊ̯, øʏ̯/'
    )

    # Short vowels lower/laxen
    word.set_rule(
        patterns=[rf'i(?![ː̯]|.̯)', 
                  rf'y(?![ː̯]|.̯)', 
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ'],
        id='Germanic short vowel laxening',
        description='Short high and mid vowels laxen and/or lower'
    )

    # Postvocalic /r/ is vocalized to /ɐ̯/
    word.multisub(
        patterns=['ər', rf'([{vowels}][ː̯]?)r'], 
        repls=['ɐ', r'\1ɐ'], 
        description='Postvocalic /r/ is vocalized to /ɐ~ɐ̯/')

    return word

def toAngloFrisian(word, pos='', regions=[], **kwargs):
    word.set_stage('Anglo-Frisian')

    # Ingvaeonic nasal spirant law: Loss of nasals before fricatives
    # with nasalization and compensatory lengthening of the preceding vowel
    word.sub(fr'ː?[{nasals}]([{fricatives}])', r'̃ː\1', description='Ingvaeonic nasal spirant law: Loss of nasals before fricatives with nasalization and compensatory lengthening of the preceding vowel')

    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # Anglo-Frisian "brightening" of /ɑ/ > /æ/
    # unless followed by a geminate, by a back vowel in the next syllable, or a nasal
    word.multisub(
        patterns=[rf'ɑ(?!([{consonants}]*([ɑoɔuʊ]))|.̯|[̃mnŋ])', r'ɑː(?!w|.̯)'], 
        repls=['æ', 'æː'], 
        exception=[rf'æ([{consonants}])\1'], 
        description='Anglo-Frisian brightening: /ɑ, ɑː/ > /æ, æː/')

    # /ɑ̃ː, ɑːN/ merged with /õː, oːN/
    word.multisub(
        patterns=['ɑ̃ː', r'ɑː([mnŋ])'], 
        repls=['õː', r'oː\1'], 
        description='/ɑ̃ː, ɑːN/ merged with /õː, oːN/')
    
    # Subsequent loss of word-final /æ/, /ɑ/ and /ɑ̃/
    # This must follow Anglo-Frisian brightening because these vowels condition it in some words
    word.sub('(æ|ɑ̃?)$', '', description='Loss of word-final /æ/, /ɑ/ and /ɑ̃/')

    return word

def toFrisian(word, pos='', regions=[], **kwargs):
    word.set_stage('Old Frisian')

    # /k, ɣ/ palatalize to /ʧ, ʝ/ adjacent to front vowels and /j/
    word.multisub(
        patterns=[r'ɣ+(?=ˈ?[æeɛiɪyʏj])', 
                  r'k+(?=ˈ?[æeɛiɪyj])',
                  r'([æeɛiɪyʏj]̯?ː?)ɣ+', 
                  r'ɣ+(?=ˈ?[æeɛiɪyʏj])'
                  ],
        repls=['ʝ', 'ʧ', r'\1ʝ', r'ʝ'],
        description='/ɣ/ palatalizes to /ʝ/ adjacent to front vowels'
    )

    # /θ/ > /d/
    word.sub('θ', 'd')

    word.set_stage('West Frisian')

    return word

def toOldEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('Old English')
    
    word.modify_rule(
        id='Germanic umlaut',
        add_patterns=[rf'ɑ(?=ː?[{consonants}]*(i(?!̯)|j))'],
        add_repls=['æ'],
    )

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

    # Final short /ɔ/ becomes /u/
    word.sub('ɔ$', 'u', description='Final short /ɔ/ becomes /u/')
    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable (except before a geminate)
    word.sub(rf'æ(?=[{consonants}]*([ɑoɔuʊ]))', 'ɑ', 
             exception=[rf'ɑ([{consonants}])\1'],
             description='Old English /ɑ/-restoration: /æ/ backs to /ɑ/ when a back vowel follows in the next syllable')

    # Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels and /j/
    word.multisub(
        patterns=[
            r'([æeɛiɪyʏj]̯?ː?)ɣɣ', r'ɣɣ(?=ˈ?[æeɛiɪyʏj])', 
            r'([æeɛiɪyʏj]̯?ː?)ɣ', r'ɣ(?=ˈ?[æeɛiɪyʏj])', 
            r'([æeɛiɪyʏj]̯?ː?)x', r'x(?=ˈ?[æeɛiɪyʏj])', 
            r'([æeɛiɪyʏj]̯?ː?)k+', r'k+(?=ˈ?[æeɛiɪyʏj])'],
        repls=[r'\1ʝʝ', r'ʝʝ', r'\1ʝ', r'ʝ', r'\1ç', r'ç', r'\1ʧ', r'ʧ'],
        description='Velars /k, ɡ, x, ɣ/ palatalize to /ʧ, ʤ, ç, ʝ/ adjacent to front vowels'
    )

    # /ʝʝ/ > /ʤʤ/
    if 'Anglia' not in regions:
        word.multisub(
            patterns=['ʝʝ', 'ʤʤ$'], 
            repls=['ʤʤ', 'ʤ'],
            description=' /ʝʝ/ > /ʤ(ʤ)/')
    else:
        word.sub('ʝʝ$', 'ʤ', description='Anglian: /ʝʝ/ > /ʤ/ word finally only')

    # Denasalization of vowels
    word.sub('̃', '', description='Vowel denasalization')

    # "Breaking" (diphthongization) of (stressed?) front vowels before /r, l, x, w/
    word.sub(r'(ˈ[æeɛiɪyʏ]ː?)(?=[rlxw])', r'\1u̯', description='"Breaking" (diphthongization) of front vowels before /r, l, x, w/')

    # Diphthong height harmonization
    word.multisub(
        patterns=[r'ɑ(ː)?u̯', r'(æː?)u̯', r'[eɛ](ː)?u̯', r'ɑ(ː)?i̯', r'ɑ(ː)?æ̯'], #iu-iy?
        repls=[r'æ\1u̯', r'\1ɑ̯', r'e\1o̯', r'ɑ\1æ̯', r'ɑː'],
        description='Diphthong height harmonization'
    )

    # /sk, sʧ(i)/ > /ʃ/
    word.sub(rf's[kʧ](i(ˈ?[{vowels}]|$))?', 'ʃ', description='/sk, sʧ(i)/ > /ʃ/')

    # /lθ/ > /ld/
    word.sub('lθ', 'ld')

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{vowels}][̯̃ː]*)[fβv](?=ˈ?[{vowels}])', r'^[fβv]', rf'[fβv](?=$|[{consonants}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # Intervocalic /s/ > /z/
    word.sub(rf'([{vowels}][̯̃ː]*)s(?=ˈ?[{vowels}])', r'\1z', description='Intervocalic /s/ > /z/')

    # /ʝ/ > /j/
    word.sub('ʝ', 'j')

    # Stressed diphthongs lengthen if followed by only a single consonant
    word.sub_syl(rf'(ˈ[{vowels}])(?!̯)(?=([{vowels}]̯)([{consonants}])?([{consonants}]̩)?($|[{vowels}]))', 
             r'\1ː', 
             syl_type='ALL',
             use_context=True,
             description='Stressed diphthongs lengthen in open syllables or when followed by a single consonant')

    # Late Old English
    word.set_stage('Late Old English')

    # /ø/ unrounds to /e/
    word.sub(r'ˈø(ː)?', r'ˈe\1', description='Stressed /ø(ː)/ > /e(ː)/')

    # /ɣ/ > /x/ word finally
    word.sub('ɣ$', 'x', description='/ɣ/ > /x/ word finally')

    # /ɣ/ > /ɡ/ in all positions, ~10th century
    word.sub('ɣ', 'ɡ')

    # Unstressed vowel reduction
    # In unstressed syllables, only three vowels, /ɑ e u/, were distinguished.[5] Here /æ, e, i/ were reduced to /e/; /ɑ, o/ were reduced to /ɑ/, and /u/ remained. Unstressed /e, u/ were sometimes pronounced as [i, o], as in hāliġ and heofon.
    word.multisub(
        patterns=[r'(?<!ˈ)[æeɛi](?!̯)',
                  r'(?<!ˈ)[ɑo](?!̯)'
                  ],
        repls=[r'e', r'ɑ'],
        description='Unstressed vowel reduction'
    )
    
    # /l/ darkens in syllable coda
    word.multisub(
        patterns=[rf'([{vowels}].*)l'], 
        repls=[r'\1ɫ'], 
        syl_type='CLOSED',
        description='/l/ darkens in syllable coda',
        )

    return word

def toMiddleEnglish(word, pos='', regions=[], **kwargs):
    word.set_stage('Middle English')

    # # Homorganic lengthening:
    # # Vowels lengthened before /ld/, /mb/, /nd/, /rd/, probably also /ŋɡ/, /rl/, /rn/, when not followed by a third consonant or two consonants and two syllables
    # word.multisub(
    #     patterns=[rf'([{vowels}])(?=[lnr]d|mb)'],
    #     repls=[r'\1ː'],
    #     description='Homorganic lengthening: Vowels lengthened before /ld/, /mb/, /nd/, /rd/'
    # )

    # Lengthening of stressed short vowels in open syllables
    word.sub_syl(rf'ˈ([{vowels}])$', r'ˈ\1ː', syl_type='OPEN', description='Lengthening of stressed short vowels in open syllables')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # Diphthong smoothing
    word.multisub(
        patterns=[r'(æː?)ɑ̯', r'e(ː)?o̯'],
        repls=[r'\1', r'ø\1'],
        description='Diphthong smoothing: /æ(ː)ɑ̯, e(ː)o̯/ > /æ(ː), ø(ː)/'
    )

    # Middle English stressed vowel changes
    word.sub('ˈæː', 'ˈɛː', description='Stressed /æː/ > /ɛː/')
    word.sub(f'ˈɑː(?![{consonants}]*ɑ)', 'ˈɔː', description='Stressed /ɑː/ > /ɔː/') # unless followed by /ɑ/ in the next syllable, e.g. <name>
    word.sub('ˈ[æɑ](?!j)', 'ˈa', description='Stressed /æ, ɑ/ merged to /a/')
    word.sub(r'ˈø(ː)?', r'ˈe\1', description='Stressed /ø(ː)/ > /e(ː)/') # happens again, separate from Old English
    word.sub(r'ˈy(ː)?', r'ˈi\1', description='Stressed /y(ː)/ > /i(ː)/')

    # Most unstressed vowels reduced to schwa
    word.sub(rf'(?<!ˈ)[{vowels}]ː?(?!̯)', r'ə', description='Unstressed vowels reduced to schwa')

    word.set_stage('Late Middle English') # (c. 1400)

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if word.pos in 'VERB':
        word.sub('ən$', 'ə', description='Verbal /-ən/ suffix reduces to /-ə/')


    # Loss of word-final schwa
    word.sub('ə$', '', description='Loss of word-final schwa')
    
    # Loss of velar fricative /x~ç/ > ∅ with compensatory lengthening
    word.sub(r'(?<!r)ː?[xç]', 'ː', description='Loss of velar fricative /x~ç/ > ∅ with compensatory lengthening')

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
        patterns=['əɪ̯', 'ɛː(?!.̯)', 'əu̯', 'oː(?!.̯)', 'ɔː(?!.̯)', 'ɤ(?!.̯|ː)', 'eː(?!.̯)'],
        repls=['ʌɪ̯', 'eɪ̯', 'ɑu̯', 'oːu̯', 'oː', 'ʌ', 'eɪ̯'],
        description='Modern English vowel shift (c.1700-1800): /əɪ̯, ɛː, əu̯, oː, ɔː, ɤ, eː/ > /ʌɪ̯, eɪ̯, ɑu̯, oːu̯, oː, ʌ, eɪ̯/'
    )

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
    # /oʊ̯/ > /əɪ̯/ (20th century)
    word.sub('oʊ̯', 'əʊ̯')

    # /ɹ/ lost post-vocalically and causes compensatory lengthening in monophthongs other than /ə/
    word.multisub(
        patterns=[r'əɹ', rf'([{vowels}])ː?ɹ', r'(?<=̯)ɹ'],
        repls=[r'ɹ', r'\1ː', r''],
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

    # Cot-caught merger: /ɔ/ merged with /ɑ/ (except before /ɹ/)
    word.sub('ɔ(?!ɹ)', 'ɑ', description='Caught-cot merger: /ɔ/ merged with /ɑ/')

    word.sub('ʌɪ̯', 'aɪ̯')

    return word

def toScots(word, pos='', regions=[], **kwargs):
    word.set_stage('Scots')
    
    # Short /a/ merged with /ɑ/
    word.sub(r'a(?!ː)', 'ɑ', description='Short /a/ merged with /ɑ/')
    
    # /l~ɫ/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{vowels}].*)[lɫ](?=[^ˈ{vowels}])', r'\1w', syl_type='CLOSED', use_context=True, description='/l/ > /w/ in syllable coda')

    # /ow/ > /ʌʉ̯/
    word.sub('ow', 'ʌʉ̯')

    return word

def toOldDutch(word, pos='', regions=[], **kwargs):
    word.set_stage('Old Dutch')

    # Break up illegal consonant clusters at end of words
    word.add_illegal_sequence(fr'([{obstruents}])([{"".join(liquids.union(nasals))}])$', 
                              r'\1ə\2', 
                              description='Insert /ə/ to break up illegal consonant clusters at end of words',
                              immediate=True
                              )

    # Elision of intertonic unstressed vowels
    word.sub(fr'([{vowels}][̃ː]*([{vowels}]̯)?[{consonants}]+)([{vowels}])([{consonants}]*[{vowels}][ː̃]*)(?!̯)',
             r'\1\4',
             exception=[f'[{consonants}]{3,}'],
             description='Elision of intertonic unstressed vowels')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{consonants}])w(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # /β/ > /v/
    word.sub('β', 'v')

    # Intervocalic /w/ becomes /ɣ/ (unsure, needed for <negen>)
    word.sub(rf'([{vowels}][ː̯̃]?)w(?=ˈ?[{vowels}])', r'\1ɣ', description='Intervocalic /w/ becomes /ɣ/')

    # /-jɑn/ suffix becomes /-jen/
    word.sub('jɑn$', 'jen', description='/-jɑn/ suffix becomes /-jen/')

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    # /uː/ > /yː/
    word.sub('uː', 'yː')

    # /iu̯/ > /yː/
    word.sub('iu̯', 'yː')

    # Long vowels /iː, yː, ɔː/ diphthongize to /ɛi̯, œy̯, u̯o/
    word.multisub(
        patterns=['ˈiː', 'ˈyː', 'ˈɔː', 'ˈeː'],
        repls=['ˈɛi̯', 'ˈœy̯', 'ˈuo̯', 'ˈiə̯'],
        description='Stressed long vowels /iː, yː, ɔː, eː/ diphthongize to /ɛi̯, œy̯, uo̯, iə̯/'
    )

    # Diphthong shifts: /ɑi̯, ɑu̯, eu̯/ > /ei̯, ou̯, io̯/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯', 'eu̯'],
        repls=['ei̯', 'ou̯', 'io̯'],
        description='Diphthong shifts: /ɑi̯, ɑu̯, eu̯/ > /ei̯, ou̯, io̯/'
    )

    # Monophthongization: /ei̯, ou̯, uo̯/ > /eː, oː, uː/
    # Diphthong /ei̯/ remains and merges with /ɛi̯/ in certain cases (before velars + /l/?): <eik>, <eigen>, <heilig>
    word.multisub(
        patterns=['ei̯(?![kɡɣxɫl])', 'ou̯', 'uo̯'],
        repls=['eː', 'oː', 'uː'],
        description='Monophthongization: /ei̯, ou̯, uo̯/ > /eː, oː, uː/'
    )

    # /ei̯/ > /ɛi̯/ elsewhere (before velars + /l/?): <eik>, <eigen>, <heilig>
    word.sub('ei̯', 'ɛi̯', description='/ei̯/ > /ɛi̯/ elsewhere')

    # /uː/ > /yː/ before /r/
    word.sub('uːr', 'yːr', description='/uː/ > /yː/ before /r/')

    # Intervocalic /h/ is deleted
    word.sub(fr'([{vowels}][ː̯̃]?)h(ˈ?[{vowels}])', r'\1\2', description='Intervocalic /h/ is deleted')

    # /xs/ becomes geminate /ss/
    word.sub('xs', 'ss', description='/xs/ becomes geminate /ss/')

    # /l/ darkens to /ɫ/ between a back vowel and a dental consonant
    word.sub(r'([aɑoɔuʊ](.̯)?)l(?=[tdθð])', r'\1ɫ', description='/l/ darkens to /ɫ/ between a back vowel and a dental consonant')

    # Short /u/ lowered to /o/
    word.sub('u(?![̯ː])', 'o', description='Short /u/ lowered to /o/')

    # Unstressed short /i/ merged with /e/
    word.sub('(?<!ˈ)i(?![ː̯])', 'e', description='Unstressed short /i/ merged with /e/')

    # /ɑ/ merged with /o/ before /ɫ/
    word.sub('ɑɫ', 'oɫ', description='/ɑ/ merged with /o/ before /ɫ/')

    # /ɫ/ vocalizes to /u̯/ in syllable coda
    word.sub_syl(rf'([{vowels}].*)ɫ', r'\1u̯', syl_type='CLOSED', description='/ɫ/ vocalizes to /u̯/ in syllable coda')

    # Final obstruent devoicing
    word.set_rule(
        func=finalDevoicing, 
        phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ɣ'], 
        #devoice_dict=defaultdict(lambda x: x+'̥'),
        description='Final obstruent devoicing')

    # MIDDLE DUTCH (c. 1150-1500 CE)
    word.set_stage('Middle Dutch')

    # /w, v/ merged to /ʋ/ except in long diphthongs <eeuw>, <ieuw>
    word.sub('(?<!ː)[vw]', 'ʋ', description='/w, v/ merged to /ʋ/')

    # Voiceless fricatives become voiced syllable-initially
    word.multisub(
        patterns=['^f', '^θ', '^s(?![tpkxχlɫnm])', '^x', '^h'],
        repls=['v', 'ð', 'z', 'ɣ', 'ɦ'],
        syl_type='ALL',
        description='Voiceless fricatives become voiced syllable-initially: /f, θ, s, x, h/ > /v, ð, z, ɣ, ɦ/'
    )

    # /ɛ/ > /ɛi̯/ before /n/ plus another consonant, e.g. <einde>
    word.sub(fr'ɛ(?=n[{consonants}])', 'ɛi̯', description='/ɛ/ > /ɛi̯/ before /n/ plus another consonant')

    # Dental fricatives /θ, ð/ merged with /d/, geminate /θθ/ becomes /ss/
    word.sub('θθ', 'ss')
    word.sub('[θð]', 'd', description='Dental fricatives /θ, ð/ merged with /d/')

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.?̯)|̃)', r'ə+'], 
        repls=[r'ə', 'ə'], 
        description='Unstressed vowels reduce to /ə/')
    
    # /io̯/ > /ie̯/
    word.sub('io̯', 'ie̯')

    # /l/ darkens to /ɫ/ everywhere # Middle Dutch
    word.sub('l', 'ɫ', description='/l/ darkens to /ɫ/ everywhere')

    # /ft/ > /xt/ (e.g. <lucht>)
    word.sub('ft', 'xt')

    # Short /i, y/ lowered to /ɪ, ʏ/
    word.multisub(
        patterns=[
            'i(?![ː̯]|.̯)',
            'y(?![ː̯]|.̯)'],
        repls=['ɪ', 'ʏ'],
        description='Short /i, y/ lowered to /ɪ, ʏ/'
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    # Lengthened /ɪː, ʏː/ lowered to /eː, øː/
    word.multisub(
        patterns=['ɪː', 'ʏː'],
        repls=['eː', 'øː'],
        description='Lengthened /ɪː, ʏː/ lowered to /eː, øː/')

    # Lengthening of (non-low?) vowels before /r/ + dental consonant (shared with Low German)
    word.sub(rf'([oɔuʊyʏiɪeɛøœ])r([tdn])', r'\1ːr\2', description='Lengthening of vowels before /r/ + dental consonant')

    # Final /ə/ is dropped
    word.sub('ə$', '', description='Final /ə/ is dropped')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋ[ɡk]', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')
    
    word.set_stage('Early Modern Dutch')

    word.sub('ie̯', 'iː')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # /sk/ > /sx/
    word.sub('sk', 'sx')
    
    return word

def toModernDutch(word, pos='', regions=[], **kwargs):
    word.set_stage('Dutch')
    
    # Word-final /sx/ simplified to /s/
    word.sub('sx$', 's', description='Word-final /sx/ simplified to /s/')

    # /r/ > /ɾ/
    word.sub('r', 'ɾ')

    # /ou̯/ > /ɑu̯/ (alternatively /ɔu̯/)
    word.sub('ou̯', 'ɑu̯')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)', 
                  rf'y(?![ː̯]|.̯)', 
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )
    # Then long high vowels shorten
    word.sub(r'([iu])ː', r'\1', description='Long high vowels shorten: /iː, uː/ > /i, u/')
    # Long /ɑː/ fronts to /aː/ (when? Afrikaans still has back vowel)
    word.sub('ɑː', 'aː', description='Long /ɑː/ is fronted to /aː/')

    # /ɣ, x/ merged to /χ/
    word.sub('[ɣx]', 'χ', description='/ɣ, x/ merged to /χ/')

    return word

def toAfrikaans(word, pos='', regions=[], **kwargs):
    word.set_stage('Afrikaans')
    
    # Word-final /sx/ simplified to /s/
    word.sub('sx$', 's', description='Word-final /sx/ simplified to /s/')

    # /v, z, ɣ/ merge with /f, s, χ/
    word.multisub(
        patterns=['[ɣx]', '[fv]', '[sz]'], 
        repls=['χ', 'f', 's'], 
        description='/v, z, ɣ/ merge with /f, s, χ/')
    
    # /ʋ/ > /v, w/
    word.sub('(?<!s)ʋ', 'v', description='/ʋ/ > /v/')
    word.sub('(?<=s)ʋ', 'w', description='/ʋ/ > /w/')

    # Long mid vowels diphthongize: /oː, eː/ > /ʊə̯, ɪə̯/
    word.multisub(
        patterns=['oː', 'eː', r'(ə(̯)?)+'],
        repls=['ʊə̯', 'ɪə̯', r'ə\2'],
        description='Long mid vowels diphthongize: /oː, eː/ > /ʊə̯, ɪə̯/'
    )
    
    # Afrikaans diphthong shifts: /œy̯, ou̯, ɛi̯/ > /œɪ̯, œu̯, əɪ̯/
    word.multisub(
        patterns=['ou̯', 'œy̯', 'ɛi̯'],
        repls=['œu̯', 'œɪ̯', 'əɪ̯'],
        description='Afrikaans diphthong shifts: /œy̯, ou̯, ɛi̯/ > /œɪ̯, œu̯, əɪ̯/'
    )
    
    # Short /ɑ/ > /a/
    word.sub('ɑ(?!ː)', 'a', description='Short /ɑ/ > /a/')
    
    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',],
        repls=['ɔ', 'ɛ'],
        description='Short mid vowels laxen and lower'
    )
    # Then long high vowels shorten
    word.sub(r'([iu])ː', r'\1', description='Long high vowels shorten: /iː, uː/ > /i, u/')
    # /ɪ/ lowered further to /ə/
    word.sub('ɪ(?!.?̯)', 'ə', description='/ɪ/ lowered further to /ə/')
    
    # Loss of /-ən/ suffix on verbs
    if word.pos == 'VERB':
        word.sub('ən$', '', description='Loss of /-ən/ suffix on verbs')

    return word

def toLimburgish(word, pos='', regions=[], **kwargs):
    word.set_stage('Limburgish')

    return word

def toHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Old High German')
    
    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # /a/ inserted to break up illegal clusters
    word.sub(r'([pbtdkɡmnŋ])([r])$', r'\1a\2', description='/a/ inserted to break up illegal clusters')
    # Metathesis 
    word.sub(r'(?<![lr])([lr])([uoɔ])$', r'\2\1', description='Liquid metathesis')
    
    # /ɔ/ lengthens in open syllables (unsure, needed for DE fühlen; other vowels?)
    word.sub_syl('ɔ(?!ː)', 'ɔː', syl_type='OPEN', description='/ɔ/ lengthens in open syllables')
    
    # Stressed /ɔː/ > /uo̯/
    word.sub('ˈɔː', 'ˈuo̯', description='Stressed /ɔː/ > /uo̯/')
    
    # Stressed /uː/ > /uo̯/ after velars (unsure, e.g. DE Kuh vs. Sau)
    word.sub('(?<=[kɡ])ˈuː', 'ˈuo̯', description='Stressed /uː/ > /uo̯/ after velars')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{consonants}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')    

    # High German umlaut: /ɑ, o, u/ > [ɛ, ø, y] when /i~j/ follow in the next syllable
    # /eu̯/ merges with /iu̯/ under i-umlaut and u-umlaut 
    # unsure if /ɑ/ > /ɛ/ or /æ/, TBD # TODO 
    word.set_rule(
        patterns=[rf'ɑ(?=ː?[{consonants}]*(i(?!̯)|j))', 
                  rf'ɔ(?=ː?[{consonants}]*(i(?!̯)|j))', 
                  rf'u(?=ː?[{consonants}]*(i(?!̯)|j))',
                  rf'(eu̯|io̯)(?=[{consonants}]*([iu](?!.?̯)|j))',
                  rf'(uo̯)(?=[{consonants}]*([iu](?!.?̯)|j))'
                  ],
        repls=['ɛ', 'ø', 'y', 'iu̯', 'yə̯'],
        id='High German umlaut',
        description='High German umlaut: /ɑ, o, u/ > /ɛ, ø, y/ when /i/ or /j/ follow in the next syllable'
    )
    # /eu̯/ > /io̯/ when not umlauted
    word.sub('e(u̯|w+)[oɔ]?', 'io̯', description='/eu̯~ew/ > /io̯/ when not umlauted')
    # Loss of /-i/ suffix following cementing of umlaut
    word.sub(rf'([{vowels}].*)iː?$', r'\1', description='Loss of /-i/ suffix')
    # Loss of /-u/ suffix (seemingly only after coronals/dentals?)
    word.sub(rf'([{vowels}].*[tdθð])uː?$', r'\1', description='Loss of /-u/ suffix')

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
        patterns=['ɑi̯w', 'ɑi̯(?=[rhx])', 'ɑi̯', 'ɑu̯(?=[rhxwθðtd]|$)', 'ɑu̯'], 
        repls=['eː', 'eː', 'ei̯', 'oː', 'ou̯'],
        description='/ɑi̯(w), ɑu̯/ > /ei̯~eː, ou̯~oː/')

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
        repls=[r'\1ff', r'\1f', r'\1s̻s̻', r'\1s̻', r'\1xx', r'\1x'],
        description='High German consonant shift: /p, t, k/ > /(f)f, (s̻)s̻, (x)x/'
    )

    # /kʷ, ɡʷ/ merged with /k, ɡ/
    word.sub(r'(?<=[kɡ])ʷ', '', description='/kʷ, ɡʷ/ merged with /k, ɡ/')

    # High German consonant shift: Phase 2 (by 8th century)
    word.multisub(
        patterns=['pp', '^p', '(?<=[lrmnŋ])p', 'tt', '^t', '(?<=[lrmnŋ])t'],
        repls=['p͡f', 'p͡f', 'p͡f', 'ʦ', 'ʦ', 'ʦ'],
        description='High German consonant shift: /p, t/ > /p͡f, ʦ/ when word-initial, geminate, or post-sonorant'
    )
    if 'Upper German' in regions:
        word.multisub(
            patterns=['kk', '^k', '(?<=[lrmnŋ])k'],
            repls=['k͡x', 'k͡x', 'k͡x'],
            description='Upper High consonant shift: /k/ > /k͡x/ when word-initial, geminate, or post-sonorant'
        )

    # /β, ɣ/ > /b, ɡ/ in all positions
    word.multisub(patterns=['ɣ', 'β'], repls=['ɡ', 'b'], description='/β, ɣ/ > /b, ɡ/ in all positions')

    # High German consonant shift: Phase 3 (~8-9th century)
    # Not in Central Franconian (Luxembourgish, Ripuarian)
    if 'Central German' not in regions:
        word.sub('d', 't', description='High German consonant shift: /d/ > /t/')
    # /b, ɡ/ > /p, k/ occurs only in geminates except in Upper German
    word.multisub(
        patterns=['bb', 'ɡɡ'], 
        repls=['pp', 'kk'],
        description='High German consonant shift: /b, ɡ/ > /p, k/')
    if 'Upper German' in regions:
        word.multisub(
            patterns=['b+', 'ɡ+'], 
            repls=['b̥', 'ɡ̊'],
            description='Upper High German consonant shift: /b, ɡ/ > /b̥, ɡ̊/')


    # /β/ > /b/ intervocalically and after /l/
    word.sub(f'([{vowels}l]ː̯?)β', r'\1b', description='/β/ > /b/ intervocalically and after /l/')

    # /sk/ > /ʃʃ/ in all positions
    word.multisub(
        patterns=['ski?j?', '^ʃʃ'], 
        repls=['ʃʃ', 'ʃ'],
        description='/sk/ > /ʃʃ/'
    )

    # /s/ > /ʃ/ before another consonant (not before another /s/)
    word.sub_syl(rf'^s(?=[{consonants}])', 'ʃ', exception=['ʃs'], syl_type='ALL', description='/s/ > /ʃ/ before another consonant in syllable onset')

    # /θ/ > /d/
    word.sub('θ', 'd')

    # Initial /w, h/ are dropped before another consonant
    word.sub(rf'^[wh](?=[{consonants}])', '', description='Initial /w, h/ are dropped before another consonant')

    return word

def toMiddleHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Middle High German')

    # /au̯/ > /ou̯/
    word.sub('ɑu̯', 'ou̯')

    # /iɔ/ > /iu̯/
    word.sub(r'i(ː)?ɔ', r'i\1u̯', description='/iɔ/ > /iu̯/')
    
    # /iu̯/ > /yː/
    word.sub('iː?u̯u?', 'yː', description='/iu̯/ > /yː/')

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.̯)|[̯̃])', 'ə+'], 
        repls=[r'ə', 'ə'], 
        description='Unstressed vowels reduce to schwa')
    
    # /ə/ > /i/ adjacent to velars (unsure)
    word.sub(r'ə(?=[kɡŋ]̊?$)', 'i', description='/ə/ > /i/ adjacent to velars')
    
    # /i/ rounds to /y/ when surrounded by labials within a syllable
    word.sub_syl(r'(?<=[mpbfv])(ˈ)?i(?=[mpbfv])', r'\1y', syl_type='ALL', description='/i/ rounds to /y/ when surrounded by labials')

    # /s̻/ merged with /s/
    word.sub('s̻', 's', description='/s̻/ merged with /s/')

    # Initial and intervocalic /s/ > /z/
    word.sub(rf'(^|[{vowels}][ː̯]?)s(?=ˈ?[{vowels}])', r'\1z', description='Initial and intervocalic /s/ > /z/')

    # /ŋɡ/ > /ŋ/ within syllables
    word.sub_syl('ŋ[ɡk]$', 'ŋ', syl_type='ALL', description='/ŋɡ/ > /ŋ/')
    
    # /m/ > /n/ in syllable coda before another consonant
    word.sub_syl(rf'([{vowels}ˌ].*)m(?!$)', r'\1n', syl_type='CLOSED', description='/m/ > /n/ in syllable coda before another consonant')

    # Final devoicing
    word.set_rule(
        func=finalDevoicing, 
        phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ɣ'], 
        #devoice_dict=defaultdict(lambda x: x+'̥'),
        id='final obstruent devoicing',
        description='Final obstruent devoicing')
    
    devoice_map = devoice_dict.copy()
    del devoice_map['ʁ']
    word.set_rule(
        func=RegressiveVoicingAssimilation,
        devoice_dict=devoice_map,
        to_voiced=False,
        id='regressive voicing assimilation',
        description='Regressive voicing assimilation'
    )
    
    word.set_stage('Early New High German')
    # /ə/ elided between licit consonants
    word.sub(rf'([{vowels}][̯ː]*[ptkbdɡmnŋlr]+)ə([{plosives}{fricatives}l])', 
             r'\1\2', 
             exception=[r'n[kɡ]'],
             description='Schwa elided between licit consonants')
    
    # Syllabification of nasals and /l/
    word.sub(rf'([^{vowels}ː̯mnŋlʀr][̯ː]*)([lmnŋ])(?=[^ˈ{vowels}]|$)', r'\1\2̩', description='Syllabification of nasals and /l/')
    
    # Exception: DE schlagen
    # /ɡ/ instead of /h/ in infinitive and present tense forms due to analogy with past tense forms
    if 'Central German' not in regions:
        word.add_irregularity(
            etymons=['slˈɑxɑnɑ̃'],
            patterns=['h'],
            repls=['ɡ'],
            description='/ɡ/ > /h/ in infinitive and present tense forms due to analogy with past tense forms'
        )
    
    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{vowels}])ː?h', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')
    
    return word

def toNewHighGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Early New High German')

    # Stressed vowels lengthen if followed by only a single consonant (other than nasals)
    # affricates count like two consonants
    word.sub_syl(rf'(ˈ[{vowels}])(?!.̯)(?=([{consonants}])?([{consonants}]̩)?($|[{vowels}]))', 
             r'\1ː', 
             exception=[r'ː([ʦŋ]|.͡)'],
             syl_type='ALL',
             use_context=True,
             description='Stressed short vowels lengthen in open syllables or when followed by a single consonant')

    # # Lengthening of stressed short vowels in open syllables
    # word.sub_syl(rf'ˈ([{vowels}])$', r'ˈ\1ː', 
    #              syl_type='OPEN', 
    #              split_affricate=True, 
    #              exception=[r'ː(ʦ|.͡)'],
    #              description='Lengthening of stressed short vowels in open syllables')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # /ou̯/ > /au̯/
    word.sub('ou̯', 'aʊ̯')

    # /uo̯/ > /uə̯/
    word.multisub(
        patterns=['uo̯', 'io̯'],
        repls=['uə̯', 'iə̯'],
        description='/uo̯, io̯/ reduced to /uə̯, iə̯/'
    )

    # /r/ > /ʀ/ (unsure of when, perhaps an areal feature affecting German, Yiddish, Luxembourgish but not Swiss German)
    # same with /w/ > /v/, though Swiss German also has this
    word.sub('r', 'ʀ')
    word.sub('w', 'v')
    
    # Word-final /ɪɡ/ [ɪk] > /ɪç/
    word.sub(r'(?<=[iɪ])[ɡk]$', 'ç', description='Word-final /iɡ/ [ik] > /iç/')

    # /t/ > /ʦ/ before /v/ (unsure)
    word.sub('tʰ?v', 'ʦv', description='/t/ > /ʦ/ before /v/')

    # Unstressed /e/ reduces to /ə/
    word.sub('(?<!ˈ)e', 'ə', description='Unstressed /e/ reduces to /ə/')

    # Short vowels lower/laxen
    word.set_rule(
        patterns=[rf'i(?![ː̯]|.̯)', 
                  rf'y(?![ː̯]|.̯)', 
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ'],
        id='Germanic short vowel laxening',
        description='Short high and mid vowels laxen and/or lower'
    )
    
    # Loss of /-ə/ suffix on adjectives
    if word.pos == 'ADJ':
        word.sub('ə$', '', description='Loss of /-ə/ suffix on adjectives')

    return word

def toStandardGerman(word, pos='', regions=[], **kwargs):

    word.set_stage('Standard German')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/
    word.multisub(
        patterns=['iː', 'yːj?', 'uː'],
        repls=['aɪ̯', 'ɔʏ̯', 'aʊ̯'],
        description='Diphthongization of long high vowels /iː, yː, uː/ > /aɪ̯, ɔʏ̯, aʊ̯/'
    )
    word.sub('ei̯', 'aɪ̯')

    # Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/
    word.sub(r'(?<=[iyu])ə̯', r'ː', description='Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ŋɡ/ simplified to /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ simplified to /ŋ/')

    # /xs/ > /ks/
    word.sub('xs', 'ks')
    
    # /x/ > /ç/ except adjacent to back vowels
    word.sub(r'x(?!ˈ?[aɑoɔuʊ])', 'ç', exception=[r'[aɑoɔuʊ][ː̯]*ç'], description='/x/ > /ç/ except adjacent to back vowels')

    # Monosyllabic feminine nouns add /ə/ suffix (after certain consonants only?)
    if word.pos == 'NOUN_FEM':
        word.sub_nsyl(fr'(?<=[ç])$', 'ə', n_syl=1, op='=', description='Feminine nouns add /ə/ suffix')

    # /ʀ/ > /ʁ/
    word.sub('ʀ', 'ʁ')

    # Postvocalic /ʁ/ is vocalized to /ɐ̯/
    word.multisub(
        patterns=['əʁ', rf'([{vowels}][ː̯]?)ʁ'], 
        repls=['ɐ', r'\1ɐ'], #r'\1ɐ̯'], 
        description='Postvocalic /ʁ/ is vocalized to /ɐ~ɐ̯/')

    return word

def toYiddish(word, pos='', regions=[], **kwargs):
    word.set_stage('Yiddish')

    # Loss of final obstruent devoicing
    word.end_rule('final obstruent devoicing')

    # Development of regressive voicing assimilation
    word.set_rule(func=RegressiveVoicingAssimilation, exception=[r'[bdɡʣzʒɣɦ]v'], description='Regressive voicing assimilation')

    # /p͡f/ simplified to /f/
    word.sub('p͡f', 'f', description='/p͡f/ simplified to /f/')

    # Centralizing diphthongs simplified to monophthongs
    word.sub('ə̯', '', description='Centralizing diphthongs simplified to monophthongs')

    # /œ, øː/ and /ʏ, yː/ merged with /ɛ, e:/ and /ɪ, i:/
    word.multisub(
        patterns=['œ', 'øː', 'ʏ', 'yː'],
        repls=['ɛ', 'eː', 'ɪ', 'iː'],
        description='Front rounded vowels /œ, øː/ and /ʏ, yː/ merged with /ɛ, eː/ and /ɪ, iː/'
    )
    
    # Diphthongization of certain long vowels /iː, uː/ > /aɪ̯, aʊ̯/
    word.multisub(
        patterns=['iː', '[uo]ː'],
        repls=['aɪ̯', 'aʊ̯'],
        description='Diphthongization of certain long vowels /iː, uː~oː/ > /aɪ̯, aʊ̯/'
    )

    # /aʊ̯/ > /ɔɪ̯/
    word.sub('aʊ̯', 'ɔɪ̯')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # Final /ə/ is dropped
    word.sub('ə$', '', description='Final /ə/ is dropped')
    # /ə/ dropped between a fricative and stop or nasal
    word.sub(fr'(?<=[^mnŋ][{plosives.union(fricatives)}])ə(?=[{plosives.union(nasals).union({"l"})}])', '', description='/ə/ dropped between a fricative and stop or nasal')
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

def toCentralFranconian(word, pos='', regions=[], **kwargs):
    word.set_stage('Central Franconian')

    # /xs/ becomes geminate /ss/
    word.sub('xs', 'ss', description='/xs/ becomes geminate /ss/')
    
    return word

def toRipuarian(word, pos='', regions=[], **kwargs):
    word.set_stage('Ripuarian')

    return word


def toLuxembourgish(word, pos='', regions=[], **kwargs):
    word.set_stage('Luxembourgish')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # /ei̯/ > /eː/
    word.sub('ei̯', 'eː')

    # Diphthongization of long vowels /iː~yː, uː, oː/ > /æːɪ̯, æːʊ̯, əʊ̯/
    word.multisub(
        patterns=['[iy]ː', 'uː', 'oː', 'ɛː'],
        repls=['æːɪ̯', 'æːʊ̯', 'əʊ̯', 'əɪ̯'],
        description='Diphthongization of long vowels /iː~yː, uː, oː, əɪ̯/ > /æːɪ̯, æːʊ̯, əʊ̯, əɪ̯/'
    )

    # /aʊ̯, aɪ̯, yə̯/ > /æːʊ̯, æːɪ̯, əɪ̯/
    word.sub(r'a(?=[ʊɪ]̯)', r'æː', description='/aʊ̯, aɪ̯/ > /æːʊ̯, æːɪ̯/')
    # /iə̯, iə̯/ > /əɪ̯/
    word.sub('[iy]ə̯', 'əɪ̯', description='/iə̯, iə̯/ > /əɪ̯/')

    # Postvocalic /ʀ/ is lost, lengthens preceding vowel
    word.multisub(
        patterns=[rf'([{vowels}])ː?ʀ', rf'([{vowels}]̯)ʀ'],
        repls=[r'\1ː', r'\1'],
        description='Postvocalic /ʀ/ is lost, lengthens preceding vowel')


    return word

def toUpperGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Upper German')

    
    word.sub('w', 'ʋ')
    
    word.sub('ao̯', 'ou̯')
    
    word.sub('ʃʃ', 'ʃ')
    
    # Loss of voicing distinction on stops and fricatives
    word.multisub(
        patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])', 'v', 'z'],
        repls=['b̥', 'd̥', 'ɡ̊', 'f', 's'],
        description='Loss of voicing distinction on stops'
    )
    
    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')
    
    return word

def toBavarian(word, pos='', regions=[], **kwargs):
    word.set_stage('Bavarian')
    
    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # Bavarian diphthong shifts
    word.multisub(
        patterns=['ei̯', 'ao̯', 'uo̯', 'yə̯'],
        repls=['oɐ̯', 'ou̯', 'uɐ̯', 'iɐ̯'],
        description='Bavarian diphthong shifts: /ei̯, ao̯, uo̯, yə̯/ - /oɐ̯, ou̯, uɐ̯, iɐ̯/'
    )

    # Long high vowels become diphthongs
    word.multisub(
        patterns=['iː', 'uː'],
        repls=['ai̯', 'au̯'],
        description='Long vowels become diphthongs: /iː, uː/ > /ai̯, au̯/'
    )
    
    # Boarische Sülmschnitgsez
    # Stops become lenis following long vowels and diphthongs
    # Stops become fortis following short vowels
    word.multisub(
        patterns=['(?<=[ː̯])p', '(?<=[ː̯])t', '(?<=[ː̯])k'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='Boarische Sülmschnitgsez: Stops become lenis following long vowels and diphthongs'
    ) 
    word.multisub(
        patterns=[rf'(?<=[{vowels}])b̥?', rf'(?<=[{vowels}])d̥?', rf'(?<=[{vowels}])ɡ̊?'],
        repls=['p', 't', 'k'],
        description='Boarische Sülmschnitgsez: Stops become fortis following short vowels'
    ) 

    # Postvocalic /r/ is vocalized to /ɐ~a/
    word.multisub(
        patterns=['ər', rf'([{vowels}][ː̯]?)r'], 
        repls=['a', r'\1ɐ'], 
        description='Postvocalic /ʁ/ is vocalized to /ɐ~a/')
    
    # /l/ > /j/ in syllable coda
    word.sub_syl(rf'([{vowels}][ː̯]?)l+', r'\1j', syl_type='CLOSED', description='/l/ > /j/ in syllable coda')

    return word

def toSwissGerman(word, pos='', regions=[], **kwargs):
    word.set_stage('Swiss German')

    word.sub('i[ou]̯', 'yː')
    
    # /k͡x~x/ > /χ/
    word.sub('(k͡)?x+', 'χ', description='/k͡x~x/ > /χ/')
    
    # /ɛ/ > /æ/
    word.sub('ɛ', 'æ') 

    return word

# Define regions
UpperGerman = Region(name='Upper German')
CentralGerman = Region(name='Central German')
Anglia = Region(name='Anglia')
NorthSea = Region(name='North Sea')
EastScandinavia = Region(name='East Scandinavia')
WestScandinavia = Region(name='West Scandinavia')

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
    regions = [EastScandinavia]
)

Swedish = Lect(
    name = "Swedish",
    ancestor = OldEastNorse,
    innovations = [toContinentalScandinavian, toSwedish]
)

Danish = Lect(
    name = "Danish",
    ancestor = OldEastNorse,
    innovations = [toContinentalScandinavian, toDanish]
)

Bokmal = Lect(
    name = "Bokmål",
    ancestor = OldEastNorse,
    innovations = [toContinentalScandinavian, toNorwegian]
)

Nynorsk = Lect(
    name = "Nynorsk",
    ancestor = OldWestNorse,
    innovations = [toContinentalScandinavian, toNorwegian]
)

Faroese = Lect(
    name = "Faroese",
    ancestor = OldWestNorse,
    innovations = [toInsularScandinavian, toFaroese]
)

Icelandic = Lect(
    name = "Icelandic",
    ancestor = OldWestNorse,
    innovations = [toInsularScandinavian, toIcelandic]
)

ProtoWestGermanic = Lect(
    name = 'Proto-West Germanic',
    innovations = [toNorthwestGermanic, toWestGermanic]
)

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

SwissGerman = Lect(
    name = "Swiss German",
    ancestor = MiddleHighGerman,
    innovations = [toUpperGerman, toSwissGerman],
    regions = [UpperGerman]
)

Bavarian = Lect(
    name = "Bavarian",
    ancestor = MiddleHighGerman,
    innovations = [toUpperGerman, toBavarian],
    regions = [UpperGerman]
)

StandardGerman = Lect(
    name = "Standard German",
    ancestor = MiddleHighGerman,
    innovations = [toNewHighGerman, toStandardGerman]
)

Yiddish = Lect(
    name = "Yiddish",
    ancestor = MiddleHighGerman,
    innovations = [toNewHighGerman, toYiddish]
)

Luxembourgish = Lect(
    name = "Luxembourgish",
    ancestor = MiddleHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toLuxembourgish],
    regions = [CentralGerman]
)

Ripuarian = Lect(
    name = "Ripuarian",
    ancestor = MiddleHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toRipuarian],
    regions = [CentralGerman]
)

OldDutch = Lect(
    name = "Old Dutch",
    ancestor = ProtoWestGermanic,
    innovations = [toOldDutch]
)

Dutch = Lect(
    name = "Dutch",
    ancestor = OldDutch,
    innovations = [toModernDutch]
)

Afrikaans = Lect(
    name = "Afrikaans",
    ancestor = OldDutch,
    innovations = [toAfrikaans]
)

Limburgish = Lect(
    name = "Limburgish",
    ancestor = ProtoWestGermanic,
    innovations = [toLimburgish]
)

LowSaxon = Lect(
    name = "Low German",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toLowGerman],
    regions=[NorthSea]
)

WestFrisian = Lect(
    name = "West Frisian",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toAngloFrisian, toFrisian],
    regions=[NorthSea]
)

OldEnglish = Lect(
    name = "Old English",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toAngloFrisian, toOldEnglish],
    regions=[NorthSea]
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
    innovations = [toScots]
)

BritishEnglish = Lect(
    name = "British English",
    ancestor = MiddleEnglish,
    innovations = [toModernEnglish, toBritishEnglish]
)

AmericanEnglish = Lect(
    name = "American English",
    ancestor = MiddleEnglish,
    innovations = [toModernEnglish, toAmericanEnglish]
)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='Germanic/GermanicReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='Proto-Germanic', help='Ancestral variety')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False)
    args = parser.parse_args()

    lang_functions = {
        'Old Norse':OldWestNorse,
        'Icelandic':Icelandic,
        'Faroese':Faroese,
        'Nynorsk Norwegian':Nynorsk,
        'Bokmål Norwegian':Bokmal,
        'Danish':Danish,
        'Swedish':Swedish,
        'Old English':OldEnglish,
        'English':BritishEnglish,
        'American English':AmericanEnglish,
        'Scots':Scots,
        'West Frisian':WestFrisian,
        'Low Saxon':LowSaxon,
        'Dutch':Dutch,
        'Afrikaans':Afrikaans,
        'Limburgish':Limburgish,
        'Ripuarian':Ripuarian,
        'Luxembourgish':Luxembourgish,
        'German':StandardGerman,
        'Yiddish':Yiddish,
        'Bavarian':Bavarian,
        'Swiss German':SwissGerman,
    }

    # Reconstruct all available languages by default
    if args.langs is None:
        langs = list(lang_functions.keys())
    else:
        langs = args.langs

    if args.words is not None:
        for word in args.words:
            for lang in langs:
                s = ''
                func = lang_functions[lang].reflex
                if type(func) == tuple:
                    func, kwargs = func
                else:
                    kwargs = {}
                reflex = func(word, **kwargs)
                l1 = f'{args.ancestor} /{word}/' 
                l2 = f'\t>{lang}: /{reflex.form}/ ({reflex.n_changes} changes)'
                s += '\n\n' + l1 + '\n' + l2
                changes = reflex.trace_changes()
                s += '\n' + changes
                print(s)
            print('\n')
        exit()


    if 'test' in args.do:
        test_data = load_reconstruction_file(args.file, args.ancestor, sep=args.sep)


        for lang in langs:
            try:
                func = lang_functions[lang].reflex
                if isinstance(func, tuple):
                    func, kwargs = func
                else:
                    kwargs = {}
                if re.search('Norwegian', lang):
                    lang_name = re.sub(r'(\S+) ?Norwegian', r'Norwegian\1', lang)
                else:
                    lang_name = re.sub(' ', '', lang)
                test_forms([lang], func, test_data, trace_incorrect=True, trace_correct=True, warn_unused=args.warn_unused, log=f'Germanic/{lang_name}Evolution.txt', **kwargs)
            except KeyError:
                raise KeyError(f'Variety "{lang}" not found in {args.file}')