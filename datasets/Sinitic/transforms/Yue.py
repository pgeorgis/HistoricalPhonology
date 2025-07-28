import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Yue(word, **kwargs):
    word.set_stage('Yue')

    return word

Cantonese = Lect(
    name = "Cantonese",
    ancestor = LateMiddleChinese,
    innovations = [MC2Yue]
)

Hoisanese = Lect(
    name = "Hoisanese",
    ancestor = LateMiddleChinese,
    innovations = [MC2Yue]
)