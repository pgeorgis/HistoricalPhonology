import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Lect
from transforms.EarlySinitic import MiddleChinese

def MC2Gan(word, **kwargs):
    word.set_stage('Gan')

    return word

Gan = Lect(
    name = "Gan",
    ancestor = MiddleChinese,
    innovations = [MC2Gan]
)