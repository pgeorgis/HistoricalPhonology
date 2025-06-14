import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)

from histphon.reconstruction import Region

# SARDINIA
SouthSardinia = Region(name='Southern Sardinia')
NorthSardinia = Region(name='Northern Sardinia')
Nuoro = Region(name='Nuoro', macroregions=[NorthSardinia])

# ITALY
Italy = Region(name='Italy')
SouthernItaly = Region(name='Southern Italy', macroregions=[Italy])
Liguria = Region(name='Liguria', macroregions=[Italy])
Corsica = Region('Corsica', macroregions=[Italy])
Sardinia = Region('Sardinia', macroregions=[Corsica]) # TODO this should be revised

# GAUL
Alps = Region(name='Alps')
Occitania = Region(name='Occitania')
Wallonia = Region(name='Wallonia')
Paris = Region(name='Paris')
Quebec = Region(name='Québec')
Caribbean = Region(name='Caribbean')

# IBERIA
Iberia = Region(name='Iberia')
Brazil = Region(name='Brazil', macroregions=[Iberia])
