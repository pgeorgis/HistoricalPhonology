import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.segment import segment_ipa
from phonUtils.syllables import syllabify
from phonUtils.phonTransforms import regressiveVoicingAssimilation
from histphon.constants import VOICED_CONSONANTS
from histphon.reconstruction import Lect, Region
from transforms.ProtoBaltoSlavic import ProtoSlavic

# Regressive voicing assimilation
slavic_devoice_dict = {
    'b': 'b̥',
    'd':'d̥',
    'ɡ':'ɡ̊',
    'ʣ':'ʣ̥',
    'ʤ':'ʤ̥',
    'v':'f',
    'z':'z̥',
    'ʒ':'ʒ̊',
    'ʐ':'ʐ̊',
    'ɣ':'x',
    'ʁ':'χ',
    # Modify standard devoice dict to devoice /ɦ/ to /x/ by default in Slavic instead of to /h/
    'ɦ':'x',
}
slavic_voicing_dict = {
    'p':'b',
    't':'d',
    'k':'ɡ',
    'f':'v',
    's':'z',
    'ʃ':'ʒ',
}
def SlavicRegressiveVoicingAssimilation(form, **kwargs):
    return regressiveVoicingAssimilation(
        form,
        devoice_dict=slavic_devoice_dict,
        voicing_dict=slavic_voicing_dict,
        **kwargs
    )

def HavliksLaw(word):
    """Havlík's law describes the pattern in which weak and strong yers occur. 
    Counting from the last yer in a word, the final yer is weak, 
    the previous yer is strong, the previous yer is weak, etc., 
    until a full vowel is reached, and then the pattern is started 
    again with alternating weak then strong yers."""

    segments = segment_ipa(word)
    yers_i = {i:None for i, seg in enumerate(segments) if re.search('̆', seg)} # short diacritic, only found with yers
    yer_type = ['WEAK', 'STRONG']
    for i in range(len(segments)-1, -1, -1):
        seg = segments[i]
        if i in yers_i:
            yers_i[i] = yer_type[0]
            yer_type.reverse()
        elif re.search('[aeɛiɨoɔu]', seg):
            yer_type = ['WEAK', 'STRONG']
    weak = [i for i in yers_i if yers_i[i] == 'WEAK']
    strong = [i for i in yers_i if yers_i[i] == 'STRONG']

    return segments, weak, strong

def TransformYers(form, weak_front='', weak_back='', strong_front=None, strong_back=None, type='ALL', remove_accent=False, exc=None, exc_repl=None):
    original = form[:]
    segments, weak, strong = HavliksLaw(form)

    def remove_accents(seg):
        return re.sub('[̀́̂̌ˈ]', '', seg)

    def replace_yers(segments, i, front_repl, back_repl, remove_accent=False):
        if remove_accent:
            segments[i] = remove_accents(segments[i])
        if re.search('ĭ', segments[i]):
            segments[i] = re.sub('ĭ', front_repl, segments[i])
        elif re.search('ŭ', segments[i]):
            segments[i] = re.sub('ŭ', back_repl, segments[i])
        return segments

    if type in ('WEAK', 'STRONG'):
        if type == 'WEAK':
            assert weak_front is not None
            assert weak_back is not None
            for i in weak:
                segments = replace_yers(segments, i, weak_front, weak_back, remove_accent)
                
        else: # type == 'STRONG'
            assert strong_front is not None
            assert strong_back is not None
            for i in strong:
                segments = replace_yers(segments, i, strong_front, strong_back, remove_accent)
    
    elif type == 'ALL':
        assert strong_front is not None
        assert strong_back is not None
        # weak needed?
        for i in weak+strong:
            segments = replace_yers(segments, i, strong_front, strong_back, remove_accent)

    elif type == 'FRONT':
        assert strong_front is not None
        for i in weak+strong:
            if remove_accent:
                segments[i] = remove_accents(segments[i])
            if re.search('ĭ', segments[i]):
                segments[i] = re.sub('ĭ', strong_front, segments[i])
    
    elif type == 'BACK':
        assert strong_back is not None
        for i in weak+strong:
            if remove_accent:
                segments[i] = remove_accents(segments[i])
            if re.search('ŭ', segments[i]):
                segments[i] = re.sub('ŭ', strong_back, segments[i])

    else:
        raise ValueError(f'Error: type must be one of {"WEAK", "STRONG", "FRONT", "BACK", "ALL"}, not "{type}"!')
    
    form = ''.join(segments)

    if exc:
        assert exc_repl
        for exc, repl in zip(exc, exc_repl):
            if re.search(exc, form):
                if not re.search(exc, original):
                    form = re.sub(exc, repl, form)
    return form

