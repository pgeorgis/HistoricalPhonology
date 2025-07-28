import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Wu(word, **kwargs):
    word.set_stage('Wu')

    return word

def Wu2Shanghainese(word, **kwargs):
    word.set_stage('Shanghainese')

    return word

Wu = Lect(
    name = "Wu",
    ancestor = LateMiddleChinese,
    innovations = [MC2Wu]
)

Shanghainese = Lect(
    name = "Shanghainese",
    ancestor = Wu,
    innovations = [Wu2Shanghainese]
)