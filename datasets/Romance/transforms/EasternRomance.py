from datasets.Romance.transforms.EarlyRomance import (ContinentalRomance,
                                                      ProtoRomance)
from histphon.constants import CONSONANTS, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import degeminate


def EasternRomance(word, **kwargs):
    word.set_stage('Eastern Romance')

    #/β/ > /w/ post-vocalically, > /v/ elsewhere
    word.multisub(
        patterns=[f'(?<=[{VOWELS}ː̯])β', 'β'],
        repls=['w', 'v'],
        description='/β/ > /w/ post-vocalically, > /v/ elsewhere'
    )

    # Word-final unstressed vowel lost after /w/ (?)
    word.sub(f'w[{VOWELS}]$', 'w', description='Word-final unstressed vowel lost after /w/')

    # /ʊw/ > /o/ (needed for <ploaie>)
    word.sub('ʊw', 'o', uncertain=True)

    #Initial /j/ > /ʤ/
    word.sub('^j', 'ʤ', description='Initial /j/ > /ʤ/')

    #Diphthongization of stressed /ɛ/ > /je/
    word.sub('ˈɛ(?![nm])', 'jˈe', description='Diphthongization of stressed /ɛ/ > /je/')

    #/ɪ, ɛ, ɔ, ʊ/ > /e, e, o, u/
    word.multisub(
        patterns=[
            'ˈɪ(?!.[jiɪ])', r'(ˈ.*)ɪ', rf'ɪ(?=ŋ|[^{VOWELS}]*j)',
            'ɪ', 'ɛ', 'ɔ', 'ʊ'],
        repls=['ˈe', r'\1i', 'i',
               'e', 'e', 'o', 'u'],
        description='Eastern Romance vowel shift: /ɪ, ɛ, ɔ, ʊ/ > /e~i, e, o, u/'
    )

    #Labialization lost before front vowels
    word.sub('ʷ(?=ˈ?[ieɛ])', '', description='Labialization lost before front vowels')

    #/kʷ, ɡʷ/ > /p, b/
    word.multisub(
        patterns=['kʷ', 'ɡʷ'],
        repls=['p', 'b'],
        description='Labialized velars /kʷ, ɡʷ/ become labial stops /p, b/'
    )

    #/kt, ɡn, ŋn, ks, sk/ > /pt, mn, mn, ps, ʃt/
    word.multisub(
        patterns=['kt', '[ɡŋ]n', 'ks', 'sk'],
        repls=['pt', 'mn', 'ps', 'ʃt'],
        description='/kt, ɡn, ŋn, ks, sk/ > /pt, mn, mn, ps, ʃt/'
    )

    #Velar palatalization
    word.multisub(
        patterns=['kj?(?=ˈ?[eɛiy])', 'ɡj?(?=ˈ?[eɛiy])'],
        repls=['ʧ', 'ʤ'],
        description='Velar palatalization before front vowels: /k, ɡ/ > /ʧ, ʤ/'
    )

    #Coronal palatalization
    word.multisub(
        patterns=[
            r't[jʲ]', r't(ˈ)?i',
            r'd[jʲ](?=ˈ?[uoa])', r'd[jʲ]?(ˈ?i)', r'd[jʲ](ˈ?e)',
            r's[jʲ]', r's(ˈ)?i',
            ],
        repls=[
            r'ʦ', r'ʦ\1i',
            r'ʤ', r'ʣ\1', r'ʣ\1',
            r'ʃ', r'ʃ\1i'
            ],
        description='Coronal palatalization before /i, j/: /t, d, s/ > /ʦ, ʣ~ʤ, ʃ/'
    )

    #Raising of pretonic mid vowels before nasals
    word.multisub(
        patterns=['ˈ[ɪeɛ](?=[nɲŋ])', '[ʊɔo](?=[nɲŋ])'],
        repls=['ˈi', 'u'],
        description='Raising of mid vowels before nasals'
    )
    #/a/ > /ɨ/ before single nasals
    word.sub('a(?=[mnɲŋ]([^mnɲŋ]|$))', 'ɨ', description='/a/ > /ɨ/ before single nasals')


    #Nasal place assimilation
    word.multisub(
        patterns=['[mnɲŋ](?=[pbvfm])', '[mnɲŋ](?=[tdʦʣʧʤszʃʒlr])', '[mnɲŋ](?=[kɡxŋ])'],
        repls=['m', 'n', 'ŋ'],
        description='Nasal place assimilation'
    )

    #/y/ from Greek loanwords > /u/
    word.sub('y', 'u', description='/y/ from Greek loanwords > /u/')

    #Unstressed /a/ > /ə/
    word.sub('([^ˈ])a', r'\1ə', description='Unstressed non-initial /a/ > /ə/')

    #Final /o/ > /u/
    word.sub('o$', 'u', description='Final /o/ > /u/')

    #/r/ lost between identical vowels
    word.sub(r'([aeiou])r\1(?!$)', r'\1', description='/r/ lost between identical vowels')

    #/je/ > /e/ after certain consonants
    word.sub('(?<=[r])jˈe', 'ˈe', description='/rj/ > /r/')

    #Labials palatalize /p, b, f, v/ > /pʲ, bʲ, fʲ, vʲ/
    word.multisub(
        patterns=[r'^([pbfv])j', r'^([pbfv])(?=ˈ?i)'],
        repls=[r'\1ʲ', r'\1ʲ'],
        description='Labials /p, b, f, v/ > /pʲ, bʲ, fʲ, vʲ/ word-initially before /i, j/'
    )

    # /o/ raises to /u/ before nasals + non-high vowel
    word.sub(r'o(?=[mnŋ]ˈ?[^iɨu])', 'u', description='/o/ raises to /u/ before nasal + non-high vowel')

    #Stressed mid vowels diphthongize: /e, o/ > /e̯a, o̯a/ when not followed by a high vowel in the next syllable
    word.multisub(
        patterns=['(?<!j)ˈe(?=[^aeiɨou]+[aeoə])', 'ˈo(?=[^aeiɨou]+[aeoə])'],
        repls=['e̯ˈa', 'o̯ˈa'],
        exception=['[ʧʤʦʣ](e̯ˈa|o̯ˈa)[ʧʤʦʣ]'],
        description='Stressed mid vowels diphthongize /e, o/ > /e̯a, o̯a/ when followed by a non-high vowel in next syllable'
    )

    #Intervocalic /l/ > /r/
    word.sub('(?<=[aeɛəiɨou])l(?=ˈ*[aeɛəiɨoɔu])', 'r', description='Intervocalic /l/ > /r/')

    #/pʎ, fʎ/ > /pl, fl/
    word.sub('(?<=[pf])ʎ', 'l', description='/pʎ, fʎ/ > /pl, fl/')

    #Degeminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'f', 'v', 's', 'z', 'r', 'l', 'ʎ', 'm', 'n', 'ɲ', 'j'], description='Degemination of consonants')

    #Intervocalic /b/ > /β/ > /∅/
    word.sub(r'([aeɛəiɨouyjw])b(ˈ?[aeɛəiɨouyjw])', r'\1\2', description='Intervocalic /b/ > /β/ > /∅/')

    #Resolution of hiatus
    word.sub(r'ə(ˈ)?([aeɛo])', r'\1\2', description='Resolution of hiatus')

    #/er/ > /ar/ in closed syllables
    word.sub_syl('er', 'ar', syl_type='CLOSED', description='/er/ > /ar/ in closed syllables')

    # /kj/ > /ʦ/ (what were intermediate steps?)
    word.sub('kj', 'ʦ')

    return word