def RegressivePalatalizationAssimilation(form, mod_dict=None, exception=[], verbose=False):
    depalatal_dict = {
        'ɲ':'n',
        'ʎ':'l'
    }
    if mod_dict:
        for palatal in mod_dict:
            depalatal_dict[palatal] = mod_dict[palatal]

    original = form[:]

    # /CʲC/ > /CC/
    form = re.sub(r'([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃ʲ̯̆])ʲ([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆ɲʎjʃʒɕʑʨʥcɟ])(?!ʲ)', r'\1\2', form)
    for soft, hard in depalatal_dict.items():
        form = re.sub(rf'{soft}([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆ɲʎjʃʒɕʑʤʧʨʥcɟ])(?!ʲ)', rf'{hard}\1', form)

    # /CCʲ/ > /CʲCʲ/
    form = re.sub(r'([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆ʲ̩̯ɲʎjʦʣʃʒɕʑʤʧʨʥcɟv])([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̥̃̆̊]ʲ|ɲʎjʃʒɕʑʨʥcɟ)', r'\1ʲ\2', form)
    for soft, hard in depalatal_dict.items():
        form = re.sub(rf'{hard}([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆]ʲ|ɲʎjʃʒɕʑʨʥcɟ)', rf'{soft}\1', form)
    # form = re.sub('nʲ', 'ɲ')
    # form = re.sub('lʲ', 'ʎ')

    # Cancel the assimilationn if it results in an illegal sequence
    for exc in exception:
        if re.search(exc, form):
            if not re.search(exc, original):
                return original

    if verbose and form != original:
        print(f'Applying rule: /{original}/ > /{form}/')

    return form 

def AccentualParadigm(form):
    """Returns the Proto-Slavic accentual paradigm of the word: acute, neoacute, circumflex, short, unaccented, or unknown"""
    syllables = syllabify(form)
    nSyl = len(syllables)

    # Unaccented: no pitch accent or glottalization
    if not re.search('[̀́̂̌ˀ]', form):
        #print(f"WARNING: /{form}/ has no pitch accent")
        return 'UNACCENTED'
    
    # Circumflex: long falling pitch, or falling pitch on a yer
    elif re.search('̂ː|̆̂', form):
        return 'CIRCUMFLEX'
    
    # (Old) Short: short falling pitch
    elif re.search('̂(?!ː)', form):
        return 'SHORT' 
    
    # (Old) Acute: glottalization
    elif re.search('ˀ', form):
        return 'ACUTE'

    # Neoacute: rising pitch
    elif re.search('̌', form):
        return 'NEOACUTE'
    
    else:
        return 'UNKNOWN'


