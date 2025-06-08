from collections import defaultdict
import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Lect
from histphon.constants import vowels, obstruents, consonants
from phonUtils.phonTransforms import finalDevoicing, regressiveVoicingAssimilation

def toGothic(word, pos='', regions=[], **kwargs):
    word.set_stage('East Germanic', add_regions=regions)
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

    # Loss of unstressed short vowels, except where this would produce an illegal consonant cluster
    word.sub(fr'(?<!ˈ)[{vowels}](?![ː̯])', '',
             exception=[f'[{obstruents}mʍʷ]j?n'],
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
    word.sub(fr'e(?=(ð?[kɡɣxwβ])|([{consonants}][{consonants}]))', 'i', exception=['i[rhx]'], description='/e/ raises to /i/ before certain consonants')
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
    devoice_map = defaultdict(lambda x: x+'̥')
    devoice_map['ɡ'] = 'ɡ̊'
    devoice_map['ɣ'] = 'ɣ̊'
    word.set_rule(func=regressiveVoicingAssimilation,
                  devoice_dict=devoice_map,
                  exception=[r'[bdɡʣvzʒɣʁɦ][vmnlɫrʀ]'],
                  description='Regressive voicing assimilation'
    )

    return word

Gothic = Lect(
    name = "Gothic",
    innovations = [toGothic],
)