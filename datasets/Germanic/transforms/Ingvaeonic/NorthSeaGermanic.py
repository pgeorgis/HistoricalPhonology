import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from phonUtils.initPhoneData import fricatives, nasals
from histphon.constants import vowels, consonants 
from datasets.Germanic.transforms.regions import LowerGermany


def toIngvaeonic(word, pos='', **kwargs):
    word.set_stage('North Sea Germanic')

    # /ui̯/ > /iu̯/
    word.sub('ui', 'i̯uː')

    def IngvaeonicUmlaut():
        # Germanic allophonic umlaut: /ɑ, o, u, ɑu̯/ > [æ, ø, y, øy̯] when /i~j/ follow in the next syllable'
        word.set_rule(
            patterns=[
                rf'ɑ(?=ː?[{consonants}]*(i(?!̯)|j))',
                rf'ɔ(?=ː?[{consonants}]*(i(?!̯)|j))',
                rf'u(?=ː?[{consonants}]*(i(?!̯)|j))',
                rf'ɑu̯(?=[{consonants}]*(i(?!̯)|j))'
                ],
            repls=['e', 'ø', 'y', 'øy̯'],
            id='Germanic umlaut',
            immediate=True,
            description='Germanic allophonic umlaut: /ɑ, o, u/ > [æ, ø, y] when /i~j/ follow in the next syllable'
        )

    def i_suffixLoss():
        # Loss of /-i/ suffix from singular nouns (except if preceded by fricative or approximant, or two consonants)
        if 'NOUN' in word.pos and 'PL' not in word.pos:
            word.sub(rf'(.+)(?<![ˈszʃfvxɣrlw])i$', r'\1',
                    exception=[rf'[^{vowels}ː̯rlx][{consonants}]$'],
                    description='Loss of /-i/ suffix from singular nouns'
        )

    # /-i/ suffix lost after onset of umlaut in Anglo-Frisian, but umlaut follows loss of /-i/ suffix in Low German
    if not word.in_region(LowerGermany):
        IngvaeonicUmlaut()
        i_suffixLoss()
    else:
        i_suffixLoss()
        IngvaeonicUmlaut()

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    # /o/ > /u/ adjacent to /w/
    word.multisub(
        patterns=[r'w(ˈ?)o(?!r)', 'ow'],
        repls=[r'w\1u', 'uw'],
        description='/o/ > /u/ adjacent to /w/'
    )

    # Ingvaeonic nasal spirant law: Loss of nasals before fricatives
    # with nasalization and compensatory lengthening of the preceding vowel
    # Anglo-Frisian: all friciatives
    # Low German: only /f, v/
    if word.in_region(LowerGermany):
        word.sub(fr'ː?[{nasals}]([fv])', r'̃ː\1', description='Ingvaeonic nasal spirant law: Loss of nasals before fricatives with nasalization and compensatory lengthening of the preceding vowel')
    else:
        word.sub(fr'ː?[{nasals}]([{fricatives}])', r'̃ː\1', description='Ingvaeonic nasal spirant law: Loss of nasals before fricatives with nasalization and compensatory lengthening of the preceding vowel')

    # Verbs: /ijɑn/ > /iɑn/
    if 'VERB' in word.pos:
        word.sub('ijɑn$', 'iɑn', description='Verbs: /ijɑn/ > /iɑn/')

    return word


def toAngloFrisian(word, pos='', **kwargs):
    word.set_stage('Anglo-Frisian')

    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # First Anglo-Frisian /ɑ/-fronting
    # <ā> /ɑː/ fronted to /æː/ unless followed by /m, n/
    word.sub('ɑː(?![mn])', 'æː', description='First Anglo-Frisian /ɑ/-fronting: /ɑː/ > /æː/')

    # Anglo-Frisian "brightening" of /ɑ/ > /æ/
    # unless followed by a geminate, by a back vowel in the next syllable, or a nasal
    # NB: needs to apply at least twice (for "ash")
    for i in range(2):
        word.multisub(
            patterns=[rf'ɑ(?!$|ː?([{consonants}]*([ɑoɔuʊ]))|.̯|[̃mnŋ])'],
            repls=['æ'],
            exception=[rf'(æː?([{consonants}])\2)', 'æː?[mnŋ]'],
            description='Anglo-Frisian brightening: /ɑ, ɑː/ > /æ, æː/')

    # /ɑ̃ː, ɑːN/ merged with /õː, oːN/
    word.multisub(
        patterns=['ɑ̃ː', r'ɑː([mnŋ])'],
        repls=['õː', r'oː\1'],
        description='/ɑ̃ː, ɑːN/ merged with /õː, oːN/')

    # Final long /ɔː/ (from Proto-Germanic overlong /ɔːː/) becomes /ɑ/
    word.sub('ɔː$', 'ɑ', description='Final long /ɔː/ becomes /ɑ/')

    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{vowels}]+̃?)ː(?!̯)', r'\1',
             exception=[rf'ˈ[{vowels}]̯[{vowels}](?!ː)'], # prevent shortening long diphthongs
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

    # Intervocalic /θ, s/ > /ð, z/
    word.set_rule(
        patterns=[rf'([{vowels}][̯̃ː]*r?)θ(?=ˈ?[{vowels}])', rf'([{vowels}][̯̃ː]*r?)s(?=ˈ?[{vowels}])', 'z̥'],
        repls=[r'\1ð', r'\1z', 's'],
        exception=['rz'],
        id='Intervocalic fricative voicing',
        description='Intervocalic /θ, s/ > /ð, z/'
    )

    # /lθ, θl/ > /ld, dl/
    word.multisub(
        patterns=['lθ', 'θl'],
        repls=['ld', 'dl'],
        description='/lθ, θl/ > /ld, dl/'
    )

    # /jj/ > /j/
    word.sub('jj', 'j')

    return word
