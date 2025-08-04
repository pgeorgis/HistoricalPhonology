import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from datasets.Germanic.transforms.EarlyGermanic import (ProtoWestGermanic,
                                                        toLateWestGermanic)
from datasets.Germanic.transforms.regions import NorthSea
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FRICATIVES, NASALS,
                                NOUN_TAG, PLURAL_TAG, VERB_TAG, VOWELS)
from histphon.reconstruction import Lect


def IngvaeonicUmlaut(word):
    # Umlaut: /ɑ, o, u, ɑu̯/ > [æ, ø, y, øy̯] when /i~j/ follow in the next syllable'
    word.set_rule(
        patterns=[
            rf'ɑ(̃)?(?=ː?[{CONSONANTS}]*(i(?!̯)|j))',
            rf'ɔ(̃)?(?=ː?[{CONSONANTS}]*(i(?!̯)|j))',
            rf'o(̃)?(?=ː?[{CONSONANTS}]*(i(?!̯)|j))',
            rf'u(̃)?(?=ː?[{CONSONANTS}]*(i(?!̯)|j))',
            rf'ɑu̯(?=[{CONSONANTS}]*(i(?!̯)|j))',
            rf'ɑi̯(?=[{CONSONANTS}]*(i(?!̯)|j))',
            ],
        repls=[r'æ\1', r'œ\1', r'ø\1', r'y\1', r'øy̯', 'æi̯'],
        id='Germanic umlaut',
        exception=['([æøœy]|øy̯)(xx|hh)'], # blocked by /xx~hh/
        immediate=True,
        description='Ingvaeonic umlaut: /ɑ, ɔ, o, u/ > [æ, œ, ø, y] when /i~j/ follow in the next syllable'
    )
    return word


def i_suffixLoss(word):
    # Loss of /-i/ suffix from singular nouns (except if preceded by fricative or approximant, or two consonants)
    if NOUN_TAG in word.pos and PLURAL_TAG not in word.morph:
        word.sub(rf'(.+)(?<![ˈszʃfvxɣrlw])i$', r'\1',
                exception=[rf'[^{VOWELS}ː̯rlx][{CONSONANTS}]$'],
                description='Loss of /-i/ suffix from singular nouns'
    )
    return word


def toIngvaeonic(word, pos='', **kwargs):
    word.set_stage('North Sea Germanic')

    # /ui̯/ > /iu̯/
    word.sub('ui', 'i̯uː')

    # Loss of /-i/ suffix from non-nouns and adjectives
    if NOUN_TAG not in word.pos and ADJECTIVE_TAG not in word.pos:
        word.sub('i$', '', description='Loss of /-i/ suffix')

    # /o/ > /u/ adjacent to /w/
    word.multisub(
        patterns=[r'w(ˈ?)o(?!r)', 'ow'],
        repls=[r'w\1u', 'uw'],
        description='/o/ > /u/ adjacent to /w/'
    )

    # Ingvaeonic nasal spirant law: Loss of nasals before fricatives
    # with nasalization and compensatory lengthening of the preceding vowel
    word.sub(fr'ː?[{NASALS}]([{FRICATIVES}])', r'̃ː\1', description='Ingvaeonic nasal spirant law: Loss of nasals before fricatives with nasalization and compensatory lengthening of the preceding vowel')

    # /md/ > /nd/
    word.sub('md', 'nd')

    return word


