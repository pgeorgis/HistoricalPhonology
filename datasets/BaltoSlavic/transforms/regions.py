from histphon.reconstruction import Region

# NORTH (East + West) SLAVIC
NorthSlavic = Region(name = 'North Slavic')
WestSlavic = Region(name = 'West Slavic')
NortheastSlavic = Region(name = 'Northeast Slavic', macroregions=[NorthSlavic])
Russia = Region(name='Russia', macroregions=[NortheastSlavic])
Belarus = Region(name='Belarus', macroregions=[NortheastSlavic])
Ukraine = Region(name='Ukraine', macroregions=[NorthSlavic])
Transcarpathia = Region(name='Transcarpathia', macroregions=[Ukraine])
Poland = Region(name='Poland', macroregions=[NorthSlavic])
Pomerania = Region(name='Pomerania', macroregions=[Poland])
Sorbia = Region(name='Sorbia', macroregions=[NorthSlavic])
Pannonia = Region(name='Pannonia', macroregions=[WestSlavic])

# SOUTH SLAVIC 
Slovenia = Region(name='Slovenia')
Croatia = Region(name='Croatia')
NorthwestCroatia = Region(name='Northwest Croatia')
Serbia = Region(name='Serbia')
Macedonia = Region(name='Macedonia')
Bulgaria = Region(name='Bulgaria')