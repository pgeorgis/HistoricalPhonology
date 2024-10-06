import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from transforms.IberoRomance import Spanish, Asturian, Galician, Portuguese, BrazilianPortuguese 
from transforms.GalloRomance import (OldFrench, ModernFrench, Quebecois, FrancoProvencal, # MiddleFrench,
                                     Auvergnat, Provencal, Lengadocian, Gascon, Catalan, Valencian,
                                     Romansch, Ladin, Friulian)
from transforms.GalloItalic import EastLombard, WestLombard, Piedmontese, Ligurian, Emilian, Romagnol
from transforms.ItaloDalmatian import Italian, Corsican, Neapolitan, Sicilian, Dalmatian
from transforms.ItaloWesternRomance import Venetian, Bellunese
from transforms.EasternRomance import Romanian, MeglenoRomanian, Aromanian
from transforms.Sardinian import Logudorese, Campidanese 

# Mapping of language names/labels from data file to corresponding Lect objects
lang_functions = {
        'Logudorese':Logudorese,
        'Campidanese':Campidanese,
        'Romanian':Romanian,
        'Megleno-Romanian':MeglenoRomanian,
        'Aromanian':Aromanian,
        'Dalmatian':Dalmatian,
        'Sicilian':Sicilian,
        'Neapolitan':Neapolitan,
        'Corsican':Corsican,
        'Italian':Italian,
        'Venetian':Venetian,
        'Bellunese':Bellunese,
        'Emilian':Emilian,
        'Romagnol':Romagnol,
        'Ligurian':Ligurian,
        'Western Lombard':WestLombard,
        'Eastern Lombard':EastLombard,
        'Piedmontese':Piedmontese,
        'Friulian':Friulian,
        'Ladin':Ladin,
        'Romansch':Romansch,
        'Franco-Provençal':FrancoProvencal,
        'Québécois French':Quebecois,
        'French':ModernFrench,
        'Auvergnat':Auvergnat,
        'Provençal':Provencal,
        'Lengadocian':Lengadocian,
        'Gascon':Gascon,
        'Catalan':Catalan,
        'Valencian':Valencian,
        'Spanish':Spanish,
        'Asturian':Asturian,
        'Galician':Galician,
        'Portuguese':Portuguese,    
        'Brazilian Portuguese':BrazilianPortuguese,
        
        #Historical varieties
        # 'Proto-Romance':ProtoRomance,
        # 'Galician-Portuguese':GalicianPortuguese,
        'Old French':OldFrench,
        # 'Middle French':MiddleFrench,
    }

if __name__ == "__main__":
    test_reconstruction(default_file='data/RomanceReconstruction.csv', 
                        default_ancestor='Latin',
                        lang_functions=lang_functions)