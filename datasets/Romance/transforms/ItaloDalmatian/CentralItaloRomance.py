import re

from datasets.Romance.transforms.ItaloDalmatian.ItaloDalmatian import ProtoItaloDalmatian
from datasets.Romance.transforms.regions import Corsica, Italy, Sardinia
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import (degeminate,
                                                unstressedVowelReduction)


def ItaloDalmatian2Corsican(word, regions=[], **kwargs):
    word.set_stage('Corsican')

    #/ɪ, ʊ/ > /i, u/
    # except before /r/, /ɪ/ > /e/
    word.multisub(
        patterns=['ɪ(?=r)', 'ɪ', 'ʊ'],
        repls=['e', 'i', 'u'],
        description='Vowel shift: /ɪ, ʊ/ > /i~e, u/'
    )

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    # /kkj/ > /cc/
    word.multisub(
        patterns=['kkj', 'kj'],
        repls=['cc', 'c'],
        description='/kj/ > /c/'
    )
    
    # Nasal assimilation: /n/ > /ɲ/ before /c, ɟ/
    word.sub('n(?=[cɟ])', 'ɲ', description='Nasal assimilation: /n/ > /ɲ/ before /c, ɟ/')
    
    # /zj/ > /ʒ/
    word.sub('zj', 'ʒ')
    
    # Simplification of infinitive suffix
    if VERB_TAG in word.pos:
        word.sub('re$', '', description='Simplification of infinitive suffix')

    # Divergence of Sassarese + Gallurese
    if word.in_region(Sardinia):
        return word

    # Stressed /e/ lowered to /ɛ/ before /r/
    word.sub('ˈer', 'ˈɛr', description='Stressed /e/ lowered to /ɛ/ before /r/')

    # Metaphony: /ɛ, ɔ/ > /e, o/ if /i, u/ follow later in word
    word.multisub(
        patterns=['ɛ(?=.*[iu])', 'ɔ(?=.*[iu])'],
        repls=['e', 'o'],
        exception=['[eo][rnm]'],
        description='Metaphony: /ɛ, ɔ/ > /e, o/ if /i, u/ follow later in word'
    )
    # Metaphony: stressed /e, o/ > /ɛ, ɔ/ if /i, u/ NOT later in word
    word.multisub(
        patterns=['ˈe(?!.*[iu])', 'ˈo(?!.*[iu])'],
        repls=['ˈɛ', 'ˈɔ'],
        exception=['ɔl'],
        description='Metaphony: stressed /e, o/ > /ɛ, ɔ/ if /i, u/ do NOT appear later in word'
    )

    # Degemination of palatal consonants except /ʦ/
    word.transform(degeminate, phones=['ʎ', 'ɲ', 'ʃ', 'ʣ', 'c'], description='Palatal consonants de-geminate')

    return word


def SouthernCorsican(word, regions=[], **kwargs):
    word.set_stage("Southern Corsican")
    # Geminate /ll, ʎʎ/ > /ɖɖ/
    word.sub(r'(ʎʎ)|(ll)', 'ɖɖ', description='Geminate /ll, ʎʎ/ > /ɖɖ/')
    
    # /Nɟ/ > /ɲɲ/
    word.sub('[nɲŋ]ɟ', 'ɲɲ', description='/Nɟ/ > /ɲɲ/')
    
    # Final /e/ reduced to /i/
    word.sub('(?<!ˈ)e$', 'i', description='Final /e/ reduced to /i/')
    
    # /rs/ > /ss/
    word.sub('rs', 'ss')
    
    # Post-vocalic /r/ > /l/
    word.sub(rf'(?<=[{VOWELS}])r(?!r)(?=[{CONSONANTS}])', 'l', description='Post-vocalic /r/ > /l/')

    # Hiatus resolution of identical vowels
    word.set_rule(
        patterns=[rf'ˈ([{VOWELS}])\1(?!̯)'], 
        repls=[r'ˈ\1'],
        id='Hiatus resolution',
        description='Hiatus resolution'
    )

    return word

def toSassarese(word, regions=[], **kwargs):
    word.set_stage("Sassarese")

    # /ɖɖ/ > /dd/
    word.sub('ɖɖ', 'dd')
    
    # Single /ʧ/ > /ʦ/
    word.sub('(?<!ʧ)ʧ(?!ʧ)', 'ʦ')
    
    # /c/ > /ʧ/
    word.sub('c', 'ʧ')
    
    # /lt/ > /ɬt/
    word.sub('lt', 'ɬt')
    # /sk/ > /(i)x(x)/
    word.multisub(
        patterns=['^sk', 'skr', 'sk'],
        repls=['isk', 'xr', 'xx'],
        description='/sk/ > /(i)x(x)/'
    )
    
    # Partial betacism: /v/ merged with /b/ as [β] in intervocalic position
    word.sub(rf'(?<=[{VOWELS}])[vb](?=ˈ?[{VOWELS}])', 'β', description='Partial betacism: /v/ merged with /b/ as [β] in intervocalic position')
    # [β] then lost before unstressed vowels (not after /ɔ~o/ seemingly)
    word.sub('(?<![ɔo])β(?!ˈ)', '', description='[β] elided before unstressed vowels')
    
    return word

