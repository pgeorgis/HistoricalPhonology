import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from transforms.EarlySinitic import MiddleChinese
from transforms.Min import Fuzhounese, MinBei, Hokkien, Teochew
from transforms.Yue import Cantonese, Hoisanese
from transforms.Gan import Gan
from transforms.Hakka import Sixian, Meixian
from transforms.Wu import Shanghainese
from transforms.Xiang import NewXiang
from transforms.Jin import Jin
from transforms.Mandarin import Mandarin, Sichuanese
from transforms.SinoXenic import SinoVietnamese, SinoKorean, SinoJapanese

lang_functions = {
    'Middle Chinese':MiddleChinese,
    'Mandarin (Beijing)':Mandarin,
    'Sichuanese (Chengdu)':Sichuanese,
    'Jin (Taiyuan)':Jin,
    'Xiang (Changsha)':NewXiang,
    'Wu (Shanghai)':Shanghainese,
    'Gan (Nanchang)':Gan,
    'Cantonese (Hong Kong)':Cantonese,
    'Hoisanese (Taishan)':Hoisanese,
    'Sixian Hakka (Miaoli)':Sixian,
    'Meixian Hakka (Guangdong)':Meixian,
    'Min Bei (Jian’ou)':MinBei,
    'Min Dong (Fuzhou)':Fuzhounese, #Fuzhounese Min Dong
    'Min Nan (Teochew)':Teochew,
    'Min Nan (Taipei)':Hokkien, #Taiwanese Hokkien 
    'Sino-Vietnamese (Hanoi)':SinoVietnamese,
    'Sino-Korean':SinoKorean,
    'Sino-Japanese':SinoJapanese 
}

if __name__ == "__main__":
    test_reconstruction(default_file='data/SiniticReconstruction.csv', 
                        default_ancestor='Old Chinese',
                        lang_functions=lang_functions)