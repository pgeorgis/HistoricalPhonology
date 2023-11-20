import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Lect
from transforms.EarlySinitic import MiddleChinese

def MC2Xiang(word, **kwargs):
    word.set_stage('Xiang')

    return word

NewXiang = Lect(
    name = "New Xiang",
    ancestor = MiddleChinese,
    innovations = [MC2Xiang]
)