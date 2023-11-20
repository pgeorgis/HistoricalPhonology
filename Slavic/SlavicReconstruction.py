# from collections import defaultdict
# import argparse, os, re
# from reconstruction import Reflex, Lect, Region
# from test_reconstruction import ReconstructionFile, test_forms
# from phonUtils.segment import segment_ipa
# from phonUtils.syllables import syllabify, countMorae
# from phonUtils.phonTransforms import finalDevoicing, regressiveVoicingAssimilation, shiftStress, devoice_dict
import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from Slavic.transforms.EastSlavic import Russian, Belarusian, Ukrainian
from Slavic.transforms.WestSlavic import Czech, Slovak, UpperSorbian, LowerSorbian, Polish, Kashubian
from Slavic.transforms.SouthSlavic import Slovenian, Croatian, Macedonian, Bulgarian

lang_functions = {
    'Czech':Czech,
    'Slovak':Slovak,
    'Upper Sorbian':UpperSorbian,
    'Lower Sorbian':LowerSorbian,
    'Polish':Polish,
    'Kashubian':Kashubian,
    'Ukrainian':Ukrainian,
    'Belarusian':Belarusian,
    'Russian':Russian,
    'Bulgarian':Bulgarian,
    'Macedonian':Macedonian,
    #'Serbian':Serbian,
    'Štokavian':Croatian,
    #'Čakavian (Cres)':CresChakavian,
    #'Čakavian (Istra)':IstrianChakavian,
    #'Kajkavian':Kajkavian,
    'Slovenian':Slovenian,
}

if __name__ == "__main__":
    test_reconstruction(default_file='data/SlavicReconstruction.csv', 
                        default_ancestor='Proto-Slavic',
                        lang_functions=lang_functions)