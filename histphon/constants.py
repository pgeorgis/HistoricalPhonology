import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent)
from phonUtils.initPhoneData import (consonants, obstruents, sonorants,
                                     tonemes, vowels)
from phonUtils.phonTransforms import VOICED_CONSONANTS, VOICELESS_CONSONANTS

# Designate some sound class strings for reference in regexes
consonants = ''.join(consonants)
vowels = ''.join(vowels)
sonorants = ''.join(sonorants)
obstruents = ''.join(obstruents)
tonemes = ''.join(tonemes)

# Data parsing
TRANSCRIPTION_SEP_CH = "/"
ALT_FORM_SEP_CH = "~"
IRREGULAR_CH = "**"
LOANWORD_CH = "*>"