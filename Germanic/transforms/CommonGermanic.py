import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from HistoricalPhonology.phonUtils.initPhoneData import vowels, consonants, obstruents, sonorants, nasals

# Designate some sound class strings for reference in regexes
consonants = ''.join(consonants)
vowels = ''.join(vowels)
sonorants = ''.join(sonorants)
obstruents = ''.join(obstruents)

def GermanicAspiration(word):
    # Aspirate initial voiceless plosives
    word = re.sub(r'^([ptck])(?![ʰ͡])', r'\1ʰ', word)

    # Aspirate voiceless plosives before a stressed syllable
    word = re.sub(rf'(?<![szʃ])([ptck])(?=[^{vowels}{nasals}{obstruents}ˈʰ͡]*ˈ)', r'\1ʰ', word)

    return word