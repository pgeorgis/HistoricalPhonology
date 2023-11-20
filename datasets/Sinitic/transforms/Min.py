import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Reflex, Lect

def OldChinese2Min(word, **kwargs):
    word = Reflex(word)
    word.set_stage('Min')

    return word

def Min2MinBei(word, **kwargs):
    word.set_stage('Min Bei')

    return word

def Min2MinDong(word, **kwargs):
    word.set_stage('Min Dong')

    return word

def MinDong2Fuzhounese(word, **kwargs):
    word.set_stage('Fuzhounese')

    return word

def Min2MinNan(word, **kwargs):
    word.set_stage('Min Nan')

    return word

def MinNan2Taiwanese(word, **kwargs):
    word.set_stage('Taiwanese Hokkien')

    return word

def MinNan2Teochew(word, **kwargs):
    word.set_stage('Teochew')

    return word

Min = Lect(
    name = "Min",
    innovations = [OldChinese2Min]
)

Fuzhounese = Lect(
    name = "Fuzhounese Min Dong",
    ancestor = Min,
    innovations = [Min2MinDong, MinDong2Fuzhounese]
)

MinBei = Lect(
    name = "Min Bei",
    ancestor = Min,
    innovations = [Min2MinBei]
)

Teochew = Lect(
    name = "Teochew",
    ancestor = Min,
    innovations = [Min2MinNan, MinNan2Teochew]
)

Hokkien = Lect(
    name = "Taiwanese Hokkien",
    ancestor = Min,
    innovations = [Min2MinNan, MinNan2Taiwanese]
)