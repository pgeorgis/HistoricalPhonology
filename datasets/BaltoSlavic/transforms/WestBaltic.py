import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from datasets.BaltoSlavic.transforms.ProtoBaltoSlavic import ProtoBaltoSlavic
from histphon.reconstruction import Lect


def toProtoWestBaltic(word, **kwargs):
    word.set_stage("Proto-West Baltic")
    return word

def toOldPrussian(word, **kwargs):
    word.set_stage("Old Prussian")
    return word

ProtoWestBaltic = Lect(
    name = "Proto-West Baltic",
    ancestor = ProtoBaltoSlavic,
    innovations = [toProtoWestBaltic],
)

OldPrussian = Lect(
    name = "Old Prussian",
    ancestor = ProtoWestBaltic,
    innovations = [toOldPrussian]
)
