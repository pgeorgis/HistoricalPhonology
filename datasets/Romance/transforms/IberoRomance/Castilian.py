import re

from datasets.Romance.transforms.IberoRomance.Spanish import OldSpanish, Old2MedievalSpanish
from datasets.Romance.transforms.regions import Castile
from histphon.constants import VERB_TAG
from histphon.reconstruction import Dialect, Lect, Reflex


def Medieval2ModernCastilian(word: Reflex, **kwargs):
    # MODERN CASTILIAN SPANISH
    word.set_stage('Modern Castilian')

    # Intervocalic /j/ strengthens to /ʝ/
    word.sub('(?<=[aeɛioɔu])j(?=ˈ?[aeɛioɔu])', 'ʝ', description='Intervocalic /j/ strengthens to /ʝ/')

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

    # /ej/ > /e/ before /r~ɾ/
    word.sub('ej(?=[rɾ])', 'e', description='/ej/ > /e/ before /r~ɾ/')

    # /je/ > /i/ before /ʎ/ (and syllable-final /s/, example?)
    word.multisub(
        patterns=['je(?=ʎ)', 'jˈe(?=ʎ)'],
        repls=['i', 'ˈi'],
        description='/je/ > /i/ before /ʎ/'
    )

    # Remaining /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['ɛ', 'ɔ'],
        repls=['e', 'o'],
        description='/ɛ, ɔ/ > /e, o/'
    )

    # /f/ > /h/ > ∅
    word.sub('h', '', description='/h/ > ∅')

    # Word-final /i/ > /e/
    word.sub('i$', 'e', description='Word-final /i/ > /e/')

    # Vowel inversion in certain -er verbs
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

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
    innovations = [Old2MedievalSpanish],
)

ModernCastilianSpanish = Lect(
    name = "Modern Standard Castilian Spanish",
    ancestor = MedievalCastilian,
    innovations = [Medieval2ModernCastilian],
)
