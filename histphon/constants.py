import logging
import os
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s: %(message)s')

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent)
from phonUtils.initPhoneData import (consonants, fricatives, obstruents,
                                     sonorants, tonemes, vowels)
from phonUtils.phonTransforms import VOICED_CONSONANTS, VOICELESS_CONSONANTS

# Designate some sound class strings for reference in regexes
consonants = ''.join(consonants)
vowels = ''.join(vowels)
sonorants = ''.join(sonorants)
obstruents = ''.join(obstruents)
fricatives = ''.join(fricatives)
tonemes = ''.join(tonemes)

# Data parsing
TRANSCRIPTION_SEP_CH = "/"
ALT_FORM_SEP_CH = "~"
IRREGULAR_CH = "**"
LOANWORD_CH = "*>"