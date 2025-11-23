import re

from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import (
    OldWestNorse, toLateOldNorse)
from datasets.Germanic.transforms.regions import (EastScandinavia,
                                                  FaroeIslands,
                                                  InsularScandinavia, Norway,
                                                  WestScandinavia)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FEMININE_TAG,
                                LIQUIDS, MASCULINE_TAG, NASALS, NOUN_TAG,
                                NUMERAL_TAG, OBSTRUENTS, PLURAL_TAG,
                                PRONOUN_TAG, SONORANTS, VERB_TAG, VOWELS)
from histphon.reconstruction import Lect


def toFaroese(word, **kwargs):
    word.set_stage('Faroese')

    # Borrowings from Middle Low German
    from datasets.Germanic.transforms.Ingvaeonic.LowGerman import MiddleLowGerman
    word = word.loan_from(
        etyma=[
            "ɸrˈijɑz", # FREE
            "sprˈɑːku", # SPEECH
        ],
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    # Voiceless sonorants merged with voiced equivalents
    word.sub(r'(?<!͡)([mnŋɲlr])̥(?!$)', r'\1', description='Voiceless sonorants merged with voiced equivalents')
    word.end_rule('sonorant devoicing')

    # Paradigm leveling: <-ur> suffix generalized to all masculine nouns
    if word.is_pos(NOUN_TAG) and word.is_morph(MASCULINE_TAG) and not word.is_morph(PLURAL_TAG):
        word.if_inhistory(
            hist_patterns=['z$'],
            patterns=[rf'([{CONSONANTS}])$'],
            repls=[r'\1ur'],
            exception=['urur$'],
            description='Paradigm leveling: <-ur> suffix generalized to all masculine nouns')
    elif word.is_pos(ADJECTIVE_TAG):
        word.sub('(?<!ur)$', 'ur', description='Paradigm leveling: <-ur> suffix added to all adjectives')

    # Stressed /ɑː/ > /ɔ̯aː/ (originally long /ɑː/ in Old Norse)
    word.sub('ˈɑː', 'ˈɔ̯aː', description='Stressed /ɑː/ > /ɔ̯aː/')

    # Long vowels diphthongize: /ɔː, ɑː/ > /ɔːu̯, ɛːa̯/
    word.multisub(
        patterns=['[ɔo]ː', 'eː', 'iː', 'uː'],
        repls=['ɔːu̯', 'ɛːa̯', 'ʊ̯iː', 'ʉːu̯'],
        description='Long vowels diphthongize: /ɔː, eː, iː, uː/ > /ɔːu̯, ɛːa̯, ʊ̯iː, ʉːu̯/'
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯ʰ])', r'\1ː',
                 syl_type='OPEN',
                 coda_glide_as_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥', 'lj', '[ɣɡð][̥̊]*[mn]'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{VOWELS}]̯)?([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Lengthened /ɑː/ > /ɛːa̯/
    word.sub('ɑː(?!.̯)', 'ɛːa̯', description='Lengthened /ɑː/ > /ɛːa̯/')

    # Voiceless stops preaspirated following non-high long vowels
    word.sub(fr'([^iuy][ː̯])([ptk])(?!͡)', r'\1ʰ\2', description='Voiceless stops preaspirated following non-high long vowels')

    # Palatal spirantization: /c, ɟ, sc/ > /ʧ, ʤ, ʃ/
    word.multisub(
        patterns=['c', 'ɟ', 's[cʧj]'],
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
    
    # /θ/ merged with /t/
    word.sub('θ', 't', description='/θ/ merged with /t/')

    # /tj/ > /ʧ/
    word.sub(r't(ʰ)?j', r'ʧ\1', description='/tj/ > /ʧ/')

    # Unstressed vowels shortened
    word.sub(rf'(?<![ˈ̯])([{VOWELS}])ː', r'\1', description='Unstressed vowels shortened')
    
    # /ɛ(ː)i̯/ > /a(ː)i̯/
    word.sub(r'ɛ(ː)?i̯', r'a\1i̯', description='/ɛi̯/ > /ai̯/')
    # /ø(ː)y̯/ > /ɔ(ː)i̯/
    word.sub(r'ø(ː)?y̯', r'ɔ\1i̯', description='/ø(ː)y̯/ > /ɔ(ː)i̯/')
    # /ɑːu̯/ > /ɛːi̯/
    word.sub('ɑːu̯', 'ɛːi̯')

    # /ð/ in coda deletes and compensatorily lengthens a preceding stressed vowel
    # /ð/ > /w/ elsewhere
    word.multisub(
        patterns=[rf'(ˈ[{VOWELS}])ː?([{SONORANTS}]̯?)?ð', rf'((?<!ˈ)[{VOWELS}]ː?)([{SONORANTS}]̯?)?ð', 'ð'],
        repls=[r'\1ː\2', r'\1\2', 'w'],
        syl_type='ALL',
        description='/ð/ > /w~j/ or deleted'
    )
    word.sub(r'(i[ː̯]?)wj*', r'\1j', description='/ð/ > /w~j/ or deleted')
    # /ɣ/ > /j~w/
    word.sub(r'(i[ː̯]?)ɣ', r'\1j', description='/ɣ/ > /j/ after front vowels')
    word.sub('ɣ', 'w', description='/ɣ/ > /w/')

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

def toIcelandic(word, **kwargs):

    # OLD ICELANDIC
    word.set_stage('Old Icelandic')

    # /kn/ > /hn/
    word.sub('^kʰ?n', 'hn', description='Initial /kn/ > /hn/')

    # /ll/ > /t͡l̥/
    word.sub('ll', 't͡l̥')
    # /sl/ > /stl/
    word.sub('sl', 'st͡l̥')
    # /sn/ > /st͡n̥/
    word.sub('sn', 'st͡n̥')
    
    # /ø(ː)y̯/ > /ɛ(ː)i̯/
    word.sub(r'ø(ː)?y̯', r'ɛ\1i̯', description='/ø(ː)y̯/ > /ɛ(ː)i̯/')

    # Short /ɔ/ > /œ/
    word.sub('ɔ(?!ː|.̯)', 'œ', description='Short /ɔ/ > /œ/')
    # /ɔu̯/ > /œy̯/
    word.sub(r'ɔ(ː)?u̯', r'œ\1y̯', description='/ɔu̯/ > /œy̯/')

    # MODERN ICELANDIC
    word.set_stage('Modern Icelandic')

    # /ɑu̯~ɒu̯/ > /œy̯/
    word.sub(r'[aɑɒ](ː)?u̯', r'œ\1y̯', description='/ɑu̯~ɒu̯/ > /œy̯/')

    # Short /i, u, o, ɑ/ > /ɪ, ʏ, ɔ, a/
    word.multisub(
        patterns=['i(?![ː̯])', 'u(?![ː̯ŋ])', 'o(?![ː̯])', 'e(?![ː̯])', 'ɑ(?![ː̯])', 'ø(?![ː̯])'],
        repls=['ɪ', 'ʏ', 'ɔ', 'ɛ', 'a', 'œ'],
        description='Short /i, u, o, ø, e, ɑ/ > /ɪ, ʏ, ɔ, œ, ɛ, a/'
    )

    # /ɑː, oː, eː, øː/ diphthongize to /ɑːu̯, oːu̯, jɛː, aːi̯/
    word.multisub(
        patterns=['ɑː', 'oː', '(?<!^)ɛː(?!i̯)', r'(ˈ)?[ɛe]ː(?!i̯)', 'øː', r'([ɟcj])j'],
        repls=['ɑːu̯', 'oːu̯', 'aːi̯', r'j\1ɛː', 'aːi̯', r'\1'],
        description='/ɑː, oː, ɛː, eː, øː/ diphthongize to /ɑːu̯, oːu̯, aːi̯, jɛː, aːi̯/'
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯ʰ])', r'\1ː',
                 syl_type='OPEN',
                 coda_glide_as_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥', 'lj', '[ɣɡð][̥̊]*[mn]'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{VOWELS}]̯)?([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Initial /ɛː/ > /jɛː/
    word.sub(r'^(ˈ?)ɛː(?!i̯)', r'j\1ɛː', description='Initial /ɛː/ > /jɛː/')

    # /hj/ > /ç/ (when?)
    word.sub('hj', 'ç')

    # Long vowels and diphthongs shorten if followed by two obstruents (also preaspirated stop, which is underlyingly geminate)
    word.sub(rf'ː(?=(.̯)?[{OBSTRUENTS}ʰ][{OBSTRUENTS}͡]|(.̯)?[ŋɲl][{CONSONANTS}])', '', description='Long vowels and diphthongs shorten if followed by two obstruents or geminates')
    # Short /ou̯/ > /ɔu̯/
    word.sub('ou̯', 'ɔu̯')

    # Vowel changes before dorsal nasals
    word.multisub(
        patterns=[r'a(ː)?(?=[ŋɲ])', r'e(ː)?(?=[ŋɲ])', r'ɪ(ː)?(?=[ŋɲ])',
                  r'o(ː)?(?=[ŋɲ])', r'u(ː)?(?=[ŋɲ])', r'æ(ː)?(?=[ŋɲ])', r'œ(ː)?(?=[ŋɲ])'],
        repls=[r'ɑ\1u̯', r'e\1i̯', r'i\1', r'o\1u̯', r'u\1', r'a\1i̯', r'œ\1i̯'],
        description='Vowel changes before dorsal nasals: /a, e, ɪ, o, u, æ, œ/ > /ɑu̯, ei̯, i, ou̯, u, ai̯, œi̯/'
    )

    # Voicing distinction lost on stops
    word.multisub(
        patterns=['b', 'd', 'ɟ', 'ɡ'],
        repls=['b̥', 'd̥', 'ɟ̊', 'ɡ̊'],
        description='Voicing distinction lost on stops'
    )
    # /ɣ/ devoices word-finally
    word.set_rule(
        patterns=['ɣ$'],
        repls=['ɣ̊'],
        description='/ɣ/ devoices word-finally'
    )
    
    # /vn/ > /pn/
    word.sub('vn', 'pn')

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
        patterns=[r'([mnɲŋlr])([ptkcs]ʰ?)'],
        repls=[r'\1̥\2'],
        description='Sonorants devoice adjacent to a voiceless plosive or /s/' 
    )

    # /r/ is devoiced word-finally
    word.sub('r$', 'r̥', description='/r/ is devoiced word-finally')

    return word


