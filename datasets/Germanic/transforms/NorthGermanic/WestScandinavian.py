import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.initPhoneData import liquids, nasals
from histphon.reconstruction import Lect
from histphon.constants import vowels, consonants, sonorants
from datasets.Germanic.transforms.NorthGermanic.NorthGermanic import ProtoNorse, toOldNorse, ContinentalScandinavian
from datasets.Germanic.transforms.regions import ContinentalScandinavia, InsularScandinavia, WestScandinavia, EastScandinavia


def InsularScandinavian(word, pos='', **kwargs):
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

def toFaroese(word, pos='', **kwargs):
    word = InsularScandinavian(word, pos, **kwargs)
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

    # Stressed /ɑː/ > /ɔ̯aː/ (originally long /ɑː/ in Old Norse)
    word.sub('ˈɑː', 'ˈɔ̯aː', description='Stressed /ɑː/ > /ɔ̯aː/')

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯ʰ])', r'\1ː',
                 syl_type='OPEN',
                 g_open=True,
                 use_context=True,
                 illegal_onset=['t͡l', 't͡l̥', 'lj'],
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

    # Unstressed vowels shortened
    word.sub(rf'(?<![ˈ̯])([{vowels}])ː', r'\1', description='Unstressed vowels shortened')

    # Long vowels diphthongize: /ɔː, ɑː/ > /ɔːu̯, ɛːa̯/
    word.multisub(
        patterns=['[ɔo]ː', 'ɑː', 'iː', 'uː'],
        repls=['ɔːu̯', 'ɛːa̯', 'ʊ̯iː', 'ʉːu̯'],
        description='Long vowels diphthongize: /ɔː, ɑː, iː, uː/ > /ɔːu̯, ɛːa̯, ʊ̯iː, ʉːu̯/'
    )
    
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

def toIcelandic(word, pos='', **kwargs):
    word = InsularScandinavian(word, pos, **kwargs)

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
                 illegal_onset=['t͡l', 't͡l̥', 'lj'],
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


def toOldNorwegian(word, pos='', **kwargs):
    word = ContinentalScandinavian(word, pos, **kwargs)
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
    word.sub('^lj', 'ʎ', description='/lj/ > /ʎ/')
    word.sub('ʎ', 'j')

    # TODO In Norwegian a kind of vocalic harmony developed, in which a syllable after a stressed syllable with a high vowel ([i], [u]) exhibited only a high vowel (systir 'sister', cf. Icelandic systir), while a syllable after a stressed syllable with a mid vowel ([e], [o]) showed only a mid vowel (broþer "brother", cf. Icelandic bróðir). Such innovation was only accepted in eastern Norwegian and in Swedish (Mod. Norwegian, Swedish bro[de]r), while in Icelandic there is no trace of it.

    # Monophthongization: /ɑu̯, øy̯/ > /øː/ (but seemingly not before velars or nasals: <eik>, <stein>, <røyk>)
    # word.sub(rf'(ɑː?u̯|øː?y̯)(?![{velar+nasals}])', 'øː', description='Monophthongization: /ɑu̯, øy̯/ > /øː/')
    # word.sub('ɛi̯(?![{velar+nasals}])', 'eː', description='Monophthongization: /ɛi̯/ > /eː/')
    return word


def toModernNorwegian(word, pos='', **kwargs):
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

    if word.in_region(EastScandinavia):  # Bokmål / East Norwegian
        # /r/ merges with following alveolar consonant as a retroflex (shared with Swedish)
        word.multisub(
            patterns=['[rɾ]d', '[rɾ]t', '[rɾ]s', '[rɾ]n'],
            repls=['ɖ', 'ʈ', 'ʂ', 'ɳ'],
            description='/r/ merges with following alveolar consonant as a retroflex: /rd, rt, rs, rn/ > /ɖ, ʈ, ʂ, ɳ/'
        )

        # /ɡ/ > /j/ following /i, e, ɛ/
        word.sub(r'([ieɛøœ]ː?)ɡ(?!ɡ)', r'\1j', description='/ɡ/ > /j/ following front vowels')

    # Stressed vowels lengthen in open syllables
    word.sub_syl(fr'(ˈ[{vowels}])$', r'\1ː', syl_type='OPEN', illegal_onset=['lj'], description='Vowels lengthen in open syllables')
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


OldWestNorse = Lect(
    name = "Old West Norse",
    ancestor = ProtoNorse,
    innovations = [toOldNorse],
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
