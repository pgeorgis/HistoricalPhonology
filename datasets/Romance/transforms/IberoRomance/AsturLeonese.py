from datasets.Romance.transforms.IberoRomance.Spanish import OldSpanish, MedievalSpanish
from datasets.Romance.transforms.regions import Asturias, Leon
from histphon.reconstruction import Dialect, Lect, Reflex


def toModernAsturian(word: Reflex, **kwargs):
    word.set_stage("Asturian")
    
    # Unstressed /o/ > /u/
    word.sub('(?<!ˈ)o', 'u', description='Unstressed /o/ > /u/')
    
    return word


def toLeonese(word: Reflex, **kwargs):
    word.set_stage("Leonese")
    
    return word


def toMirandese(word: Reflex, **kwargs):
    word.set_stage("Mirandese")
    
    return word


OldAsturian = Dialect(
    OldSpanish,
    name = "Old Asturian",
    regions = [Asturias],
)

OldLeonese = Dialect(
    OldSpanish,
    name = "Old Leonese",
    regions = [Leon],
)

MedievalAsturian = Dialect(
    MedievalSpanish,
    name = "Medieval Asturian",
    regions = [Asturias],
)

MedievalLeonese = Dialect(
    MedievalSpanish,
    name = "Medieval Leonese",
    regions = [Leon],
)

Asturian = Lect(
    name = "Asturian",
    ancestor = MedievalAsturian,
    innovations = [toModernAsturian],
)

Leonese = Lect(
    name = "Leonese",
    ancestor = MedievalLeonese,
    innovations = [toLeonese],
)

Mirandese = Dialect(
    Leonese,
    name = "Mirandese",
    innovations = [toMirandese]
)