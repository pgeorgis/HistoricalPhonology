from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldCatalan
from datasets.Romance.transforms.IberoRomance.IberoRomance import ProtoIberianRomance
from datasets.Romance.transforms.regions import Asturias, Castile, Leon, TierradeMiranda
from histphon.constants import VOWELS
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate


def Iberian2OldSpanish(word: Reflex, **kwargs):
    # OLD SPANISH
    if word.in_region(Castile):
        word.set_stage("Old Castilian")
    elif word.in_region(Asturias):
        word.set_stage("Old Asturian")
    elif word.in_region(Leon):
        word.set_stage("Old Leonese")
    else:
        word.set_stage('Old Spanish')
    
    # Nasal place assimilation
    word.set_rule(
        patterns=[
            r'[mnɲŋ](?=[pbβvf])',
            r'[mnɲŋ](?=[tdszʃʒ])',
            r'[mnɲŋ](?=[kɡx])',
        ],
        repls=['m', 'n', 'ŋ'],
        id='Nasal place assimilation',
        description='Nasal place assimilation',
    )
    
    # /eje/ > /ee/
    word.sub(r'(ˈ)?ej(ˈ)?e', r'\1e\2e', description='/j/ deleted between identical vowels')
    
    # Stressed /ɔ/ > /o/ before /ʎ, ɲ/
    if word.in_region(Castile):
        word.sub('ˈɔ(?=[ʎɲ])', 'ˈo', description='Stressed /ɔ/ > /o/ before /ʎ, ɲ/')

    # /o/ > /u/ before nasals in closed syllables
    word.sub_syl('ˈo(?=[nɲŋ])', 'ˈu', syl_type='CLOSED', description='/o/ > /u/ before nasals in closed syllables')

    # Resolution of adjacent sibilants
    word.sub(r'([sz])([ʦʣ])', r'\2', description='Resolution of adjacent sibilants')

    # /Nʎ/ > /ɲ/
    word.sub('[nŋ]ʎ', 'ɲ', description='/Nʎ/ > /ɲ/')

    # Nasal place assimilation
    word.multisub(
        patterns=['n(?=[pbm])', 'n(?=[kɡxŋ])'],
        repls=['m', 'ŋ'],
        description='Nasal place assimilation'
    )

    # /eo, ɛɔ/ > /jo/
    word.sub(r'(ˈ?)[eɛ][oɔ]', r'j\1o', description='/eo, ɛɔ/ > /jo/')

    # Word-initial /j/ > /ɟ͡ʝ/
    word.sub('^j', 'ʝ', description='Word-initial /j/ > /ʝ/')

    # /sʲ, zʲ/ merged with /ʃ, z̪/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'z̪'],
        description='/sʲ, zʲ/ merged with /ʃ, z̪/',
        uncertain=True
    )

    # /ss/ > /ʃ/
    # word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    # Loss of palatalization
    word.sub('ʲ', '', description='Loss of palatalization')

    # Post-vocalic /ʎ/ fricativizes to /ɮ/
    if word.in_region(Castile, Asturias):
        word.sub('(?<=[aeɛioɔu])ʎ', 'ɮ', description='Post-vocalic /ʎ/ fricativizes to /ɮ/')
        # Assibilation: /ɮ/ > /ʒ/
        word.sub('ɮ', 'ʒ', description='Assibilation: /ɮ/ > /ʒ/')
    elif word.in_region(Leon):
        # /pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/
        word.multisub(
            patterns=['^[pfk]?ʎ', 'fʎ'],
            repls=['ʧ', 'ʧ'],
            description='/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/'
        )

    # Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )
    # Asturleonese: initial /l/ > /ʎ/
    if word.in_region(Asturias, Leon):
        word.sub('^l', 'ʎ', description='Initial /l/ > /ʎ/')

    # Nasal dissimilation: /NN/ > /NR/
    word.sub(r'([mnɲŋ])[mnɲŋ]', r'\1ɾ', description='Nasal dissimilation: /NN/ > /Nɾ/')
    # word.sub('ɡn', 'ɡɾ', description='Denasalization in clusters: Cn > Cɾ') # presumably after other consonants too

    # Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['m[rɾ]', 'n[rɾ]', 'ŋ[rɾ]'],
        repls=['mbɾ', 'ndɾ', 'ŋɡɾ'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    # Stressed /ɛ, ɔ/ > /je, we/
    word.multisub(
        patterns=['j?ˈɛ', 'w?ˈɔ'],
        repls=['jˈe', 'wˈo'],
        description='Stressed /ɛ, ɔ/ > /je, wo/'
    )
    if word.in_region(Castile, Asturias):
        # then /wo/ > /we/, but not in Leonese (or at least not in Mirandese) 
        word.sub('wˈo', 'wˈe', description='/wo/ > /we/')
    # /j/ absorbed into preceding palatal consonant
    word.sub(r'([ʒʃ])j', r'\1', description='/j/ absorbed into preceding palatal consonant')
    

    # Final /m/ > /n/
    word.sub('m$', 'n', description='Final /m/ > /n/')

    if not word.in_region(Asturias, Leon):
        # /f/ > /ɸ/ in prevocalic (+ /j, w/) position in early Old Spanish
        word.sub(fr'f(?=ˈ?[{VOWELS}wj])', 'ɸ', description='Prevocalic /f/ > /ɸ/')
        # /ɸ/ > /h/ except before /w/
        word.sub('ɸ(?!w)', 'h', description='/ɸ/ > /h/')
        # /ɸw/ > /ʍ/ or [hɸ]
        word.sub('ɸw', 'ʍ', description='/ɸw/ > /ʍ/')

    # /fʎ/ > /ʎ/
    word.sub('fʎ', 'ʎ')

    # /ɲʤ/ > /nʣ/
    word.sub('[nɲ]ʤ', 'nʣ', description='/ɲʤ/ > /nʣ/')
    # /ʤ/ > /ʒ/
    word.sub('ʤ', 'ʒ')

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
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
        patterns=['^j', 'ɡ(?=ˈ?[eiɛɪj])', 'kt', 'll', 'ʊ$', 'tʲ', 'ʲ', rf'([{VOWELS}][ː̯]*)d', 'ɛ'],
        repls=['ʒ', 'ʒ', 't', 'ʎ', 'o', 'ʦj', 'j', r'\1ð', 'e'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Spanish'
    )
    # Borrowings from Old Catalan/Occitan
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # ANGEL <angelum>
        ],
        source=OldCatalan,
        patterns=['ɲʤ', 'ʤ'],
        repls=['nʒ', 'ʒ'],
        description='Borrowed from Old Catalan'
    )

    # Syncope of word-final /e/ after intervocalic coronal continuants
    word.sub('([aeɛioɔu][ʦʣθðdsznrlʎʝ]|[sz]̪)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals')
    # # Final /-ono/ > /-on/ (unsure: needed for <don>)
    # word.sub('ono$', 'on', description='Final /-ono/ > /-on/', uncertain=True)


    # Degemination of /ʣ/
    word.transform(degeminate, phones=['ʣ'], description='Degemination of /ʣ/')

    # Word-final /ʣ/ devoices to /ʦ/
    word.sub('ʣ$', 'ʦ', description='Word-final /ʣ/ devoices to /ʦ/')
    # Word-final /ʎ/ > /l/
    word.sub('ʎ$', 'l', description='Word-final /ʎ/ > /l/')
    # Word-final /ʝ/ > /j/
    word.sub('ʝ$', 'j', description='Word-final /ʝ/ > /j/')

    # /jt/ > /tʲ/ > /ʧ/
    # Not in Mirandese
    if not word.in_region(Leon):
        word.multisub(
            patterns=['(?<=[ie])jt(?!ˈ)', '(?<![ie])jt'],
            repls=['tʲ', 'tʲ'],
            description='/jt/ > /tʲ/'
        )
        word.sub('tʲ', 'ʧ', description='/tʲ/ > /ʧ/')

    # /ou̯/ > /o/
    if word.in_region(Castile, Asturias):
        word.sub('ou̯', 'o', description='/ou̯/ > /o/')

    # /ʍ/ (from earlier /fw/) reverts to /fw/
    word.sub('ʍ', 'fw', description='/ʍ/ (from earlier /fw/) reverts to /fw/')

    # /rr, r/ > /r, ɾ/
    word.multisub(
        patterns=['rr', '(?<!^)r', 'R'], # temporarily convert double /rr/ to /R/ in order to isolate single /r/
        repls=['R', 'ɾ', 'r'],
        description='/rr, r/ > /r, ɾ/'
    )
    
    return word


