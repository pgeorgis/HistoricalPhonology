import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Reflex, Lect
from histphon.constants import vowels, consonants, obstruents, sonorants 
from phonUtils.phonTransforms import finalDevoicing

def toGothic(word, pos='', regions=[], **kwargs):
    word = Reflex(word, pos=pos)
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
    
    # Loss of unstressed short vowels, except where this would produce an illegal consonant cluster
    word.sub(fr'(?<!ˈ)[{vowels}](?![ː̯])', '', 
             exception=[f'[{obstruents}]n'],
             description='Loss of unstressed vowels')

    # /ɣ/ > /ɡ/ word-initially or before voiced consonants (needs to include /z/)
    word.multisub(
        patterns=['^ɣ', rf'ɣ(?=[rlnmz])'],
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
    
    # /e/ raises to /i/ before velars
    word.sub('e(?=[kɡɣx])', 'i', description='/e/ raises to /i/ before velars')
    
    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'z'], description='Final obstruent devoicing')
    
    return word

Gothic = Lect(
    name = "Gothic",
    innovations = [toGothic],
)