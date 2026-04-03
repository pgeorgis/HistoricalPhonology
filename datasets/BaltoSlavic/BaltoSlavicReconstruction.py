import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.BaltoSlavic.transforms.EarlySlavic import ProtoSlavic
from datasets.BaltoSlavic.transforms.EastBaltic import Lithuanian, Latvian
from datasets.BaltoSlavic.transforms.WestBaltic import OldPrussian
from datasets.BaltoSlavic.transforms.EastSlavic import Russian, Belarusian, Ukrainian, CarpathianRusyn
from datasets.BaltoSlavic.transforms.WestSlavic import Czech, Slovak, PannonianRusyn, UpperSorbian, LowerSorbian, OldPolish, Polish, Silesian, Kashubian
from datasets.BaltoSlavic.transforms.SouthSlavic import Slovenian, Chakavian, StandardCroatian, StandardSerbian, OldChurchSlavonic, Macedonian, Bulgarian

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

ancestral_tree = {
    "name": "Proto-Balto-Slavic",
    "descendants": {
        "Slavic": {
            "name": "Proto-Slavic",
            'lect': ProtoSlavic,
            "descendants": {
                "West Slavic": {
                    "Czech": Czech,
                    "Slovak": Slovak,
                    "Pannonian Rusyn": PannonianRusyn,
                    "Sorbian": {
                        "Upper Sorbian": UpperSorbian,
                        "Lower Sorbian": LowerSorbian,
                    },
                    "Lechitic": {
                        "name": "Old Polish",
                        "lect": OldPolish,
                        "descendants": {
                            "Polish": Polish,
                            "Silesian": Silesian,
                        },
                        "Kashubian": Kashubian,
                    }
                },
                "East Slavic": {
                    "Russian": Russian,
                    "Belarusian": Belarusian,
                    "Ukrainian": Ukrainian,
                    "Carpathian Rusyn": CarpathianRusyn,
                },
                "South Slavic": {
                    "Southeast Slavic": {
                        "name": "Old Church Slavonic",
                        "lect": OldChurchSlavonic,
                        "descendants": {
                            "Bulgarian": Bulgarian,
                            "Macedonian": Macedonian,
                        }
                    },
                    "Southwest Slavic": {
                        "Štokavian": {
                            "Standard Croatian": StandardCroatian,
                            "Standard Serbian": StandardSerbian,
                        },
                        "Čakavian": Chakavian,
                        #"Čakavian (Cres)": CresChakavian,
                        #"Čakavian (Istra)": IstrianChakavian,
                        #"Kajkavian": Kajkavian,
                        "Slovenian": Slovenian,
                    }
                }
            }
        },
        "Baltic": {
            "West Baltic": {
                "Old Prussian": OldPrussian,
            },
            "East Baltic": {
                "Lithuanian": Lithuanian,
                "Latvian": Latvian
            }
        }
    }
}

if __name__ == "__main__":
    test_reconstruction(
        data_file=os.path.join(CURRENT_DIR, 'data/BaltoSlavicReconstruction.csv'),
        outdir=os.path.join(CURRENT_DIR, 'test'),
        ancestral_tree=ancestral_tree,
        properties=["ACCENTUAL CLASS"],
    )