def Old2MedievalSpanish(word: Reflex, **kwargs):
    # MEDIEVAL SPANISH
    if word.in_region(Castile):
        word.set_stage("Medieval Castilian")
    elif word.in_region(Asturias):
        word.set_stage("Medieval Asturian")
    elif word.in_region(Leon):
        word.set_stage("Medieval Leonese")
    else:
        word.set_stage('Medieval Spanish')

    # Betacism: merger of /v/ with /b~β/
    word.multisub(
        patterns=['(^|[mn])v', 'v'],
        repls=[r'\1b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    # /tm/ > /m/
    word.sub('tm', 'm')

    # Spirantization: /ʦ, ʣ/ > /s̪, z̪/
    word.multisub(
        patterns=['ʦ', 'ʣ'],
        repls=['s̪', 'z̪'],
        description='Spirantization: /ʦ, ʣ/ > /s̪, z̪/'
    )
    
    # Divergence of Mirandese
    # NB: other Leonese varieties undergo remaining changes below
    if word.in_region(TierradeMiranda):
        return word

    # Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/'
    )

    # /s̪/ > /θ/
    word.sub('(s̪)+', 'θ', description='/s̪/ > /θ/')
    
    return word


OldSpanish = Lect(
    name = "Old Spanish",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2OldSpanish]
)

MedievalSpanish = Lect(
    name = "Medieval Spanish",
    ancestor = OldSpanish,
    innovations = [Old2MedievalSpanish]
)