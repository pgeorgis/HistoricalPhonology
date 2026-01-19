from histphon.reconstruction import Region

# SCANDINAVIA
Scandinavia = Region('Scandinavia')
EastScandinavia = Region('East Scandinavia', macroregions=[Scandinavia])
WestScandinavia = Region('West Scandinavia', macroregions=[Scandinavia])
ContinentalScandinavia = Region('Continental Scandinavia', macroregions=[Scandinavia])
InsularScandinavia = Region('Insular Scandinavia', macroregions=[WestScandinavia])
FaroeIslands = Region('Faroe Islands', macroregions=[InsularScandinavia])
Denmark = Region('Denmark', macroregions=[EastScandinavia])
Jutland = Region('Jutland', macroregions=[Denmark])
SouthJutland = Region('South Jutland', macroregions=[Jutland])
WestJutland = Region('West Jutland', macroregions=[Jutland])
EastJutland = Region('East Jutland', macroregions=[Jutland])
Zealand = Region('Zealand', macroregions=[Denmark])
Sweden = Region('Sweden', macroregions=[EastScandinavia])
Dalarna = Region('Dalarna', macroregions=[Sweden])
Norway = Region('Norway', macroregions=[WestScandinavia, ContinentalScandinavia])

# BRITAIN AND ITS OVERSEAS COLONIES
NorthSea = Region('North Sea')
Britain = Region('Britain', macroregions=[NorthSea])
England = Region('England', macroregions=[Britain])
NorthEngland = Region('North England', macroregions=[England])
SouthEngland = Region('South England', macroregions=[England])
Anglia = Region('Anglia', macroregions=[SouthEngland])
Scotland = Region('Scotland', macroregions=[Britain])
America = Region('America', macroregions=[Anglia])
Canada = Region('Canada', macroregions=[America])

# CONTINENTAL WESTERN EUROPE
# Netherlands
Netherlands = Region('Netherlands')
Holland = Region('Holland', macroregions=[Netherlands])
SouthwestNetherlands = Region('Southwest Netherlands', macroregions=[Netherlands])
SouthHolland = Region('South Holland', macroregions=[Holland, SouthwestNetherlands])
Zeeland = Region('Zeeland', macroregions=[SouthwestNetherlands])
Flanders = Region('Flanders', macroregions=[SouthwestNetherlands])
WestFlanders = Region('West Flanders', macroregions=[Flanders])
SouthAfrica = Region('South Holland', macroregions=[SouthHolland])
MeuseRhine = Region('Meuse-Rhine', macroregions=[Netherlands])
Limburg = Region('Limburg', macroregions=[MeuseRhine])

# Germany
Germany = Region('Germany')
# Lower Germany
LowerGermany = Region('Lower Germany', macroregions=[NorthSea, Germany])
NorthwestGermany = Region('Northwest Germany', macroregions=[LowerGermany])
Westphalia = Region('Westphalia', macroregions=[NorthwestGermany])
Eastphalia = Region('Eastphalia', macroregions=[NorthwestGermany])
NorthernLowerGermany = Region('Northern Lower Germany', macroregions=[LowerGermany])
Schleswig = Region('Schleswig', macroregions=[NorthernLowerGermany, NorthwestGermany])
NortheastGermany = Region('Northeast Germany', macroregions=[NorthernLowerGermany])
# Central Germany and associated regions
CentralGermany = Region('Central Germany')
EastCentralGermany = Region('East Central Germany', macroregions=[CentralGermany])
EasternEurope = Region('Eastern Europe', macroregions=[EastCentralGermany])
Poland = Region('Poland', macroregions=[EasternEurope])
EastPrussia = Region('East Prussia', macroregions=[EasternEurope])
WestCentralGermany = Region('West Central Germany', macroregions=[CentralGermany])
NorthRhine = Region('North Rhine', macroregions=[WestCentralGermany])
CentralRhine = Region('Central Rhine', macroregions=[NorthRhine])
SouthRhine = Region('South Rhine', macroregions=[WestCentralGermany])
Pennsylvania = Region('Pennsylvania', macroregions=[SouthRhine])
# Upper Germany and surrounding regions
UpperGermany = Region('Upper Germany')
Bavaria = Region('Bavaria', macroregions=[UpperGermany])
Austria = Region('Austria', macroregions=[Bavaria])
Swabia = Region('Swabia', macroregions=[UpperGermany])
Alsace = Region('Alsace', macroregions=[UpperGermany])
Switzerland = Region('Switzerland', macroregions=[UpperGermany])

# Frisia
Frisia = Region('Frisia', macroregions=[NorthSea])
NorthFrisia = Region('North Frisia', macroregions=[Frisia, Scandinavia])
NorthFrisianIslands = Region('North Frisian Islands', macroregions=[NorthFrisia])
EastFrisia = Region('East Frisia', macroregions=[Frisia, NorthernLowerGermany])
WestFrisia = Region('West Frisia', macroregions=[Frisia, Netherlands])
