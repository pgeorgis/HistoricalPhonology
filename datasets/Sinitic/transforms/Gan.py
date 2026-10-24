from datasets.Sinitic.transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Gan(word, **kwargs):
    word.set_stage('Gan')

    return word

Gan = Lect(
    name = "Gan",
    ancestor = LateMiddleChinese,
    innovations = [MC2Gan]
)
