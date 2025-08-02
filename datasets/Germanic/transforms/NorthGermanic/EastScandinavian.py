import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.Ingvaeonic.LowGerman import MiddleLowGerman
from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import (
    ProtoNorse, toLateOldNorse, toOldNorse)
from datasets.Germanic.transforms.NorthGermanic.WestScandinavian import \
    toModernNorwegian
from datasets.Germanic.transforms.regions import (ContinentalScandinavia,
                                                  Dalarna, EastScandinavia,
                                                  WestScandinavia)
from histphon.constants import (CONSONANTS, OBSTRUENTS, SONORANTS, VERB_TAG,
                                VOWELS)
from histphon.reconstruction import Lect
from phonUtils.initPhoneData import (fricatives, liquids, nasals, plosives,
                                     velar)


def toDanish(word, **kwargs):
    old_danish = "Old Danish"
    word.set_stage(old_danish) # ~ c. 1000

    # Intervocalic /lj/ > /ll/
    word.sub(rf'([{VOWELS}][ː̯]*)lj(?=ˈ?[{VOWELS}])', r'\1ll', description='Intervocalic /lj/ > /ll/')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # Word final /eː/ diphthongizes to /eːi̯/ (allows for stød in <træ>, <knæ>)
    # possibly the same thing happens with /o/ with /u/ off-glide (<to>)
    word.sub('ɛː$', 'ɛːi̯', description='Word final /ɛː/ diphthongizes to /ɛːi̯/', uncertain=True)

    # /hj/ > /ç/
    word.sub('hj', 'ç')

    # /jøː/ > /yː/
    word.multisub(
        patterns=[r'j(ˈ)?øː', r'(?<=ç)(ˈ)?øː'],
        repls=[r'\1yː', r'\1yː'],
        description='Monophthongization: /jøː/ > /yː/'
    )

    # /ɑ/ fronted to /a/ except before velars, and /r, m, ŋ/
    word.sub(fr'(?<!r)ɑ(?![{velar}rmŋ])', 'a', description='/ɑ/ fronted to /a/')

    word.sub('θ', 't') # c. 1300s

    # Borrowings from Middle Low German
    word = word.loan_from(
        etyma=[
            "ɸˈelθuz", # FIELD
            "ɸrˈijɑz", # FREE
            "plˈɑntu", # PLANT
            "plˈixti", # PLIGHT
            "plˈuːmɑː", # PLUM
            "sˈɑi̯pɔ̃ː", # SOAP
            "sprˈɑːku", # SPEECH
        ],
        # Final devoiced obstruents of MGD reanalyzed as underlyingly voiceless,
        # since Danish did not have final obstruent devoicing 
        patterns=['b̥', 'd̥', 'ɡ̊'],
        repls=['p', 't', 'k'],
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    # Most unstressed vowels reduced to schwa, 11th to 14th centuries,
    word.sub(rf'(?<!ˈ)[{VOWELS}]ː?(?!̯)', r'ə', description='Unstressed vowels reduced to schwa')

    # Danish lenition/occlusive weakening, c. 1375
    # /p, t, k/ following long stressed vowels become voiced
    # /ɣ/ becomes a glide, either /j/ or /w/ depending on preceding vowel
    word.multisub(
        patterns=[rf'([aeiøœɪʏɛæ]ː([{VOWELS}]̯)?)ɣ(?=$|[{SONORANTS}l])',
                  rf'([ɑɒɐɔouʌʊy]ː([{VOWELS}]̯)?)ɣ(?=$|[{SONORANTS}l])',
                  rf'([{VOWELS}]ː([{VOWELS}]̯)?)p(?=$|[{SONORANTS}l])',
                  rf'([{VOWELS}]ː([{VOWELS}]̯)?)t(?=$|[{SONORANTS}l])',
                  rf'([{VOWELS}]ː([{VOWELS}]̯)?)k(?=$|[{SONORANTS}l])',
                  rf'([{VOWELS}]ː([{VOWELS}]̯)?)ʦ',
                  ],
        repls=[r'\1j', r'\1w', r'\1b', r'\1d', r'\1ɣ', r'\1ʣ'],
        exception=['wj'],
        description='Danish lenition: /p, t, k, ʦ, ɣ/ following long stressed vowels > /b, d, ɣ, ʣ, j~w/'
    )
    # /ç/ > /j/
    word.sub('ç', 'j')
    # /v/ weakens to /ʋ/ in all positions
    word.sub('v', 'ʋ', description='/v/ weakens to /ʋ/')

    if not word.in_region(WestScandinavia):
        # Postvocalic single /ʋ, d, ɡ~ɣ/ lenited to /w, ð, j~w/
        word.multisub(
            patterns=[rf'([{VOWELS}][ː̯̃ˀ]?)ʋ(?!v)',
                    rf'([{VOWELS}][ː̯̃ˀ]?)d(?!d)',
                    rf'([aeiøœɪyʏɛæ][ː̯̃ˀ]?l?)ɣ(?!ɣ)',
                    rf'([ɑɒɐɔouʌʊ][ː̯̃ˀ]?[lr]?)ɣ(?!ɣ)'],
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

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    if VERB_TAG in word.pos:
        word.sub(rf'(?<=[{CONSONANTS}])j([ɑæaə])$', r'\1', description='Verbal infinitive /-Cjə/ simplifies to /-Cə/')

    # Dano-Norwegian
    if word.in_region(WestScandinavia):
        word.set_stage("Dano-Norwegian")

        # Norwegian pronunciation reinstated
        # /a/ > /ɑ/
        word.sub('a', 'ɑ')

        # Danish lenition undone
        # TODO should add word.undo() for reversing a sound change
        word.if_inhistory(
            stage=old_danish,
            hist_patterns=[rf"ˈ[{VOWELS}]+ː[ptkʦɣ]"],
            patterns=[
                rf"(ˈ[{VOWELS}]+ː)b",
                rf"(ˈ[{VOWELS}]+ː)d",
                rf"(ˈ[{VOWELS}]+ː)[ɡɣ]",
                rf"(ˈ[{VOWELS}]+ː)ʣ",
                rf"(ˈ[{VOWELS}]+ː)[jw]",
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
            patterns=['(?<!k)kʰ?j', '(?<!k)k(?=ʰ?ˈ?[iɪeɛyʏøœ])'],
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
            rf'(ˈ[{VOWELS}])ː?([{CONSONANTS}])(?!\2)([{CONSONANTS}])',
            rf'(ˈ[{VOWELS}])ː([{CONSONANTS}])(?!ˀ)',
            rf'(ˈ[{VOWELS}])ː([{VOWELS}]̯)',
            rf'(ˈ[{VOWELS}][ː̯]?)([mnŋlrʁjwvʋðzɣ][̞ˠ]*)([{CONSONANTS}])',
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
        exception=['[sʦʣpbtdkɡ]ˀ', rf'ˀs(?=[{CONSONANTS}])', rf'ˀ[ʦʣ]'],
        description='Heavy stressed syllables develop stød'
    )
    # Long final vowels also develop stød
    word.sub(rf'(ˈ[{VOWELS}])ː$', r'\1ˀ', description='Long final vowels develop stød')

    # Loss of any voiced plosives or fricatives in post-stød complex coda
    word.sub_syl(rf'(?<=[{CONSONANTS}]ˀ)[bdɡfvðszɣ]̞?ˠ?', r'', syl_type='ALL', description='Loss of voiced plosives or fricatives in post-stød complex coda')

    # /ə/ inserted between obstruent and final sonorant
    word.sub(fr'(?<=[{OBSTRUENTS}])([{nasals.union(liquids)}])$', r'ə\1', description='Schwa inserted between obstruent and final sonorant')

    # /ow/ > /u/ before a consonant
    word.sub(fr'ow(?=ˀ?[{CONSONANTS}])', 'u', description='/ow/ > /u/ before a consonant')

    # Loss of gemination
    word.sub(fr'([{CONSONANTS}])(ˀ)?\1', r'\1\2', description='Loss of gemination')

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
    
    # /tj~dj/ > /ʨ/
    word.sub('[td]̥?j', 'ʨ', description='/tj~dj/ > /ʨ/')

    # /r/ > /ʁ/ (mid-18th century)
    word.sub('r', 'ʁ', description='skarre-R: /r/ > /ʁ/')
    # Postvocalic /ʁ/ is vocalized to /ɐ̯/
    word.multisub(
        patterns=['əʁ', rf'([{VOWELS}][ː̯ˀ]?)ʁ'],
        repls=['ɐ', r'\1ɐ'],
        description='Postvocalic /ʁ/ is vocalized to /ɐ/')

    # Vowel changes (when?)
    word.sub(r'ɔ(?=[jlmn])', r'ʌ', description='/ɔ/ > /ʌ/ before /j, l/ and nasals')
    word.multisub(
        patterns=['(?![ɐʁr])ɛ(?![ːɐʁr])', 'i(?![ː̯ˀɐ])', 'y(?![ː̯ˀɐ])', 'ɔɐˀ|ɔˀɐ'],
        repls=['e', 'e', 'ø', 'ɒˀ'],
        description='Danish vowel reduction'
    )
    word.multisub(
        patterns=[r'[ɛe]([ːˀ]*)?j', r'[øœɔ](ˀ)?([ː]*)?j'],
        repls=[r'ɑ\1j', r'ʌ\1j'],
        description='Mid vowels lowered before /j/: /ɛj, ɔj~œj~øj/ > /ɑj, ʌj/')

    # Long vowels shorten if followed by two obstruents
    word.sub(rf'ː(?=[{OBSTRUENTS}][{OBSTRUENTS}l]|[ŋɲ][{CONSONANTS}])', '', description='Long vowels shorten if followed by two consonants')

    # Cluster reduction
    word.multisub(
        patterns=[fr'([{fricatives}][{nasals}])([{plosives}][̥̊]?)',
                  fr'[ʦʣ]̥?(?=[{CONSONANTS}])',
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


def toOldSwedish(word, **kwargs):
    word.set_stage('Old Swedish') # c. 1225-1525

    # /jøː/ > /yː/
    word.sub(r'j(ˈ)?øː', r'j\1ʉː', description='/jøː/ > /jʉː/')

    # /θ/ > /t
    word.sub('θ', 't')

    # Old Swedish palatalization before /j/
    # Velars also palatalized before front vowels
    patterns = [
        r't(ʰ)?j',
        'ɡj', 'ɡ(?=ˈ?[æɛeiɪøœyʏ])',
    ]
    repls = [r't\1ʲ',
             'ɡʲ', 'ɡʲ',
             r'k\1ʲ', r'k\1ʲ',
    ]
    if word.in_region(Dalarna):
        # Elfdalian: less restricted palatalization than in standard Swedish
        patterns.extend([
            r'k(ʰ)?j', r'k(ʰ)?(?=ˈ?[æɛeiɪøœyʏ])',
        ])
    else:
        # Standard Swedish
        patterns.extend([
            r'(?<!k)k(ʰ)?j(?=ˈ)', r'(?<!k)k(ʰ)?(?=ˈ?[æɛeiɪøœyʏ])',
        ])
    word.multisub(
        patterns=patterns,
        repls=repls,
        description='Palatalization: /tj, kj, ɡj/ > /tʲ, kʲ, ɡʲ/'
    )

   # Palatal strengthening/spirantization
    word.multisub(
       patterns=['kkʲ', '[tk]ʰ?ʲ', 'ɡʲ', 'hj'],
       repls=['ʨʨ', 'ʨ', 'ʥ', 'ç'],
       description='Palatal spirantization: /tʲ~kʲ, ɡʲ, hj/ > /ʨ, ʥ, ç/'
    )
    
    # /ðj/ > /j/
    word.sub('ðj', 'j')

    # /nð, lð/ > /nn, ll/
    word.sub(r'([nl])ð', r'\1\1', description='/nð, lð/ > /nn, ll/')
    # /rð/ > /rd/
    word.sub('rð', 'rd')

    # Borrowings from Middle Low German
    word = word.loan_from(
        etyma=[
            "ɸˈelθuz", # FIELD
            "ɸrˈijɑz", # FREE
            "plˈɑntu", # PLANT
            "plˈixti", # PLIGHT
            "plˈuːmɑː", # PLUM
            "sprˈɑːku", # SPEECH
        ],
        # Final devoiced obstruents of MGD reanalyzed as underlyingly voiceless,
        # since Swedish did not have final obstruent devoicing 
        patterns=['b̥', 'd̥', 'ɡ̊'],
        repls=['p', 't', 'k'],
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    return word


def toModernSwedish(word, **kwargs):
    word.set_stage('Modern Swedish')

    if VERB_TAG in word.pos:
        word.sub(rf'(?<=[{CONSONANTS}])jɑ$', 'ɑ', description='Verbal infinitive /-Cjɑ/ simplifies to /-Cɑ/')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # /ç/ merged with /j/
    word.sub('ç', 'j', description='/ç/ merged with /j/')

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

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Long vowels shorten if followed by two obstruents
    word.sub(rf'ː(?=[{OBSTRUENTS}][{OBSTRUENTS}l]|[ŋɲ][{CONSONANTS}])', '', description='Long vowels shorten if followed by two consonants')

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
    word.sub(fr'(ˈ[{VOWELS}])([{CONSONANTS}])(?![{CONSONANTS}])', r'\1\2\2', description='Single consonants become geminated in stressed syllables after short vowels')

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


def toElfdalian(word, **kwargs):
    word.set_stage('Elfdalian')

    # /ç/ merged with /j/
    word.sub('ç', 'j', description='/ç/ merged with /j/')
    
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
    word.sub(rf'y(?![ː̯]|.̯)', 'ʏ', description='Short /y/ > /ʏ/')
    
    return word



OldEastNorse = Lect(
    name = "Old East Norse",
    ancestor = ProtoNorse,
    innovations = [toOldNorse, toLateOldNorse],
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
    innovations = [toElfdalian],
    regions = [Dalarna]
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
