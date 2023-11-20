import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import MiddleChinese
from histphon.reconstruction import Lect

def MC2Korean(word, **kwargs):
    word.set_stage('Sino-Korean')

    # Loss of tones
    word.sub('[¹²³⁴⁵˩˨˧˦˥]', '', description='Loss of tones')

    # Syllable-initial /ŋ/ deleted
    word.sub_syl('^ŋ', '', syl_type='ALL', description='Syllable-initial /ŋ/ deleted')

    return word

def MC2Japanese(word, **kwargs):
    word.set_stage('Sino-Japanese')

    # Loss of tones
    word.sub('[¹²³⁴⁵˩˨˧˦˥]', '', description='Loss of tones')

    # Syllable-final nasals neutralized to /ɴ/
    word.sub_syl('[mnŋɲ]$', 'ɴ', syl_type='CLOSED', description='Syllable-final nasals neutralized to /ɴ/')

    # Syllable-initial /ŋ/ > /ɡ/
    word.sub_syl('^ŋ', 'ɡ', syl_type='ALL', description='Syllable-initial /ŋ/ > /ɡ/')

    return word

def MC2Vietnamese(word, **kwargs):
    word.set_stage('Sino-Vietnamese')

    #/p, pʰ, t~d/ > /ɓ, f, ɗ/
    #/tʰ/ remains the same
    word.multisub(
        patterns=['pʰ', 'p(?!̚)', '[td](?![ʰ̚])'],
        repls=['f', 'ɓ', 'ɗ'],
        description='Vietnamese sound changes: /p, pʰ, t~d/ > /ɓ, f, ɗ/'
    )

    # Syllable-final nasals neutralized to /ɴ/
    #word.sub_syl('[mnŋɲ](?=[˩˨˧˦˥ˀ]*$)$', 'ŋ͡m', syl_type='CLOSED', description='Syllable-final nasals neutralized to /ɴ/')

    return word

SinoKorean = Lect(
    name = "Sino-Korean",
    ancestor = MiddleChinese,
    innovations = [MC2Korean]
)

SinoJapanese = Lect(
    name = "Sino-Japanese",
    ancestor = MiddleChinese,
    innovations = [MC2Japanese]
)

SinoVietnamese = Lect(
    name = "Sino-Vietnamese",
    ancestor = MiddleChinese,
    innovations = [MC2Vietnamese]
)