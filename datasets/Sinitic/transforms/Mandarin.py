import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import LateMiddleChinese
from histphon.reconstruction import Lect
from histphon.constants import tonemes

def MC2Mandarin(word, **kwargs):
    word.set_stage('Old Mandarin')
    word.sub('ɱ(?=j[ɑɐouʌ])', 'v', description='/ɱ/ > /v/ followed by /j/ + back vowel')
    word.sub('ɳ', 'n')
    word.sub_syl(rf'ɻ(?![${tonemes}])', 'ʒ', syl_type='ALL', description='/ɻ/ > /ʒ/')
    
    # Voiced stops become voiceless
    # Aspirated in syllables with tone 1 (level), else unaspirated
    word.multisub(
        patterns=[rf'b[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'b[ʰʱ]',
                  rf'd[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'd[ʰʱ]',
                  rf'ɡ[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'ɡ[ʰʱ]',
                  ],
        repls=['pʰ', 'p', 'tʰ', 't', 'kʰ', 'k'],
        syl_type='ALL',
        description='Voiced stops become voiceless: aspirated in syllables with tone 1 (level), else unaspirated'
    )

    word.set_stage('Modern Mandarin')
    word.sub('v', 'w')
    word.sub('ʒ', 'ʐ')
    
    return word

Mandarin = Lect(
    name = "Mandarin",
    ancestor = LateMiddleChinese,
    innovations = [MC2Mandarin]
)

Sichuanese = Lect(
    name = "Sichuanese Mandarin",
    ancestor = LateMiddleChinese,
    innovations = [MC2Mandarin]
)