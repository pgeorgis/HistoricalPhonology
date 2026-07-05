from datasets.Romance.transforms.IberoRomance.Spanish import OldSpanish, Old2MedievalSpanish
from datasets.Romance.transforms.IberoRomance.GalicianPortuguese import Portuguese
from datasets.Romance.transforms.regions import Asturias, Leon, TierradeMiranda
from histphon.constants import CONSONANTS, VOWELS
from histphon.reconstruction import Dialect, Lect, Reflex


def toModernAsturian(word: Reflex, **kwargs):
    word.set_stage("Asturian")
    
    # Unstressed /o/ > /u/
    word.sub('(?<!ˈ)o', 'u', description='Unstressed /o/ > /u/')
    
    # Epenthetic /ɣ/ added to words beginning with /w/
    word.sub('^w', 'ɣw', description='Epenthetic /ɣ/ added to words beginning with /w/')
    
    return word


def toLeonese(word: Reflex, **kwargs):
    word.set_stage("Leonese")
    
    return word


def toMirandese(word: Reflex, **kwargs):
    word.set_stage("Mirandese")

    # /Bl/ > /Bɾ/ (unsure if also in other Leonese varieties)
    word.sub(r'([bf])l', r'\1ɾ', description='Rhotacism: /l/ > /ɾ/ after labials')

    # Vowels nasalize before nasal consonants in closed syllables
    word.sub_syl(
        rf"([{VOWELS}])[nmŋ](?=[{CONSONANTS}]|$)",
        r'\1̃',
        syl_type='CLOSED',
        use_context=True,
        description='Vowels nasalize before nasal consonants in closed syllables'
    )
    
    # /ã/ > /ɐ̃/
    word.sub('ã', 'ɐ̃')

    # Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
    word.sub(r'(?<!j)ˈe(̃)?([ʎɲʃʒ])(?!$)', r'ˈe\1j\2', description='Diphthongization before /ʎ, ɲ, ʃ, ʒ/')
    # Diphthong raising
    word.sub(r'e(̃)?j(̃)?', r'ɐ\1j\2', description='Diphthong raising: /ej/ > /ɐj/')
    word.sub(r'o(̃)?j(̃)?', r'u\1j\2', description='Diphthong raising: /oj/ > /uj/')

    # Metathesis of /j, w/ following [β, ð, ɣ] (unsure if other contexts too)
    word.sub(fr'([{VOWELS}])([βðɣ])([jw])(?!ˈ)', r'\1\3\2', description='Metathesis of /j, w/')

    # Unstressed vowel reduction
    # /a/ > [ɐ]
    # /o/ > [u]
    word.multisub(
        patterns=['(?<!ˈ)a', '(?<!ˈ)o(?!u̯)', '(?<!ˈ)e'],
        repls=['ɐ', 'u', 'ɨ'],
        description='Unstressed vowel reduction'
    )

    # Loss of word-initial [ɨ]
    word.sub('^ɨ', '', description='Loss of word-initial [ɨ]')

    # /l/ darkens in syllable coda
    word.sub_syl(fr'([{VOWELS}].*)l', r'\1ɫ', description='/l/ darkens in syllable coda')

    # Borrowings from Portuguese
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # <ANGEL>
        ],
        patterns=[],
        repls=[],
        source=Portuguese,
        description='Borrowed from Portuguese'
    )

    return word


OldAsturian = Dialect(
    OldSpanish,
    name = "Old Asturian",
    regions = [Asturias],
)

OldLeonese = Dialect(
    OldSpanish,
    name = "Old Leonese",
    regions = [Leon],
)

MedievalAsturian = Lect(
    name = "Medieval Asturian",
    ancestor = OldAsturian,
    innovations = [Old2MedievalSpanish],
)

MedievalLeonese = Lect(
    name = "Medieval Leonese",
    ancestor = OldLeonese,
    innovations = [Old2MedievalSpanish],
)

Asturian = Lect(
    name = "Asturian",
    ancestor = MedievalAsturian,
    innovations = [toModernAsturian],
)

Leonese = Lect(
    name = "Leonese",
    ancestor = MedievalLeonese,
    innovations = [toLeonese],
)

Mirandese = Dialect(
    Leonese,
    name = "Mirandese",
    innovations = [toMirandese],
    regions = [TierradeMiranda],
)