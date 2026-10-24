from datasets.Sinitic.transforms.EarlySinitic import LateMiddleChinese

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
