from functools import lru_cache
import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from transforms.EarlySinitic import LateMiddleChinese
from histphon.reconstruction import Lect
from histphon.constants import vowels, tonemes

@lru_cache(maxsize=None)
def MC2Mandarin(word, regions=[], **kwargs):
    word.set_stage('Old Mandarin')
    word.sub('ɱ', 'v', description='/ɱ/ > /v/')
    word.sub('ɳ', 'n')
    word.sub(rf'([^{vowels}][ː̃]*|^)ɻ', 'ʒ', description='/ɻ/ > /ʒ/')
    
    # Retroflex stops and palatal affricates merge with retroflex affricates
    word.multisub(
        patterns=['[ʈʨ]', '[ɖʥ][ʰʱ]?'],
        repls=['ʈ͡ʂ', 'ɖ͡ʐʰ'],
        description='Retroflex stops and palatal affricates merge with retroflex affricates'
    )
    
    # /ɕ, ʑ/ > /ʂ/
    word.sub('[ɕʑ]', 'ʂ', description='/ɕ, ʑ/ > /ʂ/')
    
    # /ʔ/ > ∅
    word.sub('ʔ', '', description='/ʔ/ > ∅')
    
    # Voiced stops and affricates become voiceless
    # Aspirated in syllables with tone 1 (level), else unaspirated
    word.multisub(
        patterns=[rf'b[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'b[ʰʱ]',
                  rf'd[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'd[ʰʱ]',
                  rf'ɡ[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'ɡ[ʰʱ]',
                  rf'ɖ͡ʐ[ʰʱ](?=[^{tonemes}]+˦)',
                  rf'ɖ͡ʐ[ʰʱ]',
                  ],
        repls=['b̥ʰ', 'b̥', 'd̥ʰ', 'd̥', 'ɡ̊ʰ', 'ɡ̊', 'ɖ͡ʐ̥ʰ', 'ɖ͡ʐ̥'],
        syl_type='ALL',
        description='Voiced stops and affricates become voiceless: aspirated in syllables with tone 1 (level), else unaspirated'
    )
    
    # Tonal split triggered by merger of voiced with voiceless consonants
    if word.in_region('Beijing'):
        tone1 = '⁵⁵' # high level ˥ [⁵⁵]
        tone2 = '³⁵' # mid-rising ˧˥ [³⁵]
        tone3 = '²¹⁴' # falling-rising ˨˩˦ [²¹⁴]
        tone4 = '⁵¹' # high falling ˥˩ [⁵¹]
    elif word.in_region('Sichuan'):
        tone1 = '⁵⁵' # high level ˥ [⁵⁵]
        tone2 = '²¹' # low-falling ˨˩ [²¹]
        tone3 = '⁵³' # high-falling ˥˨ [⁵³]
        tone4 = '²¹³' # falling-rising ˨˩˧ [²¹³]
    else:
        raise NotImplementedError
    # Checked syllables
    # Southwestern Mandarin (Sichuan)
    if word.in_region('Sichuan'):
        word.sub_syl('(?<=̚)$', tone2, syl_type='ALL', description='Southwestern Mandarin: checked syllables acquire tone 2')
    word.multisub(
        patterns=[
            rf'(^[ptkfsɕʂxh]ʰ?[wj]?[^{tonemes}]+)˦$', # MC voiceless onset with level tone becomes Mandarin tone 1
            rf'(^[bdɡvzɖ͡ʐlɻmɱnŋw]+[̥̊]?ʰ?[wj]?[^{tonemes}]+)˦$', # MC voiced onset with level tone becomes Mandarin tone 2
            rf'(^[ptkfsɕʂxh]ʰ?[wj]?[^{tonemes}]+)˧˥$', # MC voiceless obstruent onset with rising tone becomes Mandarin tone 3
            rf'(^[bdɡvzɖ͡ʐ]+[̥̊]?ʰ?[wj]?[^{tonemes}]+)˧˥$', # MC voiced obstruent onset with rising tone becomes Mandarin tone 4
            rf'(^[lɻmɱnŋw]+[wj]?[^{tonemes}]+)˧˥$', # MC voiced sonorant onset with rising tone becomes Mandarin tone 3
            rf'˥˩$', # MC falling tone becomes Mandarin tone 4
            rf'(^[bdɡvzɖ͡ʐ]+[̥̊]?ʰ?[wj]?.+̚)$', # MC voiced obstruent onset in checked syllable becomes Mandarin tone 2
            rf'(^[lɻmɱnŋw]+[wj]?.+̚)$', # MC voiced sonorant in checked syllable becomes Mandarin tone 4
            'b̥', 'd̥', 'ɡ̊', 'ɖ͡ʐ̥'
            ],
        repls=[
            rf'\1{tone1}',
            rf'\1{tone2}',
            rf'\1{tone3}',
            rf'\1{tone4}',
            rf'\1{tone3}',
            rf'{tone4}',
            rf'\1{tone2}',
            rf'\1{tone4}',
            'p', 't', 'k', 'ʈ͡ʂ'],
        syl_type='ALL',
        description='Tonal split triggered by merger of voiced with voiceless consonants'
    )
    
    # /m/ merges with /n/ in coda
    word.sub_syl(rf'([{vowels}].*)m', r'\1n', syl_type='ALL', description='/m/ merges with /n/ in coda')
    
    # /k/ > /j/ in coda after certain vowels
    word.sub('(?<![uoi])k̚', 'j', description='/k/ > /j/ in coda')
    # Other non-nasal codas are lost
    word.sub(rf'([{vowels}].*)[^mnŋjw{vowels}{tonemes}̚]̚?([{tonemes}]*)$', r'\1\2', description='Non-sonorant codas are lost') 
    
    # /k, kʰ/ palatalize to /ʨ, ʨʰ/ before /i, j/
    word.sub('k(?=ʰ?[ij])', 'ʨ', description='/k, kʰ/ palatalize to /ʨ, ʨʰ/ before /i, j/')

    word.set_stage('Modern Mandarin')
    word.sub('v', 'w')
    word.sub('ʒ', 'ʐ')
    
    # /ɑ/ > /a/ except before /ŋ, w/
    # Sichuan: everywhere
    if not word.in_region('Sichuan'):
        word.sub('ɑ(?![ŋw])', 'a', description='/ɑ/ > /a/ except before /ŋ, w/')
    else:
        word.sub('ɑ', 'a', description='/ɑ/ > /a/')
    
    # Southeast Mandarin: /w/ > /v/ before /u/
    # else: /w/ > ∅ before /u/
    if word.in_region('Sichuan'):
        word.sub('w(?=u)', 'v', description='/w/ > /v/ before /u/')
    else:
        word.sub('w(?=u)', '', description='/w/ > ∅ before /u/')
    
    return word

Mandarin = Lect(
    name = "Mandarin",
    ancestor = LateMiddleChinese,
    innovations = [MC2Mandarin],
    regions=['Beijing']
)

Sichuanese = Lect(
    name = "Sichuanese Mandarin",
    ancestor = LateMiddleChinese,
    innovations = [MC2Mandarin],
    regions=['Sichuan']
)