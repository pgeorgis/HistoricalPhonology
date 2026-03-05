import re

from histphon.constants import VOWELS
from histphon.reconstruction import Lect


def RegressivePalatalizationAssimilation(form, mod_dict=None, exceptions=[], verbose=False):
    depalatal_dict = {
        'ɲ':'n',
        'ʎ':'l'
    }
    if mod_dict:
        for palatal in mod_dict:
            depalatal_dict[palatal] = mod_dict[palatal]

    original = form[:]

    # /CʲC/ > /CC/
    form = re.sub(rf'([^{VOWELS}ˈ̀́̂̌ː̃ʲ̯̆])ʲ([^{VOWELS}ˈ̀́̂̌ː̃̆ɲʎjʃʒɕʑʨʥcɟ̩])(?![̩̝]*ʲ)', r'\1\2', form)
    for soft, hard in depalatal_dict.items():
        form = re.sub(rf'{soft}([^{VOWELS}ˈ̀́̂̌ː̃̆ɲʎjʃʒɕʑʤʧʨʥcɟ̩])(?![̩̝]*ʲ)', rf'{hard}\1', form)

    # /CCʲ/ > /CʲCʲ/
    form = re.sub(rf'([^{VOWELS}ˈ̀́̂̌ː̃̆ʲ̩̯ɲʎjɕʑʨʥcɟv̩])([^{VOWELS}ˈ̀́̂̌ː̥̩̝̃̆̊]ʲ|ɲʎjʃʒɕʑʨʥcɟ)', r'\1ʲ\2', form)
    for soft, hard in depalatal_dict.items():
        form = re.sub(rf'{hard}([^{VOWELS}ˈ̀́̂̌ː̝̃̆]ʲ|ɲʎjʃʒɕʑʨʥcɟ)', rf'{soft}\1', form)
    # form = re.sub('nʲ', 'ɲ')
    # form = re.sub('lʲ', 'ʎ')

    # Cancel the assimilationn if it results in an illegal sequence
    for exc in exceptions:
        if re.search(exc, form):
            if not re.search(exc, original):
                return original

    if verbose and form != original:
        print(f'Applying rule: /{original}/ > /{form}/')

    return form 


def toBaltoSlavic(word, **kwargs):
    word.set_stage("Proto-Balto-Slavic")
    
    # /s/ > /z/ before voiced stops
    word.set_rule(
        patterns=[r's(?=[bdɟɡ](?![̥̊]))'],
        repls=['z'],
        immediate=True,
        description='/s/ > /z/ before voiced stops'
    )
    
    return word


ProtoBaltoSlavic = Lect(
    name = "Proto-Balto-Slavic",
    innovations = [toBaltoSlavic]
)
