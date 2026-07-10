import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s: %(message)s')

from phonUtils.phonUtils.constants import (CONSONANTS, FRICATIVES, GLIDES, LIQUIDS, NASALS,
                                     OBSTRUENTS, PLOSIVES, AFFRICATES, SONORANTS, TONEMES,
                                     VOWELS)
from phonUtils.phonUtils.phonTransforms import VOICED_CONSONANTS, VOICELESS_CONSONANTS

# Designate some sound class strings for reference in regexes
CONSONANTS = ''.join(CONSONANTS)
VOWELS = ''.join(VOWELS)
GLIDES = ''.join(GLIDES)
SONORANTS = ''.join(SONORANTS)
OBSTRUENTS = ''.join(OBSTRUENTS)
PLOSIVES = ''.join(PLOSIVES)
AFFRICATES = ''.join(AFFRICATES)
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
INFINITIVE_TAG = "INF"
PLURAL_TAG = "PL"
FEMININE_TAG = "FEM"
MASCULINE_TAG = "MASC"
NEUTER_TAG = "NEU"
GENDER_TAGS = {FEMININE_TAG, MASCULINE_TAG, NEUTER_TAG}
ACCUSATIVE_TAG = "ACC"
DATIVE_TAG = "DAT"
DEFINITE_TAG = "DEF"

# Data parsing
TRANSCRIPTION_SEP_CH = "/"
ALT_FORM_SEP_CH = "~"
IRREGULAR_CH = "**"
LOANWORD_CH = "*>"
TAG_SEP_CH = "."
