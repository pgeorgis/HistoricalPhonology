# import sys
# from pathlib import Path
# sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
# from phonUtils.segment import segment_ipa
# from phonUtils.syllables import syllabify
# from phonUtils.phonTransforms import regressiveVoicingAssimilation
from histphon.constants import VOICED_CONSONANTS
from histphon.reconstruction import Lect, Region

def toProtoSlavic(word, pos='', regions=[], **kwargs):
    word.set_stage('Proto-Slavic', add_regions=regions)
    
    return word

def toProtoEastBaltic():
    return

def toProtoWestBaltic():
    return

ProtoBaltoSlavic = Lect(
    name = "Proto-Balto-Slavic"
)

ProtoSlavic = Lect(
    name = "Proto-Slavic",
    ancestor=ProtoBaltoSlavic,
    innovations = [toProtoSlavic]
)