def toAngloFrisian(word, pos='', **kwargs):
    word.set_stage('Anglo-Frisian')
    
    # /-i/ suffix lost after onset of umlaut in Anglo-Frisian, but umlaut follows loss of /-i/ suffix in Low German
    word = IngvaeonicUmlaut(word)
    word = i_suffixLoss(word)

    # /θ/ > /d/ adjacent to /l/
    word.multisub(
        patterns=['lθ', 'θl'],
        repls=['ld', 'dl'],
        description='/θ/ > /d/ adjacent to /l/'
    )

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{CONSONANTS}])([{CONSONANTS}])j', r'\1', description='/j/ is lost following two consonants')

    # Verbs: /ijɑn/ > /iɑn/
    if VERB_TAG in word.pos:
        word.sub('ijɑn$', 'iɑn', description='Verbs: /ijɑn/ > /iɑn/')

    # /xs/ > /ks/
    word.sub('xs', 'ks')
    
    # /æ/ from umlaut of Germanic /ɑ/ merged with /e/
    word.sub('æ(?!.̯)', 'e', description='/æ/ from umlaut of Germanic /ɑ/ merged with /e/')

    # First Anglo-Frisian /ɑ/-fronting
    # <ā> /ɑː/ fronted to /æː/ unless followed by /m, n/
    word.sub('ɑː(?![mn])', 'æː', description='First Anglo-Frisian /ɑ/-fronting: /ɑː/ > /æː/')

    # Anglo-Frisian "brightening" of /ɑ/ > /æ/
    # unless followed by a geminate, by a back vowel in the next syllable, or a nasal
    # NB: needs to apply at least twice (for "ash")
    for i in range(2):
        word.multisub(
            patterns=[rf'ɑ(?!$|ː?([{CONSONANTS}]*([ɑoɔuʊ]))|.̯|[̃mnŋ])'],
            repls=['æ'],
            exception=[rf'(æː?([{CONSONANTS}])\2)', 'æː?[mnŋ]'],
            description='Anglo-Frisian brightening: /ɑ, ɑː/ > /æ, æː/')

    # /ɑ̃ː, ɑːN/ merged with /õː, oːN/
    word.multisub(
        patterns=['ɑ̃ː', r'ɑː([mnŋ])'],
        repls=['õː', r'oː\1'],
        description='/ɑ̃ː, ɑːN/ merged with /õː, oːN/')

    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{VOWELS}]+̃?)ː(?!̯)', r'\1',
             exception=[rf'ˈ[{VOWELS}]̯[{VOWELS}](?!ː)'], # prevent shortening long diphthongs
             description='Long vowels are shortened in unstressed syllables')

    # # Subsequent loss of word-final /æ/, /ɑ/ and /ɑ̃/
    # # This must follow Anglo-Frisian brightening because these vowels condition it in some words
    # word.sub('(æ|ɑ̃?)$', '',
    #          #exception=[rf'[{consonants}wj]{3,}$'], # blocked where it would produce an illegal final consonant cluster
    #          exception=[rf'[wŋ][lɡ]$'], # blocked where it would produce an illegal final consonant cluster
    #          description='Loss of word-final /æ/, /ɑ/ and /ɑ̃/')

    # /uw/ > /uː/
    word.sub_syl('uw+', 'uː', syl_type='ALL', description='/uw/ > /uː/')

    # /ɔː/ > /oː/
    word.sub('ˈɔː', 'ˈoː', description='/ɔː/ > /oː/')

    # Fricatives voiced intervocalically /v, ð, z/, else voiceless /f, θ, s/
    word.set_rule(
        patterns=[
            rf'([{VOWELS}][̯̃ː]*r?)f(?=ˈ?[{VOWELS}])',
            rf'([{VOWELS}][̯̃ː]*r?)θ(?=ˈ?[{VOWELS}])',
            rf'([{VOWELS}][̯̃ː]*r?)s(?=ˈ?[{VOWELS}])',
            'z̥',
            'z$',
            'ð$',
            'v$',
        ],
        repls=[r'\1v', r'\1ð', r'\1z', 's', 's', 'θ', 'f'],
        exception=['rz'],
        id='Intervocalic fricative voicing',
        description='Fricatives voiced intervocalically /v, ð, z/, else voiceless /f, θ, s/'
    )

    # /jj/ > /j/
    word.sub('jj', 'j')

    return word


ProtoIngvaeonic = Lect(
    name = "Proto-Ingvaeonic",
    ancestor = ProtoWestGermanic,
    innovations = [toLateWestGermanic, toIngvaeonic],
    regions = [NorthSea]
)
