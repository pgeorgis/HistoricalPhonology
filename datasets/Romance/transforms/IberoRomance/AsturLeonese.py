from datasets.Romance.transforms.IberoRomance.Spanish import OldSpanish, toMedievalSpanish
from datasets.Romance.transforms.IberoRomance.GalicianPortuguese import EuropeanPortuguese
from datasets.Romance.transforms.regions import Asturias, Leon, TierradeMiranda
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Dialect, Lect, Reflex


def toModernAsturian(word: Reflex, **kwargs):
    word.set_stage("Asturian")

    # /ʝ/ deleted after /i/
    word.sub('iʝ', 'i', description='/ʝ/ deleted after /i/')
    
    # Post-tonic /o/ > /u/ (not in verb endings)
    if not word.is_pos(VERB_TAG):
        word.sub(r'(ˈ.+)o', r'\1u', description='Post-tonic /o/ > /u/')
    
    # Epenthetic /ɣ/ added to words beginning with /w/
    word.sub('^(w|u̯)', r'ɣ\1', description='Epenthetic /ɣ/ added to words beginning with /w~u̯/')
    
    # Intervocalic /ð/ deleted following stressed vowels
    word.sub(
        rf'(ˈ[{VOWELS}])ð([{VOWELS}])',
        r'\1\2',
        exception=[rf'([{VOWELS}])\1', '[ei]a', 'uo'],
        description='Intervocalic /ð/ deleted',
    )
    # Final /ð/ deleted
    word.sub('ð$', '', description='Final /ð/ deleted')
    
    # Final /n/ > /ŋ/
    word.sub('n$', 'ŋ', description='Final /n/ > /ŋ/')
    
    return word


def toLeonese(word: Reflex, **kwargs):
    word.set_stage("Modern Leonese")

    # /aj/ > /ej/
    word.sub('aj', 'ej')

    # Final /ð/ deleted
    word.sub('ð$', '', description='Final /ð/ deleted')

    # Epenthetic /ɣ/ added to words beginning with /w/
    word.sub('^(w|u̯)', r'ɣ\1', description='Epenthetic /ɣ/ added to words beginning with /w~u̯/')

    # Final /n/ > /ŋ/
    word.sub('n$', 'ŋ', description='Final /n/ > /ŋ/', uncertain=True)

    # /nj/ > /ɲ/
    word.sub('n(i̯|j)', 'ɲ', description='/nj/ > /ɲ/')

    # Unstressed /e~i, o~u/ neutralize to /ɪ, ʊ/
    word.multisub(
        patterns=['(?<!ˈ)[ei](?!.?̯)', '(?<!ˈ)[ou](?!.?̯)'],
        repls=['ɪ', 'ʊ'],
        description='Unstressed /e~i, o~u/ neutralize to /ɪ, ʊ/'
    )
    
    return word


def toMirandese(word: Reflex, **kwargs):
    word.set_stage("Mirandese")

    # /iw/ > /i/
    word.sub('iw', 'i')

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
    word.sub(r'(^|[^j̯])ˈe(̃)?([ʎɲʃʒ])(?!$)', r'\1ˈe\2j\3', description='Diphthongization before /ʎ, ɲ, ʃ, ʒ/')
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
    
    # Unstressed /ɨ/ > /u/ adjacent to labials
    word.multisub(
        patterns=[r'(?<![ˈʎ])ɨ(?=[bβpfm](?!j))',
                  rf'([pbβfm]ɾ?)ɨ(?!$|[ʎɾ]|([^{VOWELS}]*ˈi))',
                  ],
        repls=[
            'u',
            r'\1u',
            ],
        description='Unstressed /ɨ/ > /u/ adjacent to labials',
        uncertain=True,
    )

    # /l/ darkens in syllable coda
    word.sub_syl(fr'([{VOWELS}].*)l', r'\1ɫ', description='/l/ darkens in syllable coda')

    # Borrowings from Portuguese
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # <ANGEL>
            "wˈiːlʲlʲãː", # <TOWN>
        ],
        patterns=['^v'],
        repls=['b'],
        source=EuropeanPortuguese,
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
    innovations = [toMedievalSpanish],
)

MedievalLeonese = Lect(
    name = "Medieval Leonese",
    ancestor = OldLeonese,
    innovations = [toMedievalSpanish],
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