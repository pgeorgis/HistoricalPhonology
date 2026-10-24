import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.Germanic.transforms.EarlyGermanic import ProtoNorthWestGermanic, ProtoWestGermanic
from datasets.Germanic.transforms.EastGermanic import Gothic
from datasets.Germanic.transforms.NorthGermanic.WestScandinavian import OldWestNorse, Icelandic, Faroese, OldNorwegian, Nynorsk
from datasets.Germanic.transforms.NorthGermanic.EastScandinavian import (OldSwedish, Swedish, Elfdalian, Bokmal, Danish,
                                                       SouthJutlandic, WestJutlandic, EastJutlandic)
from datasets.Germanic.transforms.Ingvaeonic.English import WestSaxonOldEnglish, MiddleEnglish, StandardSouthernBritishEnglish, GeneralAustralianEnglish, GeneralAmericanEnglish, HibernoEnglish, Scots
from datasets.Germanic.transforms.Ingvaeonic.Frisian import OldFrisian, WestFrisian, InsularNorthFrisian, MainlandNorthFrisian, SaterlandFrisian
from datasets.Germanic.transforms.Ingvaeonic.LowGerman import OldSaxon, MiddleLowGerman, EastFrisianLowSaxon, NorthernLowSaxon, Westphalian, Eastphalian, EastLowGerman
from datasets.Germanic.transforms.LowFranconian import OldFrankish, OldDutch, MiddleDutch, ModernDutch, Afrikaans, Zeelandic, WestFlemish, Limburgish, LowRhenish
from datasets.Germanic.transforms.HighGerman.HighGerman import OldUpperGerman, MiddleHighGerman
from datasets.Germanic.transforms.HighGerman.CentralFranconian import Luxembourgish, Ripuarian
from datasets.Germanic.transforms.HighGerman.RhineFranconian import Hessian, PalatineGerman, PennsylvaniaGerman
from datasets.Germanic.transforms.HighGerman.EastCentralGerman import Wymysorys, Yiddish, UpperSaxon
from datasets.Germanic.transforms.HighGerman.HighFranconian import StandardGerman, EastFranconian
from datasets.Germanic.transforms.HighGerman.UpperGerman import Bavarian, Swabian, Alsatian, SwissGerman

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

