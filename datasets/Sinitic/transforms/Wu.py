from datasets.Sinitic.transforms.EarlySinitic import LateMiddleChinese

from histphon.reconstruction import Lect


def MC2Wu(word, **kwargs):
    word.set_stage('Wu')

    return word

def Wu2Shanghainese(word, **kwargs):
    word.set_stage('Shanghainese')

    return word

Wu = Lect(
    name = "Wu",
    ancestor = LateMiddleChinese,
    innovations = [MC2Wu]
)

Shanghainese = Lect(
    name = "Shanghainese",
    ancestor = Wu,
    innovations = [Wu2Shanghainese]
)
