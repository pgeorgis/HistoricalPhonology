import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from transforms.IberoRomance import Spanish, Asturian, Galician, Portuguese, BrazilianPortuguese
from transforms.GalloRomance import (OldFrench, MiddleFrench, ModernFrench, Quebecois, HaitianCreole, Walloon, FrancoProvencal,
                                     Auvergnat, Provencal, Lengadocian, Gascon, Catalan, Valencian,
                                     Romansch, Ladin, Friulian)
from transforms.GalloItalic import EastLombard, WestLombard, Piedmontese, Ligurian, Emilian, Romagnol
from transforms.ItaloDalmatian import Italian, Corsican, Gallurese, Sassarese, Neapolitan, Sicilian, Dalmatian
from transforms.ItaloWesternRomance import Venetian, Bellunese
from transforms.EasternRomance import Romanian, MeglenoRomanian, Aromanian
from transforms.Sardinian import Nuorese, Logudorese, Campidanese

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# Mapping of language names/labels from data file to corresponding Lect objects
ancestral_tree = {
    "name": "Latin",
    "descendants": {
        'Logudorese': Logudorese,
        'Nuorese': Nuorese,
        'Campidanese': Campidanese,
        'Romanian': Romanian,
        'Megleno-Romanian': MeglenoRomanian,
        'Aromanian': Aromanian,
        'Dalmatian': Dalmatian,
        'Sicilian': Sicilian,
        'Neapolitan': Neapolitan,
        'Corsican': Corsican,
        'Gallurese': Gallurese,
        'Sassarese': Sassarese,
        'Italian': Italian,
        'Venetian': Venetian,
        'Bellunese': Bellunese,
        'Emilian': Emilian,
        'Romagnol': Romagnol,
        'Ligurian': Ligurian,
        'Western Lombard': WestLombard,
        'Eastern Lombard': EastLombard,
        'Piedmontese': Piedmontese,
        'Friulian': Friulian,
        'Ladin': Ladin,
        'Romansch': Romansch,
        'Franco-Provençal': FrancoProvencal,
        'Old French': {
            'name': 'Old French',
            'lect': OldFrench,
            'descendants': {
                'Walloon': Walloon,
                'Middle French': {
                    'name': 'Middle French',
                    'lect': MiddleFrench,
                    'descendants': {
                        'Québécois French': Quebecois,
                        'French': {
                            'name': 'French',
                            'lect': ModernFrench,
                            'descendants': {
                                'Haitian Creole': HaitianCreole
                            }
                        }
                    }
                }
            }
        },
        'Auvergnat': Auvergnat,
        'Provençal': Provencal,
        'Lengadocian': Lengadocian,
        'Gascon': Gascon,
        'Catalan': Catalan,
        'Valencian': Valencian,
        'Spanish': Spanish,
        'Asturian': Asturian,
        'Galician': Galician,
        'Portuguese': Portuguese,
        'Brazilian Portuguese': BrazilianPortuguese,
    }
}

if __name__ == "__main__": 
    test_reconstruction(
        data_file=os.path.join(CURRENT_DIR, 'data/RomanceReconstruction.csv'),
        outdir=os.path.join(CURRENT_DIR, 'test'),
        ancestral_tree=ancestral_tree
    )