ancestral_tree = {
    "name": "Proto-Germanic",
    "descendants": {
        'East Germanic': {
            'Gothic': Gothic
        },
        'Northwest Germanic': {
            'lect': ProtoNorthWestGermanic,
            'descendants': {
                'North Germanic': {
                    'West Scandinavian': {
                        'descendants': {
                            'name': 'Old West Norse',
                            'lect': OldWestNorse,
                            'descendants': {
                                'Icelandic': Icelandic,
                                'Faroese': Faroese,
                                'Old Norwegian': {
                                    'name': 'Old Norwegian',
                                    'lect': OldNorwegian,
                                    'descendants': {
                                        'Nynorsk Norwegian': Nynorsk,
                                    }
                                }
                            }
                        },
                    },
                    'East Scandinavian': {
                        'descendants': {
                            'name': 'Old East Norse',
                            'descendants': {
                                'Elfdalian': Elfdalian,
                                'Old Swedish': {
                                    'name': 'Old Swedish',
                                    'lect': OldSwedish,
                                    'descendants': {
                                        'Swedish': Swedish,
                                    }
                                },
                                'Danish': {
                                    'name': 'Old Danish',
                                    'descendants': {
                                        'Danish': Danish,
                                        'South Jutlandic': SouthJutlandic,
                                        'West Jutlandic': WestJutlandic,
                                        'East Jutlandic': EastJutlandic,
                                        'Bokmål Norwegian': Bokmal,
                                    }
                                }
                            }
                        }
                    }
                },
                'West Germanic': {
                    'lect': ProtoWestGermanic,
                    'name': 'Proto-West Germanic',
                    'descendants': {
                        'English': {
                            'name': 'Old English',
                            'lect': WestSaxonOldEnglish,
                            'descendants': {
                                'name': 'Middle English',
                                'lect': MiddleEnglish,
                                'descendants': {
                                    'Standard Southern British English': StandardSouthernBritishEnglish,
                                    'Australian English': GeneralAustralianEnglish,
                                    'American English': GeneralAmericanEnglish,
                                    'Hiberno-English': HibernoEnglish,
                                    'Scots': Scots,
                                }
                            }
                        },
                        'Frisian': {
                            'name': 'Proto-Frisian',
                            'descendants': [
                                {
                                    'name': 'Old Frisian',
                                    'lect': OldFrisian,
                                    'descendants': {
                                        'West Frisian': WestFrisian,
                                        'Saterland Frisian': SaterlandFrisian,
                                        'Mainland North Frisian': MainlandNorthFrisian,  # Mooring
                                    }
                                },
                                {
                                    'name': 'Insular North Frisian',
                                    'lect': InsularNorthFrisian,  # Söl'ring
                                    'descendants': {},
                                }
                            ]
                        },
                        'Low German': {
                            'name': 'Old Saxon',
                            'lect': OldSaxon,
                            'descendants': {
                                'name': 'Middle Low German',
                                'lect': MiddleLowGerman,
                                'descendants': {                                    
                                    'East Frisian Low Saxon': EastFrisianLowSaxon,
                                    'Westphalian': Westphalian, # Münsterländisch
                                    'Eastphalian': Eastphalian, # Raum Hannover
                                    'Northern Low Saxon': NorthernLowSaxon, # Schleswigian (Schleswigsch)
                                    'Mecklenburgisch-Vorpommersch': EastLowGerman,
                                }
                            }
                        },
                        'Low Franconian': {
                            'name': 'Old Frankish',
                            'lect': OldFrankish,
                            'descendants': [
                                {
                                    'name': 'Old Dutch',
                                    'lect': OldDutch,
                                    'descendants': {
                                        'Middle Dutch': {
                                            'name': 'Middle Dutch',
                                            'lect': MiddleDutch,
                                            'descendants': {
                                                'Standard Dutch': ModernDutch,
                                                'Afrikaans': Afrikaans,
                                                'Zeelandic': Zeelandic,
                                                'West Flemish': WestFlemish,
                                            }
                                        }
                                    }
                                },
                                {
                                    'descendants': {
                                        'Limburgish': Limburgish,
                                        'Low Rhenish': LowRhenish,
                                    }
                                }
                            ]
                        },
                        'High German': {
                            'name': 'Old High German',
                            'lect': OldUpperGerman,  # OHG doculect represents an Upper German dialect
                            'descendants': {
                                'name': 'Middle High German',
                                'lect': MiddleHighGerman,
                                'descendants': {
                                    'Central Franconian': {
                                        'Ripuarian': Ripuarian,
                                        'Luxembourgish': Luxembourgish,
                                    },
                                    'Rhine Franconian': {
                                        'Pennsylvania German': PennsylvaniaGerman,
                                        'Palatine German': PalatineGerman,
                                        'Hessian': Hessian,
                                    },
                                    'East Central German': {
                                        'Wymysorys': Wymysorys,
                                        'Yiddish': Yiddish,
                                        'Upper Saxon': UpperSaxon,
                                    },
                                    'High Franconian': {
                                        'Standard German': StandardGerman,
                                        'East Franconian': EastFranconian,
                                    },
                                    'Upper German': {
                                        'Bavarian': Bavarian,
                                        'Alemannic': {
                                            'Swabian': Swabian,
                                            'Alsatian': Alsatian,
                                            'Swiss German': SwissGerman,
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}


if __name__ == "__main__":
    test_reconstruction(
        data_file=os.path.join(CURRENT_DIR, 'data/GermanicReconstruction.csv'),
        outdir=os.path.join(CURRENT_DIR, 'test'),
        ancestral_tree=ancestral_tree
    )