def ERomance2Aromanian(word, **kwargs):
    word.set_stage('Aromanian')
    
    # /a/ epenthesis before word-initial /r/
    word.sub('^r', 'ar', description='/a/ epenthesis before word-initial /r/')

    #/mn, mj/ > /ɲ/ (within a syllable)
    word.sub_syl('m[nj]', 'ɲ', syl_type='ALL', description='/mn, mj/ > /ɲ/')

    #Palatalized labials /pʲ, bʲ, fʲ/ > /c, ɟ, ç/
    word.multisub(
        patterns=['pʲ', 'bʲ', 'fʲ'],
        repls=['c', 'ɟ', 'ç'],
        description='Palatalized labials /pʲ, bʲ, fʲ/ > /c, ɟ, ç/'
    )

    #/vʲ/ > /j~v/
    word.sub('vʲ(?=ˈ?i)', 'j', description='/vʲ/ > /j/')
    word.sub('vʲ', 'v', description='/vʲ/ > /v/')

    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['k', 'ɡ'],
        description='/c, ɟ/ > /k, ɡ/'
    )

    #/ʧ/ > /ʦ/ before front vowels /i, e/
    word.sub('ʧ(?=ˈ?[ie])', 'ʦ', description='/ʧ/ > /ʦ/ before front vowels /i, e/')

    #/a, ə/ > /i/ after /ʎ/
    word.sub('(?<=ʎ)[aə]', 'i', description='/a, ə/ > /i/ after /ʎ/')

    #Word-initial /ɨ/ deletes
    word.sub('^ɨ', '', description='Word-initial /ɨ/ deletes')

    #Word-final /e/ > /i/
    word.sub('e$', 'i', description='Word-final /e/ > /i/')

    #/awi/ > /aj/
    word.sub('awi', 'aj')

    # /u̯/ > /v/
    word.sub('u̯', 'v')

    #Syncope of final /u/, except where this would cause a final consonant cluster
    word.sub('u$', '', exception=['[^ˈaeəiɨou̯]{2,}$', '[ʦʣ]$'], description='Syncope of final /u/, except where this would cause a final consonant cluster')

    return word