def toOldNorwegian(word, **kwargs):
    word.set_stage('Old Norwegian')

    # /kw, ɡw/ > /k, ɡ/
    word.sub(r'([kɡ])w', r'\1', description='/kw, ɡw/ > /k, ɡ/')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # /fn~vn/ > /mn/
    word.sub(f'[fv]n', 'mn', description='/fn~vn/ > /mn/')

    # Voiceless sonorants merged with voiced equivalents
    word.sub(r'([mnŋɲlr])̥(?!$)', r'\1', description='Voiceless sonorants merged with voiced equivalents')
    word.end_rule('sonorant devoicing')

    # Unstressed long vowels are shortened
    word.sub(rf'(?<!ˈ)([{VOWELS}])ː', r'\1', description='Unstressed long vowels are shortened')

    # Old Norwegian vowel chain shift
    # /ɑː/ > /ɔː/ (c. 1200)
    word.sub('ɑː', 'ɔː')
    # /ɔu̯/ > /ɑu̯/
    word.sub('ɔu̯', 'ɑu̯')
    # /oː/ > /ʊː/
    word.sub('oː', 'ʊː')
    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː')
    # # /yː/ > /iː/
    # word.sub('yː', 'iː')

    # Short <ǫ> /ɔ/ > /œ/ < (uncertain)
    #word.sub('ɔ(?!ː)', 'œ', description='Short /ɔ/ > /œ/', uncertain=True)

    # Unstressed vowels reduce to /ə/
    # word.sub(rf'(?<![ˈː{vowels}])[{vowels}]', 'ə', description='Unstressed vowels reduce to /ə/')

    # /lj/ > /ʎ/ > /j/
    word.sub('^lj', 'ʎ', description='/lj/ > /ʎ/')
    word.sub('ʎ', 'j')

    # TODO In Norwegian a kind of vocalic harmony developed,
    # in which a syllable after a stressed syllable with a high vowel ([i], [u])
    # exhibited only a high vowel (systir 'sister', cf. Icelandic systir), 
    # while a syllable after a stressed syllable with a mid vowel ([e], [o]) 
    # showed only a mid vowel (broþer "brother", cf. Icelandic bróðir).
    # Such innovation was only accepted in eastern Norwegian and in Swedish (Mod. Norwegian, Swedish bro[de]r),
    # while in Icelandic there is no trace of it.
    
    return word


