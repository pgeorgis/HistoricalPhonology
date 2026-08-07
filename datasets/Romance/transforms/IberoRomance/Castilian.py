import re

from datasets.Romance.transforms.EarlyRomance import Latin
from datasets.Romance.transforms.IberoRomance.Spanish import OldSpanish, toMedievalSpanish
from datasets.Romance.transforms.regions import Castile
from histphon.constants import VERB_TAG
from histphon.reconstruction import Dialect, Lect, Reflex


def Medieval2ModernCastilian(word: Reflex, **kwargs):
    # MODERN CASTILIAN SPANISH
    word.set_stage('Modern Castilian')

    # Unstressed /ej, ɛj/ > /i/
    word.sub('(?<!ˈ)[eɛ]j(?!$|ˈ?[aeɛioɔu])', 'i', description='Unstressed /ej, ɛj/ > /i/')
    # Unstressed /aj/ > /e/
    word.sub('(?<!ˈ)aj(?!$|ˈ?[aeɛioɔu])', 'e', description='Unstressed /aj/ > /e/')
    # /ae/ > /e/
    word.sub('ae', 'e')
    # /iw/ > /ju/
    word.sub(r'(ˈ?)iw', r'j\1u', description='/iw/ > /ju/')


    # /ʃ/ > /x/, /s/ after /e/
    word.sub(r'(^|[^e])ʃ', r'\1x', description='/ʃ/ > /x/')
    word.sub(r'([^w]ˈ)eʃ', r'\1ex', description='/ʃ/ > /x/')
    word.sub('ʃ', 's', description='/ʃ/ > /s/ elsewhere')

    if VERB_TAG in word.pos:
        # how else to access that the verb would have had /ɛ/ > /je/ in root,
        # since distinction between /ɛ/ and /e/ would have been lost already in unstressed syllables?
        # e.g. llevar, from levare, earlier conjugated forms lievo, lievas, etc. /lj/ > /ʎ/ and influences other forms; later >llevar, llevo, llevas, etc.
        if re.match('ɫˈ?ɛ(?!ɡ)', word.etymon):
            word.sub('^lj?', 'ʎ', description='/l/-initial verbs with /e-je/ root paradigm shift /lj/ > /ʎ/ in all forms')

    # /i̯e/ > /i/ before /ʎ/ (and syllable-final /s/, example?)
    word.multisub(
        patterns=['(j|i̯)e(?=ʎ)', '(j|i̯)ˈe(?=ʎ)'],
        repls=['i', 'ˈi'],
        description='/i̯e/ > /i/ before /ʎ/'
    )

    # /f/ > /h/ > ∅
    word.sub('h', '', description='/h/ > ∅')

    # Word-final /i/ > /e/
    word.sub('i$', 'e', description='Word-final /i/ > /e/')

    # Vowel inversion in certain -er verbs
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

    # Further learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "lʲˈiːneãː", # LINE <līneam>,
        ],
        source=Latin,
        patterns=[
            '̃',
            'ː',
            'lʲ',
        ],
        repls=[
            '',
            '',
            'l',
        ],
        description='Learned borrowing from Latin'
    )

    # Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/
    word.multisub(
        patterns=['^ʝ', '(?<=[mnɲ])ʝ'],
        repls=['ɟ͡ʝ']*2,
        description='Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/'
    )

    # Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/
    word.multisub(
        patterns=['^[ʎʝ]', '(?<=[mnɲ])[ʎʝ]', 'ʎ'],
        repls=['ɟ͡ʝ', 'ɟ͡ʝ', 'ʝ'],
        description='Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/'
    )

    return word


OldCastilian = Dialect(
    OldSpanish,
    name = "Old Castilian",
    regions = [Castile],
)

MedievalCastilian = Lect(
    name = "Medieval Castilian",
    ancestor = OldCastilian,
    innovations = [toMedievalSpanish],
)

ModernCastilianSpanish = Lect(
    name = "Modern Standard Castilian Spanish",
    ancestor = MedievalCastilian,
    innovations = [Medieval2ModernCastilian],
)