def toCommonSlavic(word, pos='', regions=[], **kwargs):
    word.set_stage('Common Slavic', add_regions=regions)
    word.accent = AccentualParadigm(word.form)

    # Acute accent glottalization becomes rising pitch
    word.sub(r'(ː?)ˀ', r'̌\1', description='Glottalization in old acute syllables becomes rising pitch')

    # TODO: is Ivšić's law needed? could specify Proto-Slavic neoacute forms with original medial circumflex accent and apply Ivšić's law to yield neoacute

    # Monophthongization of diphthongs /aj, (j)aw, ej/ > /eː, u, i/
    word.sub('aj', 'eː', 'Monophthongization: /aj/ > /eː/')
    word.sub('j?aw', 'u', 'Monophthongization: /(j)aw/ > /u/')
    word.sub('ej', 'i', 'Monophthongization: /ej/ > /i/')

    # Addition of /j/ before word-initial front vowels
    word.sub('(?<!.)(?=[ieɛa])', 'j', description='Addition of /j/ before word-initial front vowels')

    word.multisub(patterns=['k[td]ʲ', 'ɡ[td]ʲ'], repls=['c', 'ɟ'], description='/kt, ɡd/ > /c, ɟ/')

    # Liquid metathesis and vowel lengthening in syllables with rising pitch (acute/neoacute): /ǒRC/ > /RǎːC/
    if word.accent in ('ACUTE', 'NEOACUTE'):
        word.sub(r'^(ǒ)(ː?)([rl])([^aeɛioɔuỹ])', r'\3ǎː\4', description='Liquid metathesis and vowel lengthening in syllables with rising pitch (acute/neoacute): /ǒRC/ > /RǎːC/')

    # Illegal sequences
    word.add_illegal_sequence('[td]ʲ?ʦ', 'ʦ', '/tʦ, dʦ/ > /ʦ/')
    # Disallow palatalized stops before a liquid
    word.add_illegal_sequence(r'([pbtdkɡ])ʲ([rl])', r'\1\2', description='Plosives lose palatalization in clusters with liquids')

    # Palatalization before front vowels <i, ь, e, ę, ě> /i, ĭ, e, ẽ, ɛː/
    word.set_rule(patterns=['([^aeɛioɔuỹˈʲːjʃʒcɟʤʨʥɲʂʐ])(?=ˈ?[ieɛ])'], repls=[r'\1ʲ'], id='palatalization', description='Palatalization before front vowels')

    word.multisub(patterns=['k[td]ʲ', 'ɡ[td]ʲ'], repls=['c', 'ɟ'], description='/kt, ɡd/ > /c, ɟ/')

    # Set regressive voicing assimilation constraint
    # Add exception for approximants, nasals, liquids, and /v/, which doesn't trigger assimilation but does assimilate itself
    word.devoice_dict = slavic_devoice_dict
    word.set_rule(
        func=SlavicRegressiveVoicingAssimilation,
        immediate=True,
        exception=[f'[{VOICED_CONSONANTS}]ʲ?[vʋrlɫmnɲŋjw]'],
        id='regressive voicing assimilation',
        description='Regressive voicing assimilation'
    )

    if word.in_region('North Slavic'):
        # East Slavic + Lechitic + Sorbian (+Czech?, i.e. East Slavic + West Slavic - Slovak)
        word.set_stage('North Slavic')

        # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
        if word.accent == 'CIRCUMFLEX' or word.accent == 'SHORT':
            if word.in_region('Lechitic-Sorbian'): # no lengthening
                word.sub(r'^(ô)(ː?)([rl])([^aeɛioɔuỹ])', r'\3\1\4', description='Liquid metathesis in syllables with falling pitch (circumflex/short): /ôRC/ > /RôC/')
            else:
                word.sub(r'^(ôː?)([rl])([^aeɛioɔuỹ])', r'\2\1ː\3', description='Liquid metathesis and lengthening in syllables with falling pitch (circumflex/short): /ôRC/ > /RôC/')

    return word


# Define regions
NorthSlavic = Region(name = 'North Slavic')
# TODO: can make Southeast/Southwest Slavic into regions within South Slavic?
# TODO: can make Czech/Slovak as region within West Slavic?

CommonSlavic = Lect(
    name = "Common Slavic",
    ancestor=ProtoSlavic,
    innovations = [toCommonSlavic]
)