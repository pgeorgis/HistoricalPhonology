import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)

from histphon.reconstruction import Region

NorthSlavic = Region(name = 'North Slavic')
NortheastSlavic = Region(name = 'Northeast Slavic', macroregion=NorthSlavic)
# TODO: can make Southeast/Southwest Slavic into regions within South Slavic?
# TODO: can make Czech/Slovak as region within West Slavic?
LechiticSorbian = Region(name = 'Lechitic-Sorbian', macroregion=NorthSlavic) # TODO: region for now, can be a Lect later
