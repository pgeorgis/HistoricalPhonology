import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import MiddleChinese
from histphon.reconstruction import Lect

def MC2Mandarin(word, **kwargs):
    word.set_stage('Mandarin')

    return word

Mandarin = Lect(
    name = "Mandarin",
    ancestor = MiddleChinese,
    innovations = [MC2Mandarin]
)

Sichuanese = Lect(
    name = "Sichuanese Mandarin",
    ancestor = MiddleChinese,
    innovations = [MC2Mandarin]
)