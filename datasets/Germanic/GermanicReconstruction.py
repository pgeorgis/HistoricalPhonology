import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from transforms.EastGermanic import Gothic
from transforms.NorthGermanic import OldWestNorse, Icelandic, Faroese, Nynorsk, Bokmal, Danish, Swedish, Elfdalian
from transforms.NorthSeaGermanic import (OldEnglish, BritishEnglish, AmericanEnglish, Scots, 
                                         WestFrisian, InsularNorthFrisian, MainlandNorthFrisian, SaterlandFrisian,
                                         EastFrisianLowSaxon, NorthernLowSaxon, Westphalian, Eastphalian, EastLowGerman)
from transforms.LowFranconian import Dutch, MiddleDutch, OldDutch, Afrikaans, Zeelandic, WestFlemish, Limburgish 
from transforms.HighGerman import (SwissGerman, Alsatian, Swabian,
                                   Bavarian, UpperFranconian, StandardGerman, 
                                   Yiddish, Wymysorys, 
                                   Hessian, PalatineGerman, PennsylvaniaGerman, 
                                   Luxembourgish, Ripuarian)

# Mapping of language names/labels from data file to corresponding Lect objects
lang_functions = {
    'Gothic':Gothic,
    'Old West Norse':OldWestNorse,
    'Icelandic':Icelandic,
    'Faroese':Faroese,
    'Nynorsk Norwegian':Nynorsk,
    'Bokmål Norwegian':Bokmal,
    'Danish':Danish,
    'Swedish':Swedish,
    'Elfdalian':Elfdalian,
    'Old English':OldEnglish,
    'English':BritishEnglish,
    'American English':AmericanEnglish,
    'Scots':Scots,
    'West Frisian':WestFrisian,
    'Saterland Frisian':SaterlandFrisian,
    'Insular North Frisian':InsularNorthFrisian,  # Söl'ring
    'Mainland North Frisian':MainlandNorthFrisian,  # Mooring 
    'East Frisian Low Saxon':EastFrisianLowSaxon,
    'Westphalian':Westphalian, # Münsterländisch
    'Eastphalian':Eastphalian, # Raum Hannover
    'Northern Low Saxon':NorthernLowSaxon, # Schleswigian (Schleswigsch)
    'Mecklenburgisch-Vorpommersch':EastLowGerman,
    'Old Dutch':OldDutch,
    'Middle Dutch':MiddleDutch,
    'Dutch':Dutch,
    'Afrikaans':Afrikaans,
    'Zeelandic':Zeelandic,
    'West Flemish':WestFlemish,
    'Limburgish':Limburgish,
    'Ripuarian':Ripuarian,
    'Luxembourgish':Luxembourgish,
    'Pennsylvania German':PennsylvaniaGerman,
    'Palatine German':PalatineGerman,
    'Hessian':Hessian,
    'Wymysorys':Wymysorys,
    'Yiddish':Yiddish,
    'Standard German':StandardGerman,
    'Upper Franconian':UpperFranconian,
    'Bavarian':Bavarian,
    'Swabian':Swabian,
    'Alsatian':Alsatian,
    'Swiss German':SwissGerman,
}

if __name__ == "__main__":
    test_reconstruction(default_file='data/GermanicReconstruction.csv', 
                        default_ancestor='Proto-Germanic',
                        lang_functions=lang_functions)