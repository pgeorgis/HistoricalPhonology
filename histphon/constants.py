import logging
import os
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s: %(message)s')

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent)
from phonUtils.initPhoneData import (consonants, fricatives, liquids, nasals,
                                     obstruents, plosives, sonorants, tonemes,
                                     vowels)
from phonUtils.phonTransforms import VOICED_CONSONANTS, VOICELESS_CONSONANTS

# Designate some sound class strings for reference in regexes
CONSONANTS = ''.join(consonants)
VOWELS = ''.join(vowels)
SONORANTS = ''.join(sonorants)
OBSTRUENTS = ''.join(obstruents)
PLOSIVES = ''.join(plosives)
FRICATIVES = ''.join(fricatives)
LIQUIDS = ''.join(liquids)
NASALS = ''.join(nasals)
TONEMES = ''.join(tonemes)

# Data columns
CONCEPT_LABEL = "CONCEPT"
PART_OF_SPEECH_LABEL = "POS"
PART_OF_SPEECH_LABEL = "POS"
MORPH_LABEL = "MORPHOLOGY"

# POS tags
NOUN_TAG = "NOUN"
VERB_TAG = "VERB"
PRONOUN_TAG = "PRON"
NUMERAL_TAG = "NUM"
ADJECTIVE_TAG = "ADJ"
ADVERB_TAG = "ADV"
PREPOSITION_TAG = "PREP"

# Morphological tags
PLURAL_TAG = "PL"
FEMININE_TAG = "FEM"
MASCULINE_TAG = "MASC"
NEUTER_TAG = "NEU"
ACCUSATIVE_TAG = "ACC"
DATIVE_TAG = "DAT"

# Data parsing
TRANSCRIPTION_SEP_CH = "/"
ALT_FORM_SEP_CH = "~"
IRREGULAR_CH = "**"
LOANWORD_CH = "*>"
TAG_SEP_CH = "."