def toMiddleNorwegian(word, **kwargs):
    word.set_stage("Middle Norwegian")

    # /θ/ > /ð/ in pronouns only
    if PRONOUN_TAG in word.pos:
        word.sub('θ', 'ð', description='/θ/ > /ð/ in pronouns')

    # Unstressed vowels reduced to /e/
    # does not affect /ɑ, u/
    vowels_to_reduce = re.sub('[ɑu]', '', VOWELS)
    word.sub(fr'(?<!ˈ)[{vowels_to_reduce}](?!ː|.?̯)', 'e', description='Unstressed vowels reduced to /e/') 

    # Borrowings from Middle Low German
    from datasets.Germanic.transforms.Ingvaeonic.LowGerman import MiddleLowGerman
    word = word.loan_from(
        etyma=[
            "ɸˈelθuz", # FIELD
            "ɸrˈijɑz", # FREE
        ],
        # Final devoiced obstruents of MGD reanalyzed as underlyingly voiceless,
        # since Norwegian did not have final obstruent devoicing 
        patterns=['b̥', 'd̥', 'ɡ̊'],
        repls=['p', 't', 'k'],
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    # Loss of inflectional /ʀ/
    if word.is_pos(NOUN_TAG, ADJECTIVE_TAG, PRONOUN_TAG, NUMERAL_TAG):
        if word.is_pos(NOUN_TAG) and not word.is_morph(MASCULINE_TAG, PLURAL_TAG, all=False):
            pass
        elif getattr(word, 'final_r_stem', False) is False:
            word.sub(fr'(?<=[{CONSONANTS}ː̯])r$', '', description='Loss of inflectional /r/')

    # Sonorants degeminate in heavy and in unstressed syllables
    word.sub(r'([ː̯])([mnlr])\2(?!̥)', r'\1\2', description='Sonorants degeminate in heavy syllables')
    word.sub(rf'(?<!ˈ)([{VOWELS}])([mnlr])\2(?!̥)', r'\1\2', description='Sonorants degeminate in unstressed syllables')

    # Loss of postvocalic word-final dental fricatives
    word.multisub(
        patterns=[fr'([^nl])[θð](?=$|[{VOWELS}r])', 'əː'],
        repls=[r'\1', 'ə'],
        description='Loss of postvocalic word-final dental fricatives with compensatory lengthening'
    )
    # Elsewhere dental and velar fricatives become stops /θ, ð, x, ɣ/ > /t, d, k, ɡ/
    word.multisub(
        patterns=['θ', 'ð', 'x', 'ɣ'],
        repls=['t', 'd', 'k', 'ɡ'],
        description='Dental and velar fricatives become stops /θ, ð, x, ɣ/ > /t, d, k, ɡ/'
    )
    # Hiatus resultion
    word.sub(fr'(ˈ[{VOWELS}][ː̯]?)(?!ɑ)([{VOWELS}])(?!̯)', r'\1', description='Hiatus resolution')

    # /dj/ > /ʝ/
    word.sub('dj', 'ʝ')
    # /ɟ/ > /ʝ/
    word.sub('ɟ', 'ʝ')

    # COW + SOW: accusative form replaces nominative
    word.add_irregularity(
        etyma=['kˈuːz', 'sˈuːz'],
        patterns=['ˈyːr$', 'cʰ'],
        repls=['ˈuː', 'kʰ'],
        description='Accusative forms <kú, sú> replace nominative <kýr, sýr>'
    )

    # /e/ inserted between obstruent and final sonorant
    word.sub(
        fr'(?<=[ptdkɡfvsʂçɕh])([{NASALS}{LIQUIDS}])̩?$',
        r'e\1',
        exception=['(?<!ŋ)ɡe[nl]'],
        description='/e/ inserted between obstruent and final sonorant'
    )

    # Stressed vowels lengthen in open syllables
    word.sub_syl(fr'(ˈ[{VOWELS}])$', r'\1ː', syl_type='OPEN', illegal_onset=['lj'], description='Vowels lengthen in open syllables')

    return word


def toModernNorwegian(word, **kwargs):
    word.set_stage('Modern Norwegian')

    # /ç/ > /j/
    word.sub('ç', 'j')

    # /sc, c/ > /ʃ, ɕ/
    word.sub('sc', 'ʃ')
    word.sub('ʰ?cʰ?', 'ç', description='/c > ç/')
    # /tj, kj/ > /ç~ɕ/
    word.multisub(
        patterns=['(?<![tk])[tk]ʰ?j', 'ʰç'],
        repls=['ç', 'ç'],
        description='/tj, kj/ > /ç~ɕ/'
    )
    
    # /sɕ, ʃ, sj/ > /ʂ/
    word.sub('s[ɕç]|ʃ|sj', 'ʂ', description='/sç, ʃ, sj/ > /ʂ/')

    # Clusters /ld, rd, nd/ simplify in syllable coda
    word.multisub(
        patterns=[r'([ln])[dʋv]$', r'([rɾ])[dʋv]$', r'(ŋ)ɡ$', r'(m)b$', r'([rɾ])j$'],
        repls=[r'\1\1', r'\1', r'\1\1', r'\1\1', r'\1'],
        syl_type='CLOSED',
        description='Clusters simplify in syllable coda'
    )

    if word.in_region(EastScandinavia):  # Bokmål / East Norwegian
        # /r/ merges with following alveolar consonant as a retroflex (shared with Swedish)
        word.multisub(
            patterns=['[rɾ]d', '[rɾ]t', '[rɾ]s', '[rɾ]n', 'ː([ɖʈʂɳ])'],
            repls=['ɖɖ', 'ʈʈ', 'ʂʂ', 'ɳɳ', 'ː'],
            description='/r/ merges with following alveolar consonant as a retroflex: /rd, rt, rs, rn/ > /ɖ, ʈ, ʂ, ɳ/'
        )

        # # /ɡ/ > /j/ following /i, e, ɛ/
        # word.sub(r'([ieɛøœ]ː?)ɡ(?!ɡ)', r'\1j', description='/ɡ/ > /j/ following front vowels')

        # /ɡ/ > /ɟ/ before front vowels and /j/
        word.multisub(
            patterns=[r'ɡ(?=ˈ?[ieɛøœyʏɪ])', 'ɡj'], 
            repls=[r'ʝ', 'ʝ'],
            description='/ɡ/ > /ʝ/ before front vowels and /j/'
        )

        # Unstressed /e/ > /ə/
        word.set_rule(
            patterns=['(?<!ˈ)e(?![ː̯]|.̯)'], 
            repls=['ə'],
            description='Unstressed /e/ > /ə/'
        )
    
    # Verbal infinitive suffix /-ɑ/ assimilates to preceding long vowel
    if word.is_pos(VERB_TAG):
        word.sub('(?<=[^i])ː[ɑeə]$', 'ː', description='Verbal infinitive suffix assimilates to preceding long vowel')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ', 'ŋŋ', description='/ŋɡ/ simplifies to /ŋ/')

    # Stressed vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Long vowels shorten if followed by two obstruents
    word.sub(rf'ː(?=ʰ?[{OBSTRUENTS}][{OBSTRUENTS}l]|[ŋɲ][{CONSONANTS}]|nn)', '', description='Long vowels shorten if followed by two consonants')

    # /ɛi̯/ > /æɪ̯/
    word.sub('[ɛe]ː?(i̯|j)', 'æɪ̯', description='/ɛi̯~ei̯/ > /æɪ̯/')
    # /ɛː/ > /eː/ and > /æː/ before /r/
    word.sub('[ɛe]ː(?=r)', 'æː', description='/ɛː, eː/ > /æː/ before /r/')
    word.sub('ɛː', 'eː')

    # /ɑu̯/ > /æʉ̯/
    word.sub('ɑu̯', 'æʉ̯')
    # /øy̯/ > /œʏ̯/
    word.sub('øy̯', 'œʏ̯')

    # (long and short) /u/ > /ʉ/
    word.sub('u', 'ʉ', description='/u/ > /ʉ/')

    # /ʊː/ > /uː/
    word.sub('ʊː', 'uː')
    # Short /o/ > /ɔ/
    # (in some cases to /ʊ/, unclear where exactly and whether this is dialect dependent and/or lexically specified)
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')

    # /ju/ > /y/
    word.sub(r'(?<!^)j(ˈ)?u', r'\1y', description='/ju/ > /y/')

    # Short high and mid vowels vowels laxen and/or centralize
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'ø(?![ː̯]|.̯)',
                  rf'(?<=ˈ)e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'œ', 'ɛ'],
        description='Short high and mid vowels laxen and/or centralize'
    )

    # Southwestern Norway: /r/ > /ʁ/
    if word.in_region(WestScandinavia) and not word.in_region(EastScandinavia):
        word.sub('r+', 'ʁ', description='Southwestern Norway: /r/ becomes uvular /ʀ~ʁ/')
    # /r, v/ soften to /ɾ, ʋ/ (unsure when or if correlated)
    word.sub('r+', 'ɾ')
    word.sub('v', 'ʋ')

    # Norwegian spelling reform of 1938
    # brought Bokmål and Nynorsk closer together
    # loaned doublets Nynorsk -> Bokmål
    if word.in_region(EastScandinavia):
        word = word.loan_from(
            etyma=[
                "ˈɑi̯ks", # <eik> OAK
                "bainą", # <bein> BONE / LEG
                "ɣˈɑi̯ts", # <geit> GOAT
                "rˈɑu̯kiz", # <røyk> SMOKE
                "stˈɑi̯nɑz", # <stein> STONE
                "wˈɑi̯kʷɑz", # <veik> WEAK
            ],
            patterns=['ʁ'],
            repls=['ɾ'],
            source=Nynorsk,
            description="Norwegian spelling reform of 1938: doublets Nynorsk -> Bokmål"
        )
    else:
        from datasets.Germanic.transforms.NorthGermanic.EastScandinavian import Bokmal
        word = word.loan_from(
            etyma=[
                "dˈɑu̯θɑliːkɑz", # <dødeleg> DEADLY
                "kˈɑu̯pɔːnɑ̃", # <kjøpa> PURCHASE
            ],
            # patterns=[],
            # repls=[],
            source=Bokmal,
            description="Norwegian spelling reform of 1938: doublets Bokmål -> Nynorsk"
        )
    
    # Nynorsk spelling reform (2012)
    # Feminine nouns ending in /-ɑ/ > /-e/
    # Neuter nouns retain /-ɑ/
    if not word.in_region(EastScandinavia):
        if word.is_pos(NOUN_TAG) and word.is_morph(FEMININE_TAG):
            word.if_inhistory(
                hist_patterns=['ɑ$'],
                patterns=['ɑ$'],
                repls=['e'],
                stage="Middle Norwegian",
                description='Nynorsk reform (2012): Feminine nouns ending in /-ɑ/ > /-e/'
            )

    return word


OldNorwegian = Lect(
    name = "Old Norwegian",
    ancestor = OldWestNorse,
    innovations = [toLateOldNorse, toOldNorwegian],
    regions = [Norway],
)

MiddleNorwegian = Lect(
    name = "Middle Norwegian",
    ancestor = OldNorwegian,
    innovations = [toMiddleNorwegian],
)

Nynorsk = Lect(
    name = "Nynorsk",
    ancestor = MiddleNorwegian,
    innovations = [toModernNorwegian],
)

Faroese = Lect(
    name = "Faroese",
    ancestor = OldWestNorse,
    innovations = [toLateOldNorse, toFaroese],
    regions = [FaroeIslands]
)

Icelandic = Lect(
    name = "Icelandic",
    ancestor = OldWestNorse,
    innovations = [toLateOldNorse, toIcelandic],
    regions = [InsularScandinavia]
)
