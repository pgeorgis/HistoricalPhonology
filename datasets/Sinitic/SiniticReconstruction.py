import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.Sinitic.transforms.EarlySinitic import MiddleChinese
from datasets.Sinitic.transforms.Min import Fuzhounese, MinBei, Hokkien, Teochew
from datasets.Sinitic.transforms.Yue import Cantonese, Hoisanese
from datasets.Sinitic.transforms.Gan import Gan
from datasets.Sinitic.transforms.Hakka import Sixian, Meixian
from datasets.Sinitic.transforms.Wu import Shanghainese
from datasets.Sinitic.transforms.Xiang import NewXiang
from datasets.Sinitic.transforms.Jin import Jin
from datasets.Sinitic.transforms.Mandarin import Mandarin, Sichuanese
from datasets.Sinitic.transforms.SinoXenic import SinoVietnamese, SinoKorean, SinoJapanese

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

ancestral_tree = {
    "name": "Old Chinese",
    "descendants": {
        "Middle Chinese": {
            "name": "Middle Chinese",
            "lect": MiddleChinese,
            "descendants": {
                "Northern Chinese": {
                    "Mandarin": {
                        "Mandarin (Beijing)": Mandarin,
                        "Sichuanese (Chengdu)": Sichuanese,
                    },
                    "Jin (Taiyuan)": Jin,
                    "Xiang (Changsha)": NewXiang,
                },
                "Wu": {
                    "Wu (Shanghai)": Shanghainese,
                },
                "Gan": {
                    "Gan (Nanchang)": Gan,
                },
                "Yue": {
                    "Cantonese (Hong Kong)": Cantonese,
                    "Hoisanese (Taishan)": Hoisanese,
                },
                "Hakka": {
                    "Sixian Hakka (Miaoli)": Sixian,
                    "Meixian Hakka (Guangdong)": Meixian,
                },
                "Sino-Xenic": {
                    "Sino-Vietnamese (Hanoi)": SinoVietnamese,
                    "Sino-Korean": SinoKorean,
                    "Sino-Japanese": SinoJapanese
                }
            }
        },
        "Min": {
            "name": "Proto-Min",
            "descendants": {
                "Min Bei (Jian’ou)": MinBei,
                "Min Dong (Fuzhou)": Fuzhounese, # Fuzhounese Min Dong
                "Min Nan (Teochew)": Teochew,
                "Min Nan (Taipei)": Hokkien, # Taiwanese Hokkien
            }
        }
    }
}

if __name__ == "__main__":
    test_reconstruction(
        data_file=os.path.join(CURRENT_DIR, 'data/SiniticReconstruction.csv'),
        outdir=os.path.join(CURRENT_DIR, 'test'),
        ancestral_tree=ancestral_tree
    )
