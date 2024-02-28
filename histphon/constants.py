import os
from pathlib import Path
import sys
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent)
from phonUtils.initPhoneData import vowels, consonants, obstruents, sonorants, tonemes

# Designate some sound class strings for reference in regexes
consonants = ''.join(consonants)
vowels = ''.join(vowels)
sonorants = ''.join(sonorants)
obstruents = ''.join(obstruents)
tonemes = ''.join(tonemes)