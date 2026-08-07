from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.IberoRomance.IberoRomance import ProtoIberianRomance, IberianSecondLenition
from datasets.Romance.transforms.IberoRomance.Spanish import toMedievalSpanish
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldCatalan
from datasets.Romance.transforms.regions import Pyrenees
from histphon.constants import VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import finalDevoicing

def NavarroAragoneseLenition(word: Reflex) -> Reflex:
    word.set_stage("Old Navarro-Aragonese")
    # Sporadic lenition of intervocalic voiceless stops: /p, t, k/ > /b, d, ɡ/
    # likely due to contact with Castilian and/or Catalan
    word.multisub(
        patterns=[
            # p > b
            f'(?<=[aeɛioɔu̯])p(?=[ˈaeɛioɔuwrɾl])',
            # t > d
            f'(?<=[aeɛioɔuw])t(?=[ˈaeɛioɔuwrɾ]|ʲˈ)',
            # k > ɡ
            f'(?<=[aeɛioɔu])k(?=[ˈaeɛioɔuwrɾ])',
        ],
        repls=[
            'b',
            'd',
            'ɡ',
        ],
        excepted_etyma=[
            "adiuːtˈaːrɛ",  # <ayutar> 'HELP' 
            "adiˈuːtoː",  # <ayuto> 'HELP-1SG' 
            "ɫˈuːpʊ̃ː",  # <lupo> 'WOLF' 
            "maːtˈuːrʊ̃ː",  # <maturo> 'MATURE' 
            "ʊmbɪlʲˈiːkʊ̃ː",  # <melico> 'NAVEL' 
            "sˈapɛrɛ",  # <saper> 'KNOW' 
            "sˈapɪs",  # <sapes> 'KNOW-2SG' 
        ],
        exception=['wdr'],
        description='Sporadic lenition of intervocalic voiceless stops: /p, t, k/ > /b, d, ɡ/'
    )
    return word


def toOldAragonese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Old Aragonese")

    # Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )
    
    # /tʲ/ > /t/
    word.sub('tʲ', 't')
    
    # /sʲ/ > /ʃ/
    word.multisub(
        patterns=['ssʲ', 'sʲ'],
        repls=['ʃʃ', 'ʃ'],
        description='/sʲ/ > /ʃ/'
    )
    # /zʲ/ > /z/
    word.sub('zʲ', 'z')
    
    # Syncope of word-final /e/ after intervocalic coronal continuants
    word.sub(fr'([{VOWELS}][ʦʣθðdszʃʒnrlʎʝ]|[sz]̪|n[td])e$', r'\1', description='Syncope of word-final /e/ after coronals')
    # Syncope of word-final /e/ after /β/
    word.sub(fr'([{VOWELS}][β])e$', r'\1', description='Syncope of word-final /e/ after /β/')

    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing') #'ʤ'

    # /ou̯/ > /o/
    word.sub('ou̯', 'o')
    # /aw/ > /a/
    word.sub('aw', 'a', description='/aw/ > /a/')
    # /ej/ > /e/ before /r/
    word.sub('ej(?=[rɾ])', 'e', description='/ej/ > /e/ before /r/')

    # /β/ > /w/ in syllable coda
    word.sub_syl(rf'([{VOWELS}].*)β', r'\1w', description='/β/ > /w/ in syllable coda')
 
    # Hiatus resolution
    word.multisub(
        patterns=['ˈae'],
        repls=['ˈa'],
        description='Hiatus resolution'
    )

    # /r, l/ are reversed in adjacent syllables
    word.sub(r'r(ˈ?[aeɛioɔu][^ˈaeɛioɔul]?)l(?!l)', r'l\1r', description='/r, l/ are reversed in adjacent syllables')

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "paɫˈatiʊ̃ː", # PALACE <palatium>
            "prˈɛtiʊ̃ː", # PRICE <pretium>
        ],
        patterns=['ɛ', 'ʊ$', 'tʲ'],
        repls=['e', 'o', 'ʦj'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Aragonese'
    )
    # Borrowings from Old Catalan/Occitan
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # ANGEL <angelum>
        ],
        source=OldCatalan,
        patterns=['ɲʤ'],
        repls=['nʤ'],
        description='Borrowed from Old Catalan'
    )

    # /r/ > /ɾ/ when not geminate, word-initial or post-nasal
    word.multisub(
        patterns=['(?<=[mnɲŋ])r', '^r', '(?<!r)r(?!r)', 'rr'],
        repls=['rr', 'rr', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial or post-nasal'
    )
    
    # Stressed /ɔ, ɛ/ diphthongize to /u̯e, i̯e/
    word.multisub(
        patterns=['ˈɔ', 'ˈɛ'],
        repls=['u̯ˈe', 'i̯ˈe'],
        description='Stressed /ɔ, ɛ/ diphthongize to /u̯e, i̯e/'
    )
    # /j/ absorbed into preceding palatal consonant
    word.sub(r'([ʤʧʒʃʎʝ])(j|i̯)', r'\1', description='/j~i̯/ absorbed into preceding palatal consonant')
    
    # /Cʎ/ > /Cl/
    word.sub(r'([pbkɡf])ʎ', r'\1l', description='/Cʎ/ > /Cl/')

    # Word-final /ʎ/ > /l/
    word.sub('ʎ$', 'l', description='Word-final /ʎ/ > /l/')
    
    # Intervocalic /j/ > /ʝ/
    word.sub(rf'([{VOWELS}])j(?=ˈ?[{VOWELS}])', r'\1ʝ', description='Intervocalic /j/ > /ʝ/')
    
    return word


def toMedievalAragonese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Medieval Aragonese")
    
    # /ʤ/ > /ʧ/
    word.sub('ʤ', 'ʧ')

    # /lj/ > /ʎ/
    word.sub('l(j|i̯)', 'ʎ', description='/lj/ > /ʎ/')

    # Postvocalic lenition of voiced stops
    word = IberianSecondLenition(word)
    
    # Final consonant cluster reduction
    # (unsure when)
    word.sub('n[td]$', 'n', description='Final consonant cluster reduction')
    
    return word


def toModernAragonese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Modern Aragonese")

    # Vowel inversion in certain -er verbs
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

    # Elision of post-tonic /ð/
    word.sub(rf'(ˈ.*)([{VOWELS}])ð(?=o)', r'\1\2', description='Elision of post-tonic /ð/')

    # Hiatus resolution
    word.multisub(
        patterns=['ˈao'],
        repls=['ˈaw'],
        description='Hiatus resolution'
    )

    return word


OldAragonese = Lect(
    name = "Old Aragonese",
    ancestor = ProtoIberianRomance,
    innovations = [toOldAragonese],
    regions=[Pyrenees]
)

MedievalAragonese = Lect(
    name = "Medieval Aragonese",
    ancestor = OldAragonese,
    innovations = [toMedievalSpanish, toMedievalAragonese],
)

ModernAragonese = Lect(
    name = "Modern Aragonese",
    ancestor = MedievalAragonese,
    innovations = [toModernAragonese]
)
