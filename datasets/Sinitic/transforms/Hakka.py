import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Hakka(word, **kwargs):
    word.set_stage('Hakka')

    return word

Meixian = Lect(
    name = "Meixian Hakka",
    ancestor = LateMiddleChinese,
    innovations = [MC2Hakka]
)

Sixian = Lect(
    name = "Sixian Hakka",
    ancestor = LateMiddleChinese,
    innovations = [MC2Hakka]
)