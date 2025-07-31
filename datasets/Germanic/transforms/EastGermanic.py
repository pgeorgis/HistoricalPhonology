import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from datasets.Germanic.transforms.CommonGermanic import GermanicDevoiceMap
from histphon.constants import CONSONANTS, OBSTRUENTS, SONORANTS, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonTransforms import (finalDevoicing,
                                      regressiveVoicingAssimilation)


def toGothic(word, **kwargs):
    word.set_stage('East Germanic')
    word.set_stage('Gothic')

    # /ɔː(ː)/ > /oː/
    word.sub('ɔː+', 'oː', description='/ɔː(ː)/ > /oː/')

    # Loss of /-ɑ̃/ suffix
    word.sub('ɑ̃$', '', description='Loss of /-ɑ̃/ suffix')

    # /ɑi̯, ɑu̯/ > /ɛː, ɔː/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯'],
        repls=['ɛː', 'ɔː'],
        description='/ɑi̯, ɑu̯/ > /ɛː, ɔː/'
    )

    # /eu̯/ > /iu̯/
    word.sub('eu̯', 'iu̯')

    # /ɸ/ > /f/
    word.sub('ɸ', 'f')

    # /jj/ > /d/
    word.sub('jj', 'd')

    # /ijɑ(z)/ suffix > /iː(z)/
    word.sub(r'ij[ɑa](?=[sz]?$)', 'iː', description='/ijɑ(z)/ suffix > /iː(z)/')

    # Loss of unstressed short vowels, except where this would produce an illegal consonant cluster
    word.sub(fr'(?<!ˈ)[{VOWELS}](?![ː̯])', '',
             exception=[f'[{OBSTRUENTS}mʍʷ]j?n', rf'[{OBSTRUENTS}]w[zs]$', '[td]r[sz]$'],
             description='Loss of unstressed vowels')

    # /ɣ/ > /ɡ/ word-initially or before voiced consonants (not including /z/)
    word.multisub(
        patterns=['^ɣ', rf'ɣ(?=[rlnm])'],
        repls=['ɡ', 'ɡ'],
        description='/ɣ/ > /ɡ/ word-initially or before sonorants'
    )

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # # /z/ > /s/ except intervocalically
    # word.sub('z', 's', exception=[rf'([{vowels}ː̩̃])z(?=ˈ?[{vowels}])'])

    # /x/ > /h/
    word.sub('x', 'h')
    # /xʷ/ > /hʷ/ > /ʍ/
    word.sub('[hx]ʷ', 'ʍ', description='/xʷ/ > /hʷ/ > /ʍ/')

    # /e/ raises to /i/ before velars or before two consonants (not before /r, h~x/)
    word.sub(fr'e(?=(ð?[kɡɣxwβ])|([{CONSONANTS}][{CONSONANTS}]))', 'i', exception=['i[rhx]'], description='/e/ raises to /i/ before certain consonants')
    word.sub('iw', 'iu̯')
    
    # Short /e/ > /ɛ/
    word.sub('e(?!ː)', 'ɛ', description='Short /e/ > /ɛ/')

    # # Final /oː/ > /a/
    # word.sub('(?<!ˈ)o$', 'a', description='Final /oː/ > /a/')

    # Final obstruent devoicing
    word.transform(finalDevoicing,
                   phones=['b', 'd', 'ɡ', 'ð', 'z'],
                   devoice_dict={'b':'b̥', 'd':'d̥', 'ɡ':'ɡ̊', 'ð':'θ', 'z':'s'},
                   description='Final obstruent devoicing'
    )

    # Regressive voicing assimilation
    word.set_rule(func=regressiveVoicingAssimilation,
                  devoice_dict=GermanicDevoiceMap(),
                  exception=[r'[bdɡʣvzʒɣʁɦ][vmnlɫrʀ]'],
                  description='Regressive voicing assimilation'
    )

    return word


Gothic = Lect(
    name = "Gothic",
    innovations = [toGothic],
)
