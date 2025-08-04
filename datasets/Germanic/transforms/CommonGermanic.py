import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Reflex
from histphon.constants import NASALS, OBSTRUENTS, VOWELS


def GermanicDevoiceMap():
    devoice_map = defaultdict(lambda x: x+'̥')
    devoice_map['ɡ'] = 'ɡ̊'
    devoice_map['ɣ'] = 'ɣ̊'
    return devoice_map


def GermanicAspiration(word):
    # Aspirate initial voiceless plosives
    word = re.sub(r'^([ptck])(?![ʰ͡])', r'\1ʰ', word)

    # Aspirate voiceless plosives before a stressed syllable
    word = re.sub(rf'(?<![szʃ])([ptck])(?=[^{VOWELS}{NASALS}{OBSTRUENTS}ˈʰ͡]*ˈ)', r'\1ʰ', word)

    return word


def MonosyllabicLengtheningBeforeLenisConsonant(word: Reflex,
                                                lenis: str = 'bdɡvzɣmnlr',
                                                vowels: str = VOWELS,
                                                description: str = None,
                                                exception: list = None,
                                                ):
    # Vowels lengthened in monosyllabic words ending in a lenis consonant
    word.sub_nsyl(
        rf'([{vowels}])(?=[{lenis}][̥̊]?$)',
        r'\1ː',
        n_syl=1,
        op='=',
        exception=exception,
        description='Vowels lengthened in monosyllabic words ending in a lenis consonant' if description is None else description
    )
    return word
