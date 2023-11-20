import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.Slavic.transforms.EastSlavic import Russian, Belarusian, Ukrainian
from datasets.Slavic.transforms.WestSlavic import Czech, Slovak, UpperSorbian, LowerSorbian, Polish, Kashubian
from datasets.Slavic.transforms.SouthSlavic import Slovenian, Croatian, Macedonian, Bulgarian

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