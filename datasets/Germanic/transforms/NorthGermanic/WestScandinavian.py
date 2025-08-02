import os
import re
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import (
    ProtoNorse, toLateOldNorse, toOldNorse)
from datasets.Germanic.transforms.regions import (ContinentalScandinavia,
                                                  EastScandinavia,
                                                  InsularScandinavia,
                                                  WestScandinavia)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, MASCULINE_TAG,
                                NOUN_TAG, OBSTRUENTS, PLURAL_TAG, SONORANTS,
                                VOWELS)
from histphon.reconstruction import Lect
from phonUtils.initPhoneData import liquids, nasals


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

    # Paradigm leveling: <-ur> suffix generalized to all masculine nouns
    if NOUN_TAG in word.pos and MASCULINE_TAG in word.morph and PLURAL_TAG not in word.morph:
        word.if_inhistory(
            hist_patterns=['z$'],
            patterns=[rf'([{CONSONANTS}])$'],
            repls=[r'\1ur'],
            exception=['urur$'],
            description='Paradigm leveling: <-ur> suffix generalized to all masculine nouns')
    elif ADJECTIVE_TAG in word.pos:
        word.sub('(?<!ur̥)$', 'ur', description='Paradigm leveling: <-ur> suffix added to all adjectives')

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
                 g_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥', 'lj'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{VOWELS}]̯)?([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Lengthened /ɑː/ > /ɛːa̯/
    word.sub('ɑː', 'ɛːa̯', description='Lengthened /ɑː/ > /ɛːa̯/')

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
        patterns=[rf'(ˈ[{VOWELS}])ː?([{SONORANTS}]̯?)?ð', rf'((?<!ˈ)[{VOWELS}]ː?)([{SONORANTS}]̯?)?ð', 'ð'],
        repls=[r'\1ː\2', r'\1\2', 'w'],
        syl_type='ALL',
        description='/ð/ > /w~j/ or deleted'
    )
    word.sub(r'(i[ː̯]?)wj*', r'\1j', description='/ð/ > /w~j/ or deleted')
    # /ɣ/ > /w/
    word.sub('ɣ', 'w', description='/ɣ/ > /w/')
    
    # /θ/ merged with /t/
    word.sub('θ', 't', description='/θ/ merged with /t/')

    # /tj/ > /ʧ/
    word.sub(r't(ʰ)?j', r'ʧ\1', description='/tj/ > /ʧ/')

    # Unstressed vowels shortened
    word.sub(rf'(?<![ˈ̯])([{VOWELS}])ː', r'\1', description='Unstressed vowels shortened')
    
    # /ɛ(ː)i̯/ > /a(ː)i̯/
    word.sub(r'ɛ(ː)?i̯', r'a\1i̯', description='/ɛi̯/ > /ai̯/')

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
        patterns=['i(?![ː̯])', 'u(?![ː̯])', 'o(?![ː̯])', 'e(?![ː̯])', 'ɑ(?![ː̯])'],
        repls=['ɪ', 'ʏ', 'ɔ', 'ɛ', 'a'],
        description='Short /i, u, o, e, ɑ/ > /ɪ, ʏ, ɔ, ɛ, a/'
    )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯ʰ])', r'\1ː',
                 syl_type='OPEN',
                 g_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥', 'lj'],
                 description='Short vowels in stressed open syllables become long')

    # Vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{VOWELS}]̯)?([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2\3', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # /ɑː, oː, eː, øː/ diphthongize to /ɑːu̯, oːu̯, jɛː, aːi̯/
    word.multisub(
        patterns=['ɑː', 'oː', r'(ˈ)?[ɛe]ː(?!i̯)', 'øː', r'([ɟcj])j'],
        repls=['ɑːu̯', 'oːu̯', r'j\1ɛː', 'aːi̯', r'\1'],
        description='/ɑː, oː, ɛː, øː/ diphthongize to /ɑːu̯, oːu̯, jɛː, aːi̯/'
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
        patterns=['b', 'd', 'ɟ', 'ɡ'],
        repls=['b̥', 'd̥', 'ɟ̊', 'ɡ̊'],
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


def toOldNorwegian(word, **kwargs):
    word.set_stage('Old Norwegian')

    # /w/ (from /hw/) merged with /v/
    word.sub('w', 'v', description='/w/ merged with /v/')

    # Voiceless sonorants merged with voiced equivalents
    word.sub(r'([mnŋɲlr])̥(?!$)', r'\1', description='Voiceless sonorants merged with voiced equivalents')
    word.end_rule('sonorant devoicing')

    # /ɑː/ > /ɔː/ (c. 1200)
    word.sub('ɑː', 'ɔː')

    # Unstressed vowels reduce to /ə/
    # word.sub(rf'(?<![ˈː{vowels}])[{vowels}]', 'ə', description='Unstressed vowels reduce to /ə/')

    # /lj/ > /ʎ/ > /j/
    word.sub('^lj', 'ʎ', description='/lj/ > /ʎ/')
    word.sub('ʎ', 'j')

    # TODO In Norwegian a kind of vocalic harmony developed, in which a syllable after a stressed syllable with a high vowel ([i], [u]) exhibited only a high vowel (systir 'sister', cf. Icelandic systir), while a syllable after a stressed syllable with a mid vowel ([e], [o]) showed only a mid vowel (broþer "brother", cf. Icelandic bróðir). Such innovation was only accepted in eastern Norwegian and in Swedish (Mod. Norwegian, Swedish bro[de]r), while in Icelandic there is no trace of it.

    # Monophthongization: /ɑu̯, øy̯/ > /øː/ (but seemingly not before velars or nasals: <eik>, <stein>, <røyk>)
    # word.sub(rf'(ɑː?u̯|øː?y̯)(?![{velar+nasals}])', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
    # word.sub('ɛi̯(?![{velar+nasals}])', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')

    word.set_stage("Middle Norwegian")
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

    return word


def toModernNorwegian(word, **kwargs):
    word.set_stage('Modern Norwegian')

    # Loss of inflectional /ʀ/
    # word.if_inhistory(
    #     hist_patterns=[rf'([^rj{vowels}](i?j)?[{vowels}]?)(z|(?<=[pfθtθkx])s)$'],
    #     stage='Proto-Norse',
    #     patterns=[r'r$'],
    #     repls=[''],
    #     match=True,
    #     description='Loss of inflectional /r/')
    word.sub('[rʀ]̥$', '', description='Loss of inflectional /ʀ/')

    # Loss of postvocalic word-final dental fricatives
    word.sub('(?<![nlr])[θð]$', '', description='Loss of postvocalic word-final dental fricatives')
    # Elsewhere dental and velar fricatives become stops /θ, ð, x, ɣ/ > /t, d, k, ɡ/
    word.multisub(
        patterns=['θ', 'ð', 'x', 'ɣ'],
        repls=['t', 'd', 'k', 'ɡ'],
        description='Dental and velar fricatives become stops /θ, ð, x, ɣ/ > /t, d, k, ɡ/'
    )

    # /sc, c/ > /ʃ, ɕ/
    word.sub('sc', 'ʃ')
    word.sub('ʰ?cʰ?', 'ç', description='/c > ç/')
    # /tj, kj/ > /ç~ɕ/
    word.multisub(
        patterns=['(?<![tk])[tk]ʰ?j', 'ʰç'],
        repls=['ç', 'ç'],
        description='/tj, kj/ > /ç~ɕ/'
    )
    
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

    if word.in_region(EastScandinavia):  # Bokmål / East Norwegian
        # /r/ merges with following alveolar consonant as a retroflex (shared with Swedish)
        word.multisub(
            patterns=['[rɾ]d', '[rɾ]t', '[rɾ]s', '[rɾ]n'],
            repls=['ɖ', 'ʈ', 'ʂ', 'ɳ'],
            description='/r/ merges with following alveolar consonant as a retroflex: /rd, rt, rs, rn/ > /ɖ, ʈ, ʂ, ɳ/'
        )

        # /ɡ/ > /j/ following /i, e, ɛ/
        word.sub(r'([ieɛøœ]ː?)ɡ(?!ɡ)', r'\1j', description='/ɡ/ > /j/ following front vowels')    
        # /ɡ/ > /ɟ/ before front vowels and /j/
        word.multisub(
            patterns=[r'ɡ(?=ˈ?[ieɛøœyʏɪ])', 'ɡj'], 
            repls=[r'ɟ', 'ɟ'],
            description='/ɡ/ > /ɟ/ before front vowels and /j/'
        )
    
    # /ɟ/ > /j/ (intermediate stages?)
    word.sub('ɟ', 'j')
    
    # /ŋj/ > /ɲj/
    word.sub('ŋj', 'ɲj')

    # Stressed vowels lengthen in open syllables
    word.sub_syl(fr'(ˈ[{VOWELS}])$', r'\1ː', syl_type='OPEN', illegal_onset=['lj'], description='Vowels lengthen in open syllables')
    # Stressed vowels lengthen if followed by only a single consonant
    word.sub(rf'(ˈ[{VOWELS}])([{CONSONANTS}])(?=$|[{VOWELS}])', r'\1ː\2', description='Lengthening of stressed short vowels in closed syllables with a single consonant coda')

    # Long vowels shorten if followed by two obstruents
    word.sub(rf'ː(?=[{OBSTRUENTS}][{OBSTRUENTS}l]|[ŋɲ][{CONSONANTS}])', '', description='Long vowels shorten if followed by two consonants')

    # /ɛi̯/ > /æɪ̯/
    word.sub('[ɛe]ː?(i̯|j)', 'æɪ̯', description='/ɛi̯~ei̯/ > /æɪ̯/')
    # /ɛː/ > /æː/
    word.sub('ɛː', 'æː')

    # /ɑu̯/ > /æʉ̯/
    word.sub('ɑu̯', 'æʉ̯')
    # /øy̯/ > /œʏ̯/
    word.sub('øy̯', 'œʏ̯')

    # (long and short) /u/ > /ʉ/
    word.sub('u', 'ʉ', description='/u/ > /ʉ/')

    # Long /oː/ > /uː/
    word.sub('oː', 'uː')
    # Short /o/ > /ɔ/
    # (in some cases to /ʊ/, unclear where exactly and whether this is dialect dependent and/or lexically specified)
    word.sub('o', 'ɔ', description='Short /o/ > /ɔ/')
     # Long /ɔː/ > /oː/
    word.sub('ɔː', 'oː', description='/ɔː/ > /o/')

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


OldWestNorse = Lect(
    name = "Old West Norse",
    ancestor = ProtoNorse,
    innovations = [toOldNorse],
    regions = [WestScandinavia]
)

OldNorwegian = Lect(
    name = "Old Norwegian",
    ancestor = OldWestNorse,
    innovations = [toLateOldNorse, toOldNorwegian],
    regions = [ContinentalScandinavia],
)

Nynorsk = Lect(
    name = "Nynorsk",
    ancestor = OldNorwegian,
    innovations = [toModernNorwegian],
)

Faroese = Lect(
    name = "Faroese",
    ancestor = OldWestNorse,
    innovations = [toLateOldNorse, toFaroese],
    regions = [InsularScandinavia]
)

Icelandic = Lect(
    name = "Icelandic",
    ancestor = OldWestNorse,
    innovations = [toLateOldNorse, toIcelandic],
    regions = [InsularScandinavia]
)
