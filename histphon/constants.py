import logging
import os
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s: %(message)s')

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent)
from phonUtils.constants import (CONSONANTS, FRICATIVES, LIQUIDS, NASALS,
                                     OBSTRUENTS, PLOSIVES, SONORANTS, TONEMES,
                                     VOWELS)
from phonUtils.phonTransforms import VOICED_CONSONANTS, VOICELESS_CONSONANTS

# Designate some sound class strings for reference in regexes
CONSONANTS = ''.join(CONSONANTS)
VOWELS = ''.join(VOWELS)
SONORANTS = ''.join(SONORANTS)
OBSTRUENTS = ''.join(OBSTRUENTS)
PLOSIVES = ''.join(PLOSIVES)
FRICATIVES = ''.join(FRICATIVES)
LIQUIDS = ''.join(LIQUIDS)
NASALS = ''.join(NASALS)
TONEMES = ''.join(TONEMES)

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
