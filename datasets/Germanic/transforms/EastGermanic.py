import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Reflex, Lect
from histphon.constants import vowels, consonants, obstruents 

def toGothic(word, pos='', regions=[], **kwargs):
    word = Reflex(word, pos=pos)
    word.set_stage('East Germanic')
    word.set_stage('Gothic')
    
    return word

Gothic = Lect(
    name = "Gothic",
    innovations = [toGothic],
)