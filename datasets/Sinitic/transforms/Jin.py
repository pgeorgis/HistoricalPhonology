from datasets.Sinitic.transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Jin(word, **kwargs):
    word.set_stage('Jin')

    return word

Jin = Lect(
    name = "Jin",
    ancestor = LateMiddleChinese,
    innovations = [MC2Jin]
)
