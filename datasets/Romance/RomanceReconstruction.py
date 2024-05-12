import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from transforms.IberoRomance import Spanish, Galician, Portuguese, BrazilianPortuguese 
from transforms.GalloRomance import (ModernFrench, FrancoProvencal, # OldFrench, MiddleFrench,
                                     Occitan, Catalan, 
                                     Romansch, Ladin, Friulian, 
                                     Lombard, Piedmontese, Ligurian, Emilian)
from transforms.ItaloDalmatian import Italian, Corsican, Neapolitan, Sicilian, Dalmatian
from transforms.ItaloWesternRomance import Venetian
from transforms.EasternRomance import Romanian, Aromanian
from transforms.Sardinian import Logudorese, Campidanese 

# Mapping of language names/labels from data file to corresponding Lect objects
lang_functions = {
        'Logudorese':Logudorese,
        'Campidanese':Campidanese,
        'Romanian':Romanian,
        'Aromanian':Aromanian,
        'Dalmatian':Dalmatian,
        'Sicilian':Sicilian,
        'Neapolitan':Neapolitan,
        'Corsican':Corsican,
        'Italian':Italian,
        'Venetian':Venetian,
        #'Bellunese':Bellunese,
        'Emilian':Emilian,
        'Ligurian':Ligurian,
        'Lombard':Lombard,
        'Piedmontese':Piedmontese,
        'Friulian':Friulian,
        'Ladin':Ladin,
        'Romansch':Romansch,
        'Franco-Provençal':FrancoProvencal,
        'French':ModernFrench,
        'Occitan':Occitan,
        'Catalan':Catalan,
        'Spanish':Spanish,
        'Galician':Galician,
        'Portuguese':Portuguese,    
        'Brazilian Portuguese':BrazilianPortuguese,
        
        #Historical varieties
        # 'Proto-Romance':ProtoRomance,
        # 'Galician-Portuguese':GalicianPortuguese,
        # 'Old French':OldFrench,
        # 'Middle French':MiddleFrench,
    }

if __name__ == "__main__":
    test_reconstruction(default_file='data/RomanceReconstruction.csv', 
                        default_ancestor='Latin',
                        lang_functions=lang_functions)