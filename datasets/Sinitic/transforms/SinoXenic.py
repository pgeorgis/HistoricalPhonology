import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import MiddleChinese

from histphon.constants import VOWELS
from histphon.reconstruction import Lect


def MC2Korean(word, **kwargs):
    word.set_stage('Sino-Korean')

    # Loss of tones
    word.sub('[¹²³⁴⁵˩˨˧˦˥]', '', description='Loss of tones')

    # Syllable-initial /ŋ/ deleted
    word.sub_syl('^ŋ', '', syl_type='ALL', description='Syllable-initial /ŋ/ deleted')

    return word

def MC2Japanese(word, reading='KAN', **kwargs):
    assert reading in {'KAN', 'GO'}
    word.set_stage('Sino-Japanese')

    # Loss of tones
    word.sub('[¹²³⁴⁵˩˨˧˦˥]', '', description='Loss of tones')
    
    # Loss of aspiration
    word.sub('[ʰʱ]', '', description='Loss of aspiration distinctions')
    
    # /ŋ/ in coda > /w̃~j̃/
    word.multisub(
        patterns=['(?<=e)ŋ', '(?<=.)ŋ'], 
        repls=['j̃', 'w̃'], 
        syl_type='CLOSED', 
        description='/ŋ/ in coda > /w̃~j̃/')
        
    # Syllable-final nasals neutralized to /ɴ/
    word.sub_syl('[mnŋɲ]$', 'ɴ', syl_type='CLOSED', description='Syllable-final nasals neutralized to /ɴ/')
    
    # EMC /p/ > /ɸ/, except after nasals (and /Q/ TODO)
    word.sub('(?<![mnŋɲɴ])p̚?', 'ɸ')
    
    # Kan-on: EMC /t, d, ʈ, ɖ/ > /t/
    # Go-on: EMC /t, ʈ/ > /t/, /d, ɖ/ > /d/
    if reading == 'KAN':
        word.sub('[tʈdɖ]̚?', 't', description='Kan-on: /t, d/ > /t/')
    elif reading == 'GO':
        word.sub('[tʈ]̚?', 't', description='Go-on: /t, ʈ/ > /t/')
        word.sub('[dɖ]̚?', 'd', description='Go-on: /d, ɖ/ > /d/')
        
    # Kan-on: /ɡ/ > /k/
    if reading == 'KAN':
        word.sub('ɡ', 'k', description='Kan-on: /ɡ/ > /k/')
        
    # EMC /ʔ/ lost
    word.sub_syl('^ʔ', '', syl_type='ALL', description='EMC /ʔ/ lost')
    
    # EMC /s, ʂ, ɕ, ʦ, ʨ/ > /s/
    word.sub('[sʂɕʦʨ]', 's', description='/s, ʂ, ɕ, ʦ, ʨ/ > /s/')
    # Kan-on: /z, ʑ, ʣ, ʤ, ʥ/ > /s/ 
    # Go-on /z, ʑ, ʣ, ʤ, ʥ/ > /z/
    if reading == 'KAN':
        word.sub('[zʑʣʤʥ]', 's', description='Kan-on: /z, ʑ, ʣ, ʤ, ʥ/ > /s/')
    elif reading == 'GO':
        word.sub('[zʑʣʤʥ]', 'z', description='Go-on: /z, ʑ, ʣ, ʤ, ʥ/ > /z/')
    
    # EMC /x~h/ > /k/
    word.sub('[xh]', 'k', description='/x~h/ > /k/')
    
    # Kan-on: EMC /ɣ/ > /k/
    # Go-on: EMC /ɣ/ > /ɡ/
    if reading == 'KAN':
        word.sub('ɣ', 'k', description='Kan-on: /ɣ/ > /k/')
    elif reading == 'GO':
        word.sub('ɣ', 'ɡ', description='Go-on: /ɣ/ > /ɡ/')

    # EMC /l/ > /r/
    word.sub('l', 'ɾ')
    
    # Kan-on: EMC initial nasals /m, n, ɲ, ŋ/ > /ᵐb, ⁿd, ⁿʣ, ᵑɡ/
    # Go-on: only EMC /ŋ/ > /ᵑɡ/
    if reading == 'KAN':
        word.multisub(
            patterns=['^m', '^n', '^ɲ', '^ŋ'],
            repls=['ᵐb', 'ⁿd', 'ⁿʣ', 'ᵑɡ'],
            syl_type='ALL',
            description='Kan-on: EMC initial nasals /m, n, ɲ, ŋ/ > /ᵐb, ⁿd, ⁿʣ, ᵑɡ/'
        )
    elif reading == 'GO':
        word.sub_syl('^ŋ', 'ɡ', syl_type='ALL', description='Go-on: EMC initial /ŋ/ > /ᵑɡ/')
    
    # Vowel epenthesis after non-nasal coda consonant in word-final syllable
    # /u/ after /a, o, u/ + C
    # /i/ after /e/ + C
    # depends after /i/ + C
    word.multisub(
        patterns=[r'([aɑæɐɛǝoɔu][ptk])̚?(?=$)', r'(e[ptk])̚?(?=$)'],
        repls=[r'\1u', r'\1i'],
        syl_type='ALL',
        use_context=True,
        description='Vowel epenthesis after non-nasal coda consonant'
    )
    
    # /ɸ/ lost between vowels
    word.sub(fr'(?=[{VOWELS}])ɸ(?=[{VOWELS}])', '', description='/ɸ/ lost between vowels')
    
    # Go-on: EMC /a~æ/ > /e/
    if reading == 'GO':
        word.sub('[aæ]', 'e', description='Go-on: /a~æ/ > /e/')
        
    # Nasal vowels denasalize
    word.sub('̃', '', description='Nasal vowels denasalize')
    
    # EMC /ɑu/ > /ɔː/ > /oː/
    word.sub('ɑ[uw]', 'oː', description='/ɑu/ > /ɔː/ > /oː/')
    # EMC /ou/ > /oː/
    word.sub('o[uw]', 'oː', description='/ou/ > /oː/')
    # EMC /(w)ej/ > /eː/
    word.sub('w?ej', 'eː', description='/(w)ej/ > /eː/')
    
    # EMC /ɑ/ > /a/
    word.sub('ɑ', 'a')
    
    # Pre-nasalized stops/affricate lose prenasalization
    word.sub('[ᵐⁿᵑ]', '', description='Pre-nasalized obstruents lose pre-nasalization')
    
    # MODERN JAPANESE
    word.set_stage('Modern Japanese')

    # /ɸ/ > /h/
    word.sub('ɸ(?![uɯ])', 'h', description='/ɸ/ > /h/ except before /u/')
    
    # /u/ > /ɯ/
    word.sub('u', 'ɯ')
    
    # /ʣ/ > /z/
    word.sub('ʣ', 'z')
    
    # Palatalization before /i, j/
    # /s/ > /ɕ/
    # /t/ > /ʨ/
    # /d/ > /ʥ/
    # /k, ɡ/ > /kʲ, ɡʲ/
    word.multisub(
        patterns=['s(?=[ij])', 
                  't(?=[ij])',
                  'd(?=[ij])',
                  r'([kɡ])(?=[ij])',
                  ],
        repls=['ɕ', 'ʨ', 'ʥ', r'\1ʲ'],
        description='Palatalization before /i, j/'
    )
    
    # Allophonic vowel nasalization preceding /ɴ/
    word.sub('(?=ɴ)', '̃', description='Allophonic vowel nasalization preceding /ɴ/')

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