from histphon.reconstruction import Region

NorthSlavic = Region(name = 'North Slavic')
WestSlavic = Region(name = 'West Slavic')
NortheastSlavic = Region(name = 'Northeast Slavic', macroregions=[NorthSlavic])
Russia = Region(name='Russia', macroregions=[NortheastSlavic])
Belarus = Region(name='Belarus', macroregions=[NortheastSlavic])
Ukraine = Region(name='Ukraine', macroregions=[NorthSlavic])
Transcarpathia = Region(name='Transcarpathia', macroregions=[Ukraine])

# TODO: can make Southeast/Southwest Slavic into regions within South Slavic?
# TODO: can make Czech/Slovak as region within West Slavic?
LechiticSorbian = Region(name = 'Lechitic-Sorbian', macroregions=[NorthSlavic]) # TODO: region for now, can be a Lect later

# SOUTH SLAVIC 
Slovenia = Region(name='Slovenia')
Croatia = Region(name='Croatia')
NorthwestCroatia = Region(name='Northwest Croatia')
Serbia = Region(name='Serbia')
Macedonia = Region(name='Macedonia')
Bulgaria = Region(name='Bulgaria')