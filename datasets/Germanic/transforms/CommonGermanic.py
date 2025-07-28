import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.constants import OBSTRUENTS, VOWELS
from phonUtils.initPhoneData import nasals


def GermanicDevoiceMap():
    devoice_map = defaultdict(lambda x: x+'̥')
    devoice_map['ɡ'] = 'ɡ̊'
    devoice_map['ɣ'] = 'ɣ̊'
    return devoice_map


def GermanicAspiration(word):
    # Aspirate initial voiceless plosives
    word = re.sub(r'^([ptck])(?![ʰ͡])', r'\1ʰ', word)

    # Aspirate voiceless plosives before a stressed syllable
    word = re.sub(rf'(?<![szʃ])([ptck])(?=[^{VOWELS}{nasals}{OBSTRUENTS}ˈʰ͡]*ˈ)', r'\1ʰ', word)

    return word