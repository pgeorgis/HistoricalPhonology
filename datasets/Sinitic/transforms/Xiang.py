from datasets.Sinitic.transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Xiang(word, **kwargs):
    word.set_stage('Xiang')

    return word

NewXiang = Lect(
    name = "New Xiang",
    ancestor = LateMiddleChinese,
    innovations = [MC2Xiang]
)
