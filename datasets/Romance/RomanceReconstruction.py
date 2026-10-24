import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.Romance.transforms.IberoRomance.GalicianPortuguese import OldGalicianPortuguese, Galician, EuropeanPortuguese, BrazilianPortuguese
from datasets.Romance.transforms.IberoRomance.AsturLeonese import Asturian, OldLeonese, Leonese, Mirandese
from datasets.Romance.transforms.IberoRomance.Castilian import OldCastilian, ModernCastilianSpanish
from datasets.Romance.transforms.IberoRomance.PyreneanMozarabic import ModernAragonese
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import Auvergnat, Provencal, Lengadocian, Gascon, Catalan, Valencian
from datasets.Romance.transforms.GalloRomance.OilArpitan import OldFrench, MiddleFrench, StandardParisianFrench, Quebecois, HaitianCreole, Walloon, FrancoProvencal
from datasets.Romance.transforms.GalloRomance.RhaetoRomance import Romansch, Ladin, Friulian
from datasets.Romance.transforms.GalloRomance.GalloItalic import EastLombard, WestLombard, Piedmontese, Ligurian, Emilian, Romagnol
from datasets.Romance.transforms.ItaloDalmatian.CentralItaloRomance import StandardItalian, Corsican, Gallurese, Sassarese
from datasets.Romance.transforms.ItaloDalmatian.SouthernItaloRomance import Neapolitan, Sicilian
from datasets.Romance.transforms.ItaloDalmatian.Dalmatian import Dalmatian
from datasets.Romance.transforms.ItaloWesternRomance import Venetian, Bellunese
from datasets.Romance.transforms.EasternRomance import Romanian, IstroRomanian, MeglenoRomanian, Aromanian
from datasets.Romance.transforms.Sardinian import Nuorese, Logudorese, Campidanese
from datasets.Romance.transforms.EarlyRomance import Latin

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# Mapping of language names/labels from data file to corresponding Lect objects
ancestral_tree = {
    "name": "Latin",
    "lect": Latin,
    "descendants": {
        "Sardinian": {
            "name": "Proto-Sardinian",
            "descendants": {
                "Logudorese": Logudorese,
                "Nuorese": Nuorese,
                "Campidanese": Campidanese,
            }
        },
        "Balkan Romance": {
            "name": "Proto-Balkan Romance",
            "descendants": {
                "Romanian": Romanian,
                "Istro-Romanian": IstroRomanian,
                "Megleno-Romanian": MeglenoRomanian,
                "Aromanian": Aromanian,
            }
        },
        "Italo-Dalmatian": {
            "name": "Proto-Italo-Dalmatian",
            "descendants": {
                "Dalmatian": Dalmatian,
                "Sicilian": Sicilian,
                "Neapolitan": Neapolitan,
                "Corsican": Corsican,
                "Gallurese": Gallurese,
                "Sassarese": Sassarese,
                "Italian": StandardItalian,
            }
        },
        "Western Romance": {
            "name": "Proto-Western Romance",
            "descendants": {
                "Gallo-Italic": {
                    "name": "Proto-Gallo-Italic",
                    "descendants": {
                        "Venetian": Venetian,
                        "Bellunese": Bellunese,
                        "Emilian": Emilian,
                        "Romagnol": Romagnol,
                        "Ligurian": Ligurian,
                        "Western Lombard": WestLombard,
                        "Eastern Lombard": EastLombard,
                        "Piedmontese": Piedmontese,
                    }
                },
                "Rhaeto-Romance": {
                    "name": "Proto-Rhaeto-Romance",
                    "descendants": {
                        "Friulian": Friulian,
                        "Ladin": Ladin,
                        "Romansch": Romansch,
                    }
                },
                "Oïl-Arpitan": {
                    "name": "Proto-Oïl-Arpitan",
                    "descendants": {
                        "Franco-Provençal": FrancoProvencal,
                        "Old French": {
                            "name": "Old French",
                            "lect": OldFrench,
                            "descendants": {
                                "Walloon": Walloon,
                                "Middle French": {
                                    "name": "Middle French",
                                    "lect": MiddleFrench,
                                    "descendants": {
                                        "Early Modern French": {
                                            "descendants": {
                                                "Québécois French": Quebecois,
                                                "French": StandardParisianFrench,
                                                "Haitian Creole": HaitianCreole,
                                            },
                                        },
                                    },
                                },
                            },
                        },
                    },
                },
                "Occitano-Romance": {
                    "name": "Old Occitan",
                    "descendants": {
                        "Auvergnat": Auvergnat,
                        "Provençal": Provencal,
                        "Lengadocian": Lengadocian,
                        "Gascon": Gascon,
                        "Catalan": Catalan,
                        "Valencian": Valencian,
                    }
                },
                "Ibero-Romance": {
                    "name": "Proto-Ibero-Romance",
                    "descendants": {
                        "Aragonese": {
                            "name": "Old Aragonese",
                            "descendants": {
                                "Aragonese": ModernAragonese,
                            }
                        },
                        "Castilian": {
                            "name": "Old Castilian",
                            "lect": OldCastilian,
                            "descendants": {
                                "Castilian Spanish": ModernCastilianSpanish,
                                # "Ladino": JudaeoSpanish,
                            }
                        },
                        "Asturleonese": {
                            "name": "Old Asturleonese",
                            "lect": OldLeonese,
                            "descendants": {
                                "Asturian": Asturian,
                                "Leonese": Leonese,
                                "Mirandese": Mirandese,
                            }
                        },
                        "Galician-Portuguese": {
                            "name": "Old Galician-Portuguese",
                            "lect": OldGalicianPortuguese,
                            "descendants": {
                                "Galician": Galician,
                                "European Portuguese": EuropeanPortuguese,
                                "Brazilian Portuguese": BrazilianPortuguese,
                            }
                        }
                    }
                }
            }
        }
    }
}

if __name__ == "__main__":
    test_reconstruction(
        data_file=os.path.join(CURRENT_DIR, "data/RomanceReconstruction.csv"),
        outdir=os.path.join(CURRENT_DIR, "test"),
        ancestral_tree=ancestral_tree
    )