def ItaloDalmatian2StandardItalian(word, regions=[], **kwargs):
    word.set_stage('Standard Italian')

    #/ɪ, ʊ/ > /e, o/ in unstressed syllables
    #/ɪ/ > /i/ in posttonic, non-final syllables
    word.multisub(
        patterns=[r'(ˈ.+)ɪ(?=.*[aeɛiɪoɔuʊ])', 'ɪ', 'ʊ'],
        repls=[r'\1i', 'e', 'o'],
        description='Vowel shift: /ɪ, ʊ/ > /e~i, o/'
    )
    
    # /ʝ/ > /ʤ/
    word.sub('ʝ', 'ʤ')

    #Italian Lenition
    def ItalianLenition(form, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}):
        original = form[:]
        #Iterate through word and count syllables and record indices of vowels and stress
        vowels_i = []
        stressed_i = []
        for i in range(len(form)):
            ch = form[i]
            if ch in ['a', 'e', 'ɛ', 'i', 'o', 'ɔ', 'u', 'ˌ']:
                if ch == 'ˌ':
                    vowels_i.append(i-1)
                else:
                    vowels_i.append(i)
            if ch == "ˈ":
                stressed_i.append(i+1)
        try:
            stressed_i = stressed_i[0]
        except IndexError:
            vowel_i = vowels_i[0]
            stressed_i = vowel_i
            print(f'Warning: form /{form}/ has no marked stress: defaulting to first vowel: /{original[:vowel_i]}ˈ{original[vowel_i:]}/')

        for target, reflex in lenition_dict.items():
            # Lenition:
            # - between stressed and unstressed /a/: /p, t, k, b/ > /b, d, ɡ, v/
            form = re.sub(f'(?<!ˈ)a{target}(?=ˈa)', f'a{reflex}', form)
            form = re.sub(f'(?<=ˈ)a{target}(?=a)', f'a{reflex}', form)

        #- after unstressed /a/, before stressed /o/
        #    /k/
        form = re.sub('(?<!ˈ)akˈo', 'aɡˈo', form)

        #- after unstressed/a/, before stressed /e/
        #    /t/
        form = re.sub('(?<!ˈ)atˈe', 'adˈe', form)

        #- after stressed /a/, followed by /r/
        #   /t/
        form = re.sub('(?<=ˈ)atr', 'adr', form)

        #- after stressed /i, e, u/, followed by unstressed /a/
        form = re.sub(r'ˈ([iue])ka', r'ˈ\1ɡa', form)

        #- after stressed vowel (/e/, others?), followed by /r/: /ɡ/ > /j/
        form = re.sub('(?<=ˈ[aeɛioɔu])ɡ(?=r)', 'j', form)

        #Paroxytone rules only
        if len(vowels_i) >= 2:
            if vowels_i[-2] == stressed_i: #stressed vowel index equals index of penultimate vowel
                form = re.sub('ˈako', 'ˈaɡo', form)

            #Proparoxytones rules only
            # elif vowels_i[-3] == stressed_i: #stressed vowel index equals index of antepenultimate vowel


        return form

    word.transform(ItalianLenition, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}, description='Italian sporadic VC(r)V lenition')

    #Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables (not after /ʧ, ʤ/)
    word.sub_syl('(?<![ʧʤ])ˈɔ', 'wˈɔ', syl_type='OPEN', description='Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables')
    word.sub_syl('(?<![ʧʤ])ˈɛ', 'jˈɛ', syl_type='OPEN', description='Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables')

    #/au̯/ > /ɔ/
    word.sub('au̯', 'ɔ', description='/au̯/ > /ɔ/')

    #Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/
    word.multisub(
        patterns=['ˈaw', 'aw'],
        repls=['ˈɔ', 'u'],
        description='Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    #Vowel raising before palatals: /o/ > /u/
    word.multisub(
        patterns=['o(?=[jʎɲ])'],
        repls=['u'],
        description='Vowel raising before palatals: /o/ > /u/'
    )

    return word

Italian = Lect(
    name = "Italian",
    ancestor = ProtoItaloDalmatian,
    innovations = [ItaloDalmatian2StandardItalian],
    regions = [Italy]
)

Corsican = Lect(
    name = "Corsican",
    ancestor = ProtoItaloDalmatian,
    innovations = [ItaloDalmatian2Corsican],
    regions = [Corsica]
)

Gallurese = Lect(
    name = "Gallurese",
    ancestor = Corsican,
    innovations = [SouthernCorsican],
    regions = [Sardinia]
)

Sassarese = Lect(
    name = "Sassarese",
    ancestor = Corsican,
    innovations = [SouthernCorsican, toSassarese],
    regions = [Sardinia]
)
