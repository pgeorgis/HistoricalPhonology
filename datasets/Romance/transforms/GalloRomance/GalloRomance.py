import re

from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import Alps, Liguria, Italy, Occitania, Savoy
from histphon.constants import (AFFRICATES, CONSONANTS, INFINITIVE_TAG,
                                OBSTRUENTS, PLOSIVES, PLURAL_TAG, VERB_TAG, VOWELS)
from histphon.reconstruction import Lect, Reflex


def GalloRomance(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Gallo-Romance')

    # /eo, ɛo/ > /jo/
    word.sub(r'(ˈ?)[eɛ]o', r'j\1o', description='/eo, ɛo/ > /jo/')

    # Lengthening of vowels in stressed, open syllables
    word.sub_syl(
        rf'ˈ([aeɛioɔu])(?!.̯|ː)',
        r'ˈ\1ː',
        use_context=True,
        syl_type='OPEN',
        illegal_onset=[r'[mn][rl]', 'dz|ts', '[bβ][lʎ]', 'd[rl]', 'ɣr', 'ɡw'],
        coda_glide_as_open=False,
        description='Lengthening of vowels in stressed, open syllables'
    )

    # Diphthongization of /ɛ/ and /ɔ/ in stressed, open syllables
    if not word.in_region(Occitania):
        word.multisub(
            patterns=['(?<!j)ˈɛː?', '(?<![vwβ])ˈɔː?'],
            repls=['i̯ˈe', 'u̯ˈo'],
            syl_type='OPEN',
            illegal_onset=['dz'],
            exception=['ʎj'],
            description='Diphthongization: /ɛ, ɔ/ > /i̯e, u̯o/ in stressed, open syllables'
        )
        
        # /iw/ > /i/ (also not in Occitania)
        word.sub_syl('iw', 'i', description='/iw/ > /i/')

    # Diphthongization of /ɛ/ and /ɔ/ before palatal consonants in closed syllables
    word.sub_syl('ˈɛ(?=[jʃʒʎ])', 'i̯ˈe', syl_type='CLOSED', coda_glide_as_open=False, description='Diphthongization: /ɛ, ɔ/ > /i̯e, u̯o/ before palatal consonants in closed syllables')
    word.sub_syl('ˈɔ(?=[jʃʒʎ])', 'u̯ˈo', syl_type='CLOSED', coda_glide_as_open=False, description='Diphthongization: /ɛ, ɔ/ > /i̯e, u̯o/ before palatal consonants in closed syllables')
    # (lʲ)

    # Several types of consonant cluster simplification
    # Cð > Cj
    # Double sibilants > /ʃ/
    word.multisub(
        patterns=['(?<=[pbtdkɡ])[ðɣ]'], # r'([szʦʣ])ʲ?([szʦʣ]ʲ?)' # ss
        repls=['j'], # r'\1ʲ'
        description='Simplification of consonant clusters'
    )

    # Verbal infinitives lose final -e
    # Oïl-Arpitan: only polysyllabic verbs
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        if word.in_region(Alps, Occitania, Italy):
            word.sub(rf'([{VOWELS}]ː?)re$', r'\1r', description='Verbal infinitives lose final -e')
        else:
            word.sub_nsyl(fr'(?<![{CONSONANTS}ʲ])r[ei]$', 'r', n_syl=2, op='>', description='Polysyllabic verbal infinitives lose final -e')

    # Second lenition: intervocalic /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/
    # Does not occur in Occitan/Catalan and only to a limited extent in Gallo-Italic
    # Rhaeto-Romance is split between Romansch undergoing second lenition and Friulian + Ladin (mostly) not 
    if not word.in_region(Occitania):
        second_lenition_exceptions = [
            r'[rl][jɣðβv][rl]',
            'rð',
        ]
        if word.in_region(Italy): # Gallo-Italic
            second_lenition_exceptions.extend([
                'ɣ',  # Gallo-Italic does not lenite /ɡ/ > /ɣ/
                r'[jɣð]ˈ', # Gallo-Italic does not lenite before tonic syllable
            ])
        if word.in_region(Alps): # Romansch
            second_lenition_exceptions.extend([
                r'[jɣð]ˈ', # Romansch also does not lenite before tonic syllable
                r'ːð', # Romansch seems not to lenite /d/ > /ð/ after long vowels
            ])
        if word.in_region(Alps) and word.in_region(Italy):  # Ladin, Friulian
            second_lenition_exceptions.extend([
                 # Ladin and Friulian lenite only /b/ > /v/
                r'[jɣð]',
                fr'[{VOWELS}rljw̯ː][̯ː]?ˈ?[{VOWELS}jwrl]',
            ])
        word.multisub(
            patterns=[
                # /ð/ > ∅ between vowels, or between a vowel and a glide or liquid
                fr'(?<=[{VOWELS}wː])ð(?=ˈ?[{VOWELS}jwrl])',

                # /ð/ > /j/ following obstruents, and followed by a vowel
                fr'(?<=[^lrnmŋɲjw])ð(?=ˈ?[{VOWELS}])',

                # /ɡ/ > /ɣ/ intervocalically (+ liquids/glides), except before stressed back vowels
                fr'(?<=[{VOWELS}jwrlː])ɡ(?!w?ˈ[aoɔu])',

                # /d/ > /ð/ intervocalically
                fr'(?<=[{VOWELS}wrː])d(?=ˈ?[{VOWELS}jwrl])',

                # /b/ > /v/ intervocalically, except before stressed back vowels
                rf'(?<=[{VOWELS}jw̯ː])b(?![lʎbp])',
            ],
            repls=['', 'j', 'ɣ', 'ð', 'v'],
            exception=second_lenition_exceptions,
            description='Gallo-Romance second lenition: /b, d, ɡ, ð/ > /v, ð, ɣ, j~∅/'
        )

    if not word.is_morph(INFINITIVE_TAG):
        # Loss of final unstressed vowels except /a/
        unstressed_vowel_loss_exceptions = [
            rf'([{OBSTRUENTS}])(?!\1|s)[{OBSTRUENTS}]$',
            rf'[{AFFRICATES}][{AFFRICATES}]$',
            rf'[{PLOSIVES}ðβvn][rlj]$',
            'l[nm]?[nm]$',
            '(dz|ts|ʣʣ)ʲ$',
            '(s[ʦʣ]ʲr)$',
            'mn$',
        ]
        # In Ligurian varieties, final vowels /e, o/ are lost only following /n, l, r/
        if word.in_region(Liguria):
            if not word.is_morph(PLURAL_TAG): # not feminine plurals in -e
                word.sub(
                    r'(?<=[^w̯nrl])([nlr])[eiou]$',
                    r'\1',
                    exception=unstressed_vowel_loss_exceptions,
                    description='Ligurian: final vowels lost after /n, l, r/'
                )
        else:
            word.sub(
                r'(?<!ˈ)[eiou]([st])?$',
                r'\1',
                exception=unstressed_vowel_loss_exceptions,
                description='Loss of final unstressed vowels except /a/'
            )
        # In Ligurian and Franco-Provençal, /e, o/ are retained when an illegal cluster would result from deletion
        # In all other Gallo-Romance, these retained vowels merge to /e/
        if not word.in_region(Savoy, Liguria):
            word.sub(
                r'(?<!ˈ)[eiou]([st])?$',
                r'e\1',
                description='Final unstressed vowels merge as /e/'
            )

    # Hiatus resolution
    word.multisub(
        patterns=['ajˈe', r'ejˈi(ː?)', 'ijˈ[ei]'],
        repls=['ˈa', r'ˈe\1j', 'ˈi'],
        description='Hiatus resolution'
    )

    # Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['mr', 'nr', 'ŋr'],
        repls=['mbr', 'ndr', 'ŋɡr'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    # Fortition of /j/ > /ʝ/ > /ʤ/ word initially
    word.sub('^[jʝ]', 'ʤ', description='Fortition of /j/ > /ʝ/ > /ʤ/ word initially')

    return word


def toGalloRhaetian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Gallo-Rhaetian')

    # Nasal assimilation: /mn/ > /mm/
    word.sub('mn', 'mm', description='Nasal assimilation: /mn/ > /mm/')

    # /j/ > /ç/ word finally after /i/
    # word.sub(r'([ie]ː?)j$', r'\1ç', description='/j/ > /ç/ word finally after /i/')

    # Voiced obstruents devoice word-finally
    word.set_rule(
        patterns=['b+$', 'd+$', 'ɡ+$', 'v+$', 'ð+$', 'z+$', 'ʒ+$', 'ɣ+$', 'ʤ+$', 'ʣ+$'],
        repls=['p', 't', 'k', 'f', 'θ', 's', 'ʃ', 'x', 'ʧ', 'ʦ'],
        description='Final obstruent devoicing',
        id='final obstruent devoicing',
    )

    # Palatalization: /ka, ɡa/ > /ca, ɟa/
    word.multisub(
        patterns=['k+(?=ˈ?a)', '^ɡ+(?=ˈ?a)'], # , 'ɡ+(?=ˈ?a)'
        repls=['c', 'ɟ'],# 'j'
        description='Velar palatalization before /a/: /ka, ɡa/ > /ca, ɟa/'
    )

    return word


GalloRoman = Lect(
    name = "Gallo-Roman",
    ancestor = ProtoWesternRomance,
    innovations = [GalloRomance]
)
