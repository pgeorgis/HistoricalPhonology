import re

from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.ItaloDalmatian.ItaloDalmatian import ProtoItaloDalmatian
from datasets.Romance.transforms.ItaloDalmatian.SouthernItaloRomance import ProtoSouthernItaloRomance
from datasets.Romance.transforms.regions import Corsica, Italy, NorthSardinia, Sassari, Tuscany
from histphon.constants import CONSONANTS, INFINITIVE_TAG, VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import (degeminate,
                                                unstressedVowelReduction)

def toCentralItaloRomance(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Proto-Central Italo-Romance")
    
    return word


def toCorsican(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Corsican')

    if not word.in_region(NorthSardinia):
        word = word.loan_from(
            etyma=[
                "adiuːtˈaːrɛ",  # <aiutare> 'HELP'
                "adiˈuːtoː",  # <aiuto> 'HELP-1SG'
            ],
            source=ProtoSouthernItaloRomance,
            description='Borrowed from Southern Italo-Romance',
        )
    
    if word.in_region(NorthSardinia):
        word.sub('rs', 'ss')
        word.sub('rn', 'rr')

        # Post-vocalic /r/ > /l/
        word.sub(rf'(?<=[{VOWELS}])r(?!r)(?=[{CONSONANTS}])', 'l', description='Post-vocalic /r/ > /l/')

    # Taravian + Sassari vocalism
    # Proto-Romance /ɛ, ɔ, ɪ, ʊ/ > /e, o, ɛ, ɔ/
    if word.in_region(Sassari):
        word.multisub(
            patterns=['ˈɛ', 'ˈɔ', 'ˈɪ', 'ˈʊ'],
            repls=['ˈe', 'ˈo', 'ˈɛ', 'ˈɔ'],
            description='Sassari vocalism: /ɛ, ɔ, ɪ, ʊ/ > /e, o, ɛ, ɔ/'
        )
    # /ɪ, ʊ/ > /i, u/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['i', 'u'],
        description='/ɪ, ʊ/ > /i, u/'
    )

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    # Final unstressed /o/ > /u/
    word.sub('(?<!ˈ)o$', 'u', description='Final unstressed /o/ > /u/')

    # /kkj/ > /cc/
    word.multisub(
        patterns=['kkj', 'kj'],
        repls=['cc', 'c'],
        description='/kj/ > /c/'
    )
    
    # Nasal assimilation: /n/ > /ɲ/ before /c, ɟ/
    word.sub('n(?=[cɟ])', 'ɲ', description='Nasal assimilation: /n/ > /ɲ/ before /c, ɟ/')
    
    # Simplification of infinitive suffix
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        word.sub('re$', '', description='Simplification of infinitive suffix')

    # Divergence of Sassarese + Gallurese
    if word.in_region(NorthSardinia):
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

    # Degemination of palatal consonants except /ʦ, ʃʃ/
    word.transform(degeminate, phones=['ʎ', 'ɲ', 'ʣ', 'c'], description='Palatal consonants de-geminate')

    return word


def toSouthernCorsican(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Southern Corsican")
    # Geminate /ll, ʎʎ/ > /ɖɖ/
    word.sub(r'(ʎʎ)|(ll)', 'ɖɖ', description='Geminate /ll, ʎʎ/ > /ɖɖ/')
    
    # /Nɟ/ > /ɲɲ/
    word.sub('[nɲŋ]ɟ', 'ɲɲ', description='/Nɟ/ > /ɲɲ/')
    
    # Final /e/ reduced to /i/
    word.sub('(?<!ˈ)e$', 'i', description='Final /e/ reduced to /i/')
    
    # # Post-vocalic /r/ > /l/
    # word.sub(rf'(?<=[{VOWELS}])r(?!r)(?=[{CONSONANTS}])', 'l', description='Post-vocalic /r/ > /l/')

    # Hiatus resolution of identical vowels
    word.set_rule(
        patterns=[rf'ˈ([{VOWELS}])\1(?!̯)'], 
        repls=[r'ˈ\1'],
        id='Hiatus resolution',
        description='Hiatus resolution'
    )

    # Degeminate /ʣ/
    word.transform(degeminate, phones=['ʣ'], description='Degeminate /ʣ/')

    return word

def toSassarese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Sassarese")

    # /ɖɖ/ > /dd/
    word.sub('ɖɖ', 'dd')
    
    # Single /ʧ/ > /ʦ/
    word.sub('(?<!ʧ)ʧ(?!ʧ)', 'ʦ')
    
    # /c/ > /ʧ/
    word.sub('c', 'ʧ')
    # /ɟ/ > /ʤ/
    word.sub('ɟ', 'ʤ')
    
    # /ls/ > /lts/ > /lʦ/
    word.sub('ls', 'lʦ', description='/ls/ > /lts/ > /lʦ/')
    # /lʦ/ > /ʦʦ/
    word.sub('lʦ', 'ʦʦ')
    
    # /ld, lt, st/ > /ɮd, ɬt/
    word.sub('ld', 'ɮd')
    word.sub('lt', 'ɬt')
    word.sub('st', 'ɬt')
    # /sk/ > /(i)x(x)/
    word.multisub(
        patterns=['^sk', 'skr', 'sk'],
        repls=['isk', 'xr', 'xx'],
        description='/sk/ > /(i)x(x)/'
    )
    
    # Intervocalic /l/ > /r/
    word.sub(rf'([{VOWELS}])l(?=ˈ?[{VOWELS}])', r'\1r', description='Intervocalic /l/ > /r/')
    # /VlC/ > /VjC/
    word.sub(rf'([{VOWELS}])l(?=[{CONSONANTS}])', r'\1j', description='/VlC/ > /VjC/')
    
    # Partial betacism: /v/ merged with /b/ as [β] in intervocalic position
    word.sub(rf'(?<=[{VOWELS}])[vb](?=ˈ?[{VOWELS}])', 'β', description='Partial betacism: /v/ merged with /b/ as [β] in intervocalic position')
    # [β] then lost before unstressed vowels (not after /ɔ~o/ seemingly)
    word.sub('(?<![ɔo])β(?!ˈ)', '', description='[β] elided before unstressed vowels')

    # Intervocalic /p, t, k/ > /bb, dd, ɡɡ/ adjacent to stressed vowel
    word.multisub(
        patterns=[
            f'(?<=[{VOWELS}])p(?=ˈ)',
            f'(?<=[{VOWELS}])t(?=ˈ)',
            f'(?<=[{VOWELS}])k(?=ˈ)',
            f'(?<=ˈ[{VOWELS}])p(?=[{VOWELS}])',
            f'(?<=ˈ[{VOWELS}])t(?=[{VOWELS}])',
            f'(?<=ˈ[{VOWELS}])k(?=[{VOWELS}])',
        ],
        repls=[
            'bb',
            'dd',
            'ɡɡ',
            'bb',
            'dd',
            'ɡɡ',
        ],
        description='Intervocalic /p, t, k/ > /bb, dd, ɡɡ/ adjacent to stressed vowel'
    )
    # Medial /m/ geminates (adjacent to stressed vowel)
    word.sub(rf'([^m])m(?![{CONSONANTS}]|$)', r'\1mm', exception=[f'(?<!ˈ)[{VOWELS}]mm(?!ˈ)'], description='Medial /m/ geminates')

    return word

def toStandardItalian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Standard Italian')

    word = word.loan_from(
        etyma=[
            "adiuːtˈaːrɛ",  # <aiutare> 'HELP'
            "adiˈuːtoː",  # <aiuto> 'HELP-1SG'
        ],
        source=ProtoSouthernItaloRomance,
        description='Borrowed from Southern Italo-Romance',
    )

    # /ɪ, ʊ/ > /e, o/ in unstressed syllables
    # /ɪ/ > /i/ in posttonic, non-final syllables
    word.multisub(
        patterns=[r'(ˈ.+)ɪ(?=.*[aeɛiɪoɔuʊ])', 'ɪ', 'ʊ'],
        repls=[r'\1i', 'e', 'o'],
        description='Vowel shift: /ɪ, ʊ/ > /e~i, o/'
    )

    # Italian Lenition
    def ItalianLenition(form, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}):
        original = form[:]
        # Iterate through word and count syllables and record indices of vowels and stress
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

        # - after unstressed /a/, before stressed /o/
        #    /k/
        form = re.sub('(?<!ˈ)akˈo', 'aɡˈo', form)

        # - after unstressed/a/, before stressed /e/
        #    /t/
        form = re.sub('(?<!ˈ)atˈe', 'adˈe', form)

        # - after stressed /a/, followed by /r/
        #   /t/
        form = re.sub('(?<=ˈ)atr', 'adr', form)

        # - after stressed /i, e, u/, followed by unstressed /a/
        form = re.sub(r'ˈ([iue])ka', r'ˈ\1ɡa', form)

        # - after stressed vowel (/e/, others?), followed by /r/: /ɡ/ > /j/
        form = re.sub('(?<=ˈ[aeɛioɔu])ɡ(?=r)', 'j', form)

        # Paroxytone rules only
        if len(vowels_i) >= 2:
            if vowels_i[-2] == stressed_i: # stressed vowel index equals index of penultimate vowel
                form = re.sub('ˈako', 'ˈaɡo', form)

            # Proparoxytones rules only
            # elif vowels_i[-3] == stressed_i: # stressed vowel index equals index of antepenultimate vowel


        return form

    word.transform(
        ItalianLenition,
        lenition_dict={
            'b':'v',
            'p':'b',
            't':'d',
            'k':'ɡ'
        },
        description='Italian sporadic VC(r)V lenition'
    )

    # /j/ deletes before /r/
    word.sub('j(?=r)', '', description='/j/ deletes before /r/')

    # Stressed /ɔ, ɛ/ > /u̯ɔ, i̯ɛ/ in open syllables (not after /ʧ, ʤ/)
    # Seems to only occur in words with penultimate stress
    if word.count_syllables() >= 2:
        word.multisub(
            patterns=[
                fr'(?<![ʧʤ])ˈɔ(?=[^{VOWELS}]((?<!r)r)?[{VOWELS}]$)',
                fr'(?<![ʧʤ])ˈɛ(?=[^{VOWELS}]((?<!r)r)?[{VOWELS}]$)'
            ],
            repls=[
                'u̯ˈɔ',
                'i̯ˈɛ'
            ],
            # syl_type='OPEN',
            # use_context=True,
            description='Stressed /ɔ, ɛ/ > /u̯ɔ, i̯ɛ/ in open syllables'
        )

    # /au̯/ > /ɔ/
    word.sub('au̯', 'ɔ', description='/au̯/ > /ɔ/')

    # Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/
    word.multisub(
        patterns=['ˈaw', 'aw'],
        repls=['ˈɔ', 'u'],
        description='Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/'
    )

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "au̯tˈʊmnʊ̃ː",  # <autunno> 'AUTUMN'
        ],
        patterns=[
            'ʊ$',
            'ʊ',
            'mn',
        ],
        repls=[
            'o',
            'u',
            'nn',
        ],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Italian',
    )

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    # Vowel raising before palatals: /o/ > /u/
    word.multisub(
        patterns=['o(?=[ʎɲ])'],
        repls=['u'],
        description='Vowel raising before palatals: /o/ > /u/'
    )

    return word

ProtoCentralItaloRomance = Lect(
    name = "Proto-Central Italo-Romance",
    ancestor = ProtoItaloDalmatian,
    innovations = [toCentralItaloRomance],
    regions = [Italy],
)

StandardItalian = Lect(
    name = "Italian",
    ancestor = ProtoCentralItaloRomance,
    innovations = [toStandardItalian],
    regions = [Tuscany]
)

Corsican = Lect(
    name = "Corsican",
    ancestor = ProtoCentralItaloRomance,
    innovations = [toCorsican],
    regions = [Corsica]
)

Gallurese = Lect(
    name = "Gallurese",
    ancestor = Corsican,
    innovations = [toSouthernCorsican],
    regions = [NorthSardinia]
)

Sassarese = Lect(
    name = "Sassarese",
    ancestor = Corsican,
    innovations = [toSouthernCorsican, toSassarese],
    regions = [Sassari]
)