def ERomance2Romanian(word, **kwargs):
    word.set_stage('Romanian')

    #Vowel backing: when preceded by a labial consonant and followed by a back vowel in the next syllable
    #/e/ > /ə/ and /e̯a/ > /e/
    word.multisub(
        patterns=[r'(?<=[pbfvm])(ˈ)?e(?=[^aeiɨou̯]+[aou])', r'(?<=[pbfvm])e̯ˈa(?=[^aeiɨou]+[aou])'],
        repls=[r'\1ə', 'e'],
        description='/e/ > /ə/ and /e̯a/ > /e/ when preceded by a labial and followed by a back vowel in the next syllable'
    )

    #Loss of palatalization:
    #/Cʲ/ > /Cj, C/
    word.multisub(
        patterns=['ʲe̯', 'ʲ(?=ˈ?i)', '(?<=v)ʲ', 'ʲ'],
        repls=['j', '', '', 'j'],
        description='Loss of palatalization: /Cʲ/ > /Cj, C/'
    )

    #/ʎ/ > /j/, except after /p, f/
    word.sub('(?<![pf])ʎ+j?', 'j', description='/ʎ/ > /j/')

    #/jə/ > /je/
    word.sub('(?<![ʧʤʦʣʃj])jə', 'je', description='/jə/ > /je/')

    #/ʣ, ʤ/ > /z, ʒ/
    word.multisub(
        patterns=['ʣ', '(?<!n)ʤ(?!ˈ?i)'],
        repls=['z', 'ʒ'],
        description='Spirantization: /ʣ, ʤ/ > /z, ʒ/'
    )

    #/Vu/ > /Vw/
    word.sub('(?<=[aeiɨou])u(?!̯)', 'w', description='Diphthongization: /Vu/ > /Vw/')

    #Loss of final /u/, except where this causes a cluster of 3 or more consonants, or certain clusters of 2 consonants
    word.sub('u$', '', exception=['[^aeəiɨou]{3,}$', '[^aeəiɨou̯]r$'], description='Loss of final /u/')

    #/i/ > /ɨ/ before nasals in complex coda
    word.sub(rf'i([mnɲŋ][{CONSONANTS}])(?=$|[{CONSONANTS}])', r'ɨ\1', description='/i/ > /ɨ/ before nasals in complex coda')

    #Final /i, j/ palatalizes preceding consonant
    word.sub('(?<![aeiɨou])[ij]$', 'ʲ', description='Final /i, j/ palatalizes preceding consonant')

    #Nasal cluster simplification: /mnj/ > /mj/
    word.sub('mnj', 'mj', description='Nasal cluster simplification')

    #Word-initial, unstressed /i/ > /ɨ/
    word.sub('^i', 'ɨ', description='Word-initial, unstressed /i/ > /ɨ/')

    #/ɨ/ > /ɨj/ before /n/ and a front vowel
    word.sub('ɨ(?=nˈ?[ie])', 'ɨj', description='/ɨ/ > /ɨj/ before /n/ and a front vowel')

    return word

ProtoEasternRomance = Lect(
    name = "Proto-Eastern Romance",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, EasternRomance] # TODO: maybe change Continental into a region
)

Romanian = Lect(
    name = "Romanian",
    ancestor = ProtoEasternRomance,
    innovations = [ERomance2Romanian]
)

IstroRomanian = Lect(
    name = "Istro-Romanian",
    ancestor = ProtoEasternRomance,
    innovations = [ERomance2Romanian]
)

MeglenoRomanian = Lect(
    name = "Megleno-Romanian",
    ancestor = ProtoEasternRomance,
    innovations = []
)

Aromanian = Lect(
    name = "Aromanian",
    ancestor = ProtoEasternRomance,
    innovations = [ERomance2Aromanian]
)