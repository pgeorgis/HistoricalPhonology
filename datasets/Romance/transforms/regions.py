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
Gaul = Region(name='Gaul')
Alps = Region(name='Alps', macroregions=[Gaul])
Occitania = Region(name='Occitania', macroregions=[Gaul])
Lengadoc = Region(name='Lengadoc', macroregions=[Occitania])
Provence = Region(name='Provence', macroregions=[Occitania])
Auvergne = Region(name='Auvergne', macroregions=[Occitania])
Gascony = Region(name='Gascony', macroregions=[Occitania])
Savoy = Region(name='Savoy', macroregions=[Gaul])
Wallonia = Region(name='Wallonia', macroregions=[Gaul])
Francia = Region(name='Francia', macroregions=[Gaul])
Paris = Region(name='Paris', macroregions=[Francia])
Quebec = Region(name='Québec', macroregions=[Francia])
Caribbean = Region(name='Caribbean', macroregions=[Paris])

# IBERIA
Iberia = Region(name='Iberia')
Catalonia = Region(name='Catalonia', macroregions=[Iberia, Occitania])
Valencia = Region(name='Valencia', macroregions=[Catalonia])
WesternIberia = Region(name='Western Iberia', macroregions=[Iberia])
Castile = Region(name='Castile', macroregions=[WesternIberia])
Leon = Region(name='Leon', macroregions=[WesternIberia])
TierradeMiranda = Region(name='Tierra de Miranda', macroregions=[Leon])
Asturias = Region(name='Asturias', macroregions=[WesternIberia])
Galicia = Region(name='Galicia', macroregions=[WesternIberia])
Portugal = Region(name='Portugal', macroregions=[WesternIberia])
Brazil = Region(name='Brazil', macroregions=[Portugal])
