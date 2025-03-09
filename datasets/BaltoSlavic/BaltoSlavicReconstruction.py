import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.BaltoSlavic.transforms.ProtoBaltoSlavic import ProtoSlavic
from datasets.BaltoSlavic.transforms.EastBaltic import Lithuanian, Latvian
from datasets.BaltoSlavic.transforms.EastSlavic import Russian, Belarusian, Ukrainian
from datasets.BaltoSlavic.transforms.WestSlavic import Czech, Slovak, UpperSorbian, LowerSorbian, Polish, Kashubian
from datasets.BaltoSlavic.transforms.SouthSlavic import Slovenian, Chakavian, StandardCroatian, StandardSerbian, OldChurchSlavonic, Macedonian, Bulgarian

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

ancestral_tree = {
    "name": "Proto-Balto-Slavic",
    "descendants": [
        {
            "name": "Proto-Slavic",
            'lect': ProtoSlavic,
            "descendants": {
                "Czech": Czech,
                "Slovak": Slovak,
                "Upper Sorbian": UpperSorbian,
                "Lower Sorbian": LowerSorbian,
                "Polish": Polish,
                "Kashubian": Kashubian,
                "Ukrainian": Ukrainian,
                "Belarusian": Belarusian,
                "Russian": Russian,
                "Southeast Slavic": {
                    "name": "Old Church Slavonic",
                    "lect": OldChurchSlavonic,
                    "descendants": {                        
                        "Bulgarian": Bulgarian,
                        "Macedonian": Macedonian,
                    }
                },
                "Standard Croatian": StandardCroatian,
                "Standard Serbian": StandardSerbian,
                "Čakavian": Chakavian,
                #"Čakavian (Cres)": CresChakavian,
                #"Čakavian (Istra)": IstrianChakavian,
                #"Kajkavian": Kajkavian,
                "Slovenian": Slovenian,
            }
        },
        {
            "name": "Proto-East Baltic",
            "descendants": {
                "Lithuanian": Lithuanian,
                "Latvian": Latvian
            }
        }
    ]
}

if __name__ == "__main__": 
    test_reconstruction(
        data_file=os.path.join(CURRENT_DIR, 'data/BaltoSlavicReconstruction.csv'),
        outdir=os.path.join(CURRENT_DIR, 'test'),
        ancestral_tree=ancestral_tree)