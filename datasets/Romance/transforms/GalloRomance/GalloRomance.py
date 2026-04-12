import re

from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import Alps, Liguria, Italy, Occitania, Savoy
from histphon.constants import (AFFRICATES, CONSONANTS, INFINITIVE_TAG,
                                OBSTRUENTS, PLOSIVES, VERB_TAG, VOWELS)
from histphon.reconstruction import Lect


def GalloRomance(word, **kwargs):
    word.set_stage('Gallo-Romance')

    # /eo/ > /jo/
    word.sub(r'(ˈ?)eo', r'j\1o', description='/eo/ > /jo/')

    # Lengthening of vowels in stressed, open syllables
    word.sub_syl(
        rf'ˈ([aeɛioɔu])(?!.̯)',
        r'ˈ\1ː',
        use_context=True,
        syl_type='OPEN',
        illegal_onset=[r'[mn][rl]', 'dz|ts', '[bβ][lʎ]', 'd[rl]', 'ɣr'],
        coda_glide_as_open=False,
        description='Lengthening of vowels in stressed, open syllables'
    )

    #Diphthongization of /ɛ/ and /ɔ/ in stressed, open syllables
    if not word.in_region(Occitania):
        word.multisub(
            patterns=['(?<!j)ˈɛ', '(?<![rvwβ])ˈɔ'],
            repls=['jˈe', 'wˈo'],
            syl_type='OPEN',
            illegal_onset=['dz'],
            exception=['ʎj'],
            description='Diphthongization: /ɛ, ɔ/ > /je, wo/ in stressed, open syllables'
        )

    #Diphthongization of /ɛ/ and /ɔ/ before palatal consonants in closed syllables
    word.sub_syl('ˈɛ(?=[jʃʒʎ])', 'jˈe', syl_type='CLOSED', coda_glide_as_open=False, description='Diphthongization: /ɛ, ɔ/ > /je, wo/ before palatal consonants in closed syllables')
    word.sub_syl('ˈɔ(?=[jʃʒʎ])', 'wˈo', syl_type='CLOSED', coda_glide_as_open=False, description='Diphthongization: /ɛ, ɔ/ > /je, wo/ before palatal consonants in closed syllables')
    #(lʲ)

    #Several types of consonant cluster simplification
    #Cð > Cj
    #Double sibilants > /ʃ/
    word.multisub(
        patterns=['(?<=[pbtdkɡ])[ðɣ]'], #r'([szʦʣ])ʲ?([szʦʣ]ʲ?)' #ss
        repls=['j'], #r'\1ʲ'
        description='Simplification of consonant clusters'
    )

    #Second palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/
    word.multisub(
        patterns=['tʲ', 'dʲ'],
        repls=['ʦʲ', 'ʣʲ'],
        description='Second palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/'
    )

    # Verbal infinitives lose final -e
    # Oïl-Arpitan: only polysyllabic verbs
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        if word.in_region(Alps, Occitania, Italy):
            word.sub(rf'([{VOWELS}]ː?)re$', r'\1r', description='Verbal infinitives lose final -e')
        else:
            word.sub_nsyl(fr'(?<![{CONSONANTS}ʲ])r[ei]$', 'r', n_syl=2, op='>', description='Polysyllabic verbal infinitives lose final -e')
    else:
        # Loss of final unstressed vowels except /a/
        unstressed_vowel_loss_exceptions = [
            rf'([{OBSTRUENTS}])(?!\1|s)[{OBSTRUENTS}]$',
            rf'[{AFFRICATES}][{AFFRICATES}]$',
            rf'[{PLOSIVES}ðβn][rlj]$',
            'l[nm]?[nm]$',
            '(dz|ts|ʣʣ)ʲ$',
            '(s[ʦʣ]ʲr)$',
            'mn$',
        ]
        # In Ligurian varieties, final vowels /e, o/ are lost only following /n, l, r/
        if word.in_region(Liguria):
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

    #Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['mr', 'nr', 'ŋr'],
        repls=['mbr', 'ndr', 'ŋɡr'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    # Fortition of /j/ > /ʝ/ > /ʤ/ word initially
    word.sub('^[jʝ]', 'ʤ', description='Fortition of /j/ > /ʝ/ > /ʤ/ word initially')

    return word


def GalloRhaetian(word, **kwargs):
    word.set_stage('Gallo-Rhaetian')

    #Nasal assimilation: /mn/ > /mm/
    word.sub('mn', 'mm', description='Nasal assimilation: /mn/ > /mm/')

    #/j/ > /ç/ word finally after /i/
    #word.sub(r'([ie]ː?)j$', r'\1ç', description='/j/ > /ç/ word finally after /i/')

    # #/b/ > /β/ postvocalically, except before stressed back vowels
    #word.sub('(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])', 'β', description='/b/ > /β/ intervocalically')
    word.sub(rf'(?<=[{VOWELS}jw̯ː])b(?![lʎbp])', 'v', description='/b/ > /v/ postvocalically')

    # #Second lenition: intervocalic /b/ > /β/
    # word.multisub(
    #     patterns=[

    #         #/b/ > /β/ intervocalically, except before stressed back vowels
    #         '(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])',
    #     ],
    #     repls=['β'],
    #     description='Gallo-Romance second lenition: /b/ > /β/'
    # )

    # Voiced stops devoice word-finally
    word.set_rule(
        patterns=['b+$', 'd+$', 'ɡ+$', 'v+$', 'ð+$', 'z+$', 'ɣ+$', 'ʤ+$', 'ʣ+$'],
        repls=['p', 't', 'k', 'f', 'θ', 's', 'x', 'ʧ', 'ʦ'],
        description='Final obstruent devoicing',
        id='final obstruent devoicing',
    )

    # Final /k/ > /c/
    word.sub('(?<![nŋrlkw̯])k$', 'c', description='Final /k/ > /c/')

    # Palatalization: /ka, ɡa/ > /ca, ɟa/
    word.multisub(
        patterns=['k+(?=ˈ?a)', '^ɡ+(?=ˈ?a)'], # , 'ɡ+(?=ˈ?a)'
        repls=['c', 'ɟ'],#'j'
        description='Velar palatalization before /a/: /ka, ɡa/ > /ca, ɟa/'
    )

    return word


GalloRoman = Lect(
    name = "Gallo-Roman",
    ancestor = ProtoWesternRomance,
    innovations = [GalloRomance]
)
