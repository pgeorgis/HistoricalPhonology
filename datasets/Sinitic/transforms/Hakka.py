from datasets.Sinitic.transforms.EarlySinitic import LateMiddleChinese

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
