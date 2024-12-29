import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
#from phonUtils.syllables import syllabify
#from phonUtils.phonTransforms import devoice_dict, regressiveVoicingAssimilation
from histphon.reconstruction import Lect

def toEastBaltic(word, pos='', regions=[], **kwargs):
    word.set_stage("Proto-East Baltic")

    # Satemization
    word.multisub(
        patterns=['kʲ', 'ɡʲ'],
        repls=['sʲ', 'zʲ'],
        description='Satemization: /kʲ, ɡʲ/ > /sʲ, zʲ/'
    )
    
    return word

def toLithuanian(word, pos='', regions=[], **kwargs):
    word.set_stage("Lithuanian")
    return word

def toLatvian(word, pos='', regions=[], **kwargs):
    word.set_stage("Latvian")
    return word

ProtoEastBaltic = Lect(
    name = "Proto-East Baltic",
    innovations = [toEastBaltic]
)

Lithuanian = Lect(
    name = "Lithuanian",
    ancestor = ProtoEastBaltic,
    innovations = [toLithuanian]
)

Latvian = Lect(
    name = "Latvian",
    ancestor = ProtoEastBaltic,
    innovations = [toLatvian]
)
