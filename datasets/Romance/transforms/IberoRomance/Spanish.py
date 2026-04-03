import re

from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.IberoRomance.IberoRomance import ProtoIberianRomance
from histphon.constants import VERB_TAG, VOWELS
from histphon.reconstruction import Lect


def Iberian2Spanish(word, **kwargs):
    #OLD SPANISH
    word.set_stage('Old Spanish')
    
    # Stressed /ɔ/ > /o/ before /ʎ, ɲ/
    word.sub('ˈɔ(?=[ʎɲ])', 'ˈo', description='Stressed /ɔ/ > /o/ before /ʎ, ɲ/')

    #/o/ > /u/ before nasals in closed syllables
    word.sub_syl('ˈo(?=[nɲŋ])', 'ˈu', syl_type='CLOSED', description='/o/ > /u/ before nasals in closed syllables')

    #Resolution of adjacent sibilants
    word.sub(r'([sz])([ʦʣ])', r'\2', description='Resolution of adjacent sibilants')

    #/Nʎ/ > /ɲ/
    word.sub('[nŋ]ʎ', 'ɲ', description='/Nʎ/ > /ɲ/')

    #/v/ deleted between /i/ and unstressed vowel
    word.sub('(?<=[i])v(?=[aeɛioɔujw])', '', description='/v/ deleted between /i/ and unstressed vowel')

    #/v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aeɛioɔujwrl])b'],
        repls=['b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #Nasal place assimilation
    word.multisub(
        patterns=['n(?=[pbm])', 'n(?=[kɡxŋ])'],
        repls=['m', 'ŋ'],
        description='Nasal place assimilation'
    )

    #/eo, ɛɔ/ > /jo/
    word.sub(r'(ˈ?)[eɛ][oɔ]', r'j\1o', description='/eo, ɛɔ/ > /jo/')

    #Word-initial /j/ > /ɟ͡ʝ/
    word.sub('^j', 'ʝ', description='Word-initial /j/ > /ʝ/')

    #/sʲ, zʲ/ merged with /ʃ, z̪/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'z̪'],
        description='/sʲ, zʲ/ merged with /ʃ, z̪/',
        uncertain=True
    )

    #/ss/ > /ʃ/
    #word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    #Loss of palatalization except /lʲ/: /Cʲ/ > /Cj/ or /C/
    word.multisub(
        patterns=['(?<![rl])ʲ', 'rʲ'],
        repls=['j', 'jr'],
        description='/Cʲ/ > /Cj/ except /r/'
    )

    #Post-vocalic /ʎ/ fricativizes to /ɮ/
    word.sub('(?<=[aeɛioɔu])ʎ', 'ɮ', description='Post-vocalic /ʎ/ fricativizes to /ɮ/')
    #Assibilation: /ɮ/ > /ʒ/
    word.sub('ɮ', 'ʒ', description='Assibilation: /ɮ/ > /ʒ/')

    #Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )

    #Nasal dissimilation: /NN/ > /NR/
    word.sub(r'([mnɲŋ])[mnɲŋ]', r'\1ɾ', description='Nasal dissimilation: /NN/ > /Nɾ/')
    #word.sub('ɡn', 'ɡɾ', description='Denasalization in clusters: Cn > Cɾ') #presumably after other consonants too

    #Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['m[rɾ]', 'n[rɾ]', 'ŋ[rɾ]'],
        repls=['mbɾ', 'ndɾ', 'ŋɡɾ'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    #Vowel raising before syllable-final nasal (if not preceded by a stop or affricate): /ɔ, ɛ/ > /o, e/
    word.multisub(
        patterns=[
            r'(?<![ptkbdɡʦʣˈ])ɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣ])ˈɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣˈ])ɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣ])ˈɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))'],
        repls=[r'o', r'ˈo', r'e', r'ˈe'],
        description='Vowel raising before syllable-final nasal: /ɔ, ɛ/ > /o, e/'
    )

    #Stressed /ɛ, ɔ/ > /je, we/
    word.multisub(
        patterns=['j?ˈɛ', 'w?ˈɔ'],
        repls=['jˈe', 'wˈe'],
        description='Stressed /ɛ, ɔ/ > /je, we/'
    )

    #Final /m/ > /n/
    word.sub('m$', 'n', description='Final /m/ > /n/')

    #/f/ > /h/ in prevocalic (+ /j/) position in early Old Spanish
    word.sub_nsyl('^f(?![rw])', 'h', n_syl=1, op='>', description='Initial /f/ > /h/ in polysyllabic words except before /r, w/')

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # ANGEL <angelum>
            "bˈɛlʲlʲãː", # BEAUTIFUL.FEM <bellam>
            "bˈɛlʲlʲʊ̃ː", # BEAUTIFUL.MASC <bellum>
            "fˈaɫsʊ̃ː", # FALSE <falsum>
            "fˈiːnɛ̃ː", # END <fīnem>
            "fˈiːnʊ̃ː", # FINE <fīnum>
            "fɫˈoːrɛ̃ː", # FLOWER <flōrem>
            "frˈuːktʊ̃ː", # FRUIT <frūctum>
            "jˈuːniʊ̃ː", # JUNE <iūnium>
            "mˈɛdiʊ̃ː", # MEDIUM <medium>
            "paɫˈatiʊ̃ː", # PALACE <palatium>
            "pɫˈaŋɡɛrɛ", # WEEP <plangere>
            "pɫˈuːmãː", # FEATHER <plūmam>
            "prˈɛtiʊ̃ː", # PRICE <pretium>
        ],
        patterns=['^j', 'ɡ(?=ˈ?[eiɛɪj])', 'kt', 'll', 'ʊ$', 'tʲ', 'ʲ', rf'([{VOWELS}][ː̯]*)d'],
        repls=['ʒ', 'ʒ', 't', 'ʎ', 'o', 'ʦj', 'j', r'\1ð'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Spanish'
    )

    #Syncope of word-final /e/ after intervocalic coronal continuants + /ʦ/ (but not /ʣ/ nor plosives)
    word.sub('([aeɛioɔu][ʦθðsznrlʎʝ]|[sz]̪)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals')
    #Final /-ono/ > /-on/ (unsure: needed for <don>)
    word.sub('ono$', 'on', description='Final /-ono/ > /-on/', uncertain=True)

    #Word-final /ʎ/ > /l/
    word.sub('ʎ$', 'l', description='Word-final /ʎ/ > /l/')
    #Word-final /ʝ/ > /j/
    word.sub('ʝ$', 'j', description='Word-final /ʝ/ > /j/')

    #Diphthong simplification: /ije, ij/ > /ej, i/
    word.multisub(
        patterns=[r'ij(ˈ?)e', 'ij'],
        repls=[r'\1ej', 'i'],
        description='Diphthong simplification: /ije, ij/ > /ej, i/'
    )

    #/jt/ > /tʲ/ > /ʧ/
    word.multisub(
        patterns=['(?<=[ie])jt(?!ˈ)', '(?<![ie])jt'],
        repls=['tʲ', 'tʲ'],
        description='/jt/ > /tʲ/'
    )
    word.sub('tʲ', 'ʧ', description='/tʲ/ > /ʧ/')

    #MODERN SPANISH
    word.set_stage('Modern Spanish')

    #Unstressed /ej, ɛj/ > /i/
    word.sub('(?<!ˈ)[eɛ]j(?!$|ˈ?[aeɛioɔu])', 'i', description='Unstressed /ej, ɛj/ > /i/')
    #Unstressed /aj/ > /e/
    word.sub('(?<!ˈ)aj(?!$|ˈ?[aeɛioɔu])', 'e', description='Unstressed /aj/ > /e/')

    #Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/'
    )

    #/ɲʒ/ > /nz̪/
    word.sub('[nɲ]ʒ', 'nz̪', description='/ɲʒ/ > /nz̪/')

    #/z, ʒ/ > /s, ʃ/
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/'
    )

    #Sibilant assimilation
    #word.sub(r'(ʃ|s̪?)(ʃ|s̪?)', r'\2', description='Sibilant assimilation: /S1S2/ > /S2/')

    #/s̪/ > /θ/
    word.sub('(s̪)+', 'θ', description='/s̪/ > /θ/')

    #/ʃ/ > /x/, /s/ after /e/
    word.sub(r'(^|[^e])ʃ', r'\1x', description='/ʃ/ > /x/')
    word.sub(r'([^w]ˈ)eʃ', r'\1ex', description='/ʃ/ > /x/')
    word.sub('ʃ', 's', description='/ʃ/ > /s/ elsewhere')

    if VERB_TAG in word.pos:
        #how else to access that the verb would have had /ɛ/ > /je/ in root,
        #since distinction between /ɛ/ and /e/ would have been lost already in unstressed syllables?
        # e.g. llevar, from levare, earlier conjugated forms lievo, lievas, etc. /lj/ > /ʎ/ and influences other forms; later >llevar, llevo, llevas, etc.
        if re.match('ɫˈ?ɛ(?!ɡ)', word.etymon):
            word.sub('^lj?', 'ʎ', description='/l/-initial verbs with /e-je/ root paradigm shift /lj/ > /ʎ/ in all forms')

    #/ow/ > /o/
    word.sub('ow', 'o', description='/ow/ > /o/')

    #/ejr/ > /er/
    word.sub('ejr', 'er', description='/ejr/ > /er/')

    #/je/ > /i/ before /ʎ/ (and syllable-final /s/, example?)
    word.multisub(
        patterns=['je(?=ʎ)', 'jˈe(?=ʎ)'],
        repls=['i', 'ˈi'],
        description='/je/ > /i/ before /ʎ/'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['ɛ', 'ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/f/ > /h/ > ∅
    word.sub('(?<!^)f', '', description='/f/ deleted word-medially')
    word.sub('h', '', description='/h/ > ∅')

    #/rr, r/ > /r, ɾ/
    word.multisub(
        patterns=['rr', '(?<!^)r', 'R'], #temporarily convert double /rr/ to /R/ in order to isolate single /r/
        repls=['R', 'ɾ', 'r'],
        description='/rr, r/ > /r, ɾ/'
    )

    #Word-final /i/ > /e/
    word.sub('i$', 'e', description='Word-final /i/ > /e/')

    #Vowel inversion in certain -er verbs
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

    #Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/
    word.multisub(
        patterns=['^ʝ', '(?<=[mnɲ])ʝ'],
        repls=['ɟ͡ʝ']*2,
        description='Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/'
    )

    #Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/
    word.multisub(
        patterns=['^[ʎʝ]', '(?<=[mnɲ])[ʎʝ]', 'ʎ'],
        repls=['ɟ͡ʝ', 'ɟ͡ʝ', 'ʝ'],
        description='Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/'
    )

    return word


Spanish = Lect(
    name = "Spanish",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2Spanish]
)

Asturian = Lect(
    name = "Asturian",
    ancestor = ProtoIberianRomance,
    innovations = []
)
