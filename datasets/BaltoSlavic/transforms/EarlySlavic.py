import re

from datasets.BaltoSlavic.transforms.ProtoBaltoSlavic import ProtoBaltoSlavic
from datasets.BaltoSlavic.transforms.regions import NorthSlavic, Poland, Sorbia, WestSlavic

from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, NOUN_TAG,
                                NUMERAL_TAG, VOICED_CONSONANTS, VOWELS)
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import (finalDevoicing,
                                                progressiveVoicingAssimilation,
                                                regressiveVoicingAssimilation,
                                                shiftAccent)
from phonUtils.phonUtils.segment import segment_ipa, segment_is_vowel

# (Common) Slavic accent types
ACUTE_ACCENT = "ACUTE"
NEOACUTE_ACCENT = "NEOACUTE"
CIRCUMFLEX_ACCENT = "CIRCUMFLEX"
NEOCIRCUMFLEX_ACCENT = "NEOCIRCUMFLEX"
SHORT_ACCENT = "SHORT"
UNACCENTED = "UNACCENTED"
UNKNOWN_ACCENT = "UNKNOWN"


# Regressive voicing assimilation
SLAVIC_DEVOICE_DICT = {
    'b': 'b̥',
    'd':'d̥',
    'ɟ':'ɟ̊',
    'ɡ':'ɡ̊',
    'ʣ':'ʣ̥',
    'ʤ':'ʤ̥',
    'v':'f',
    'z':'z̥',
    'ʒ':'ʒ̊',
    'ʐ':'ʐ̊',
    'ʑ':'ʑ̊',
    'ɣ':'x',
    'ʁ':'χ',
    # Modify standard devoice dict to devoice /ɦ/ to /x/ by default in Slavic instead of to /h/
    'ɦ':'x',
}

SLAVIC_VOICING_DICT = {
    'p':'b',
    't':'d',
    'k':'ɡ',
    'ʦ':'ʣ',
    'ʧ':'ʤ',
    'ʨ':'ʣ',
    'f':'v',
    's':'z',
    'ʃ':'ʒ',
    'ɕ':'ʑ',
}

SLAVIC_REGRESSIVE_DEVOICING_DICT = {
    voiced: voiceless for voiceless, voiced in SLAVIC_VOICING_DICT.items()
}

def SlavicFinalObstruentDevoicing(form, **kwargs):
    original_form = form
    form = finalDevoicing(form, **kwargs)
    if form != original_form:
        form = SlavicRegressiveVoicingAssimilation(
            form,
            devoice_dict=SLAVIC_DEVOICE_DICT,
            voicing_dict=SLAVIC_VOICING_DICT,
        )
    return form
    

def SlavicRegressiveVoicingAssimilation(form,
                                        devoice_dict: dict = SLAVIC_REGRESSIVE_DEVOICING_DICT,
                                        voicing_dict: dict = SLAVIC_VOICING_DICT,
                                        **kwargs):
    voiced = "".join(list(SLAVIC_VOICING_DICT.values()))
    return regressiveVoicingAssimilation(
        form,
        devoice_dict=devoice_dict,
        voicing_dict=voicing_dict,
        exception=[
            f'(?=[{voiced}]ʲ?[wʋvɥjrʀlɫmnɲŋ])',
        ],
        **kwargs
    )

def setRegressiveVoicingAssimilation(word, exception=[]):
    # Add exception for approximants, nasals, liquids, and /v/, which doesn't trigger assimilation but does assimilate itself
    word.set_property("devoice_dict", SLAVIC_DEVOICE_DICT, inheritable=True)
    standard_exceptions = [f'[{VOICED_CONSONANTS}]ʲ?[vʋrʀlɫmnɲŋjw]']
    exceptions = standard_exceptions + exception
    word.set_rule(
        func=SlavicRegressiveVoicingAssimilation,
        immediate=True,
        exception=exceptions,
        id='regressive voicing assimilation',
        description='Regressive voicing assimilation'
    )
    return word

def SlavicProgressiveVoicingAssimilation(form, **kwargs):
    voiced = "".join(list(SLAVIC_VOICING_DICT.values()))
    return progressiveVoicingAssimilation(
        form,
        devoice_dict=SLAVIC_DEVOICE_DICT,
        voicing_dict=SLAVIC_VOICING_DICT,
        exception=[
            f'[wʋɥjrlɫmnɲŋ]ʲ?[{voiced}]',
            f'[{VOWELS}][ː̯̃̀́̂̌]*[wʋɥjrlɫmnɲŋ{voiced}]ʲ?[{voiced}]ˈ?[{VOWELS}]',
            f'[wʋɥjrlɫmnɲŋ][{voiced}]',
            f'[{voiced}]ʲ?[wʋɥjrlɫmnɲŋ]',
        ],
        **kwargs
    )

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


def yerLoss(form: str,
            type: str,
            remove_accent: bool = False,
            syllabify_liquids: bool = True,
            compensatory_lengthening: bool = False,
            compensatory_lengthening_exceptions: list = [],
            **kwargs
            ) -> str:
    """Handles deletion of yers with subsequent syllabification of liquids and/or pitch accent shift."""
    original_form = form
    yer_accent = re.search(r'ˈ?([iu]̆)([̂̌]?)', form)
    # Skip if no yer found
    if not yer_accent:
        return form

    # Compensatory lengthening
    if compensatory_lengthening:
        segments, weak_yer_idx, strong_yer_idx = HavliksLaw(form)
        lost_yer_indices = []
        if type in ("STRONG", "ALL"):
            lost_yer_indices.extend(strong_yer_idx)
        if type in ("WEAK", "ALL"):
            lost_yer_indices.extend(weak_yer_idx)
        lost_yer_indices.sort()
        start_idx = -1
        for yer_idx in lost_yer_indices:
            for i in range(yer_idx - 1, start_idx, -1):
                if segment_is_vowel(segments[i]):
                    lengthened = re.sub(fr"([{VOWELS}][̆̃]?[̂̌̀́]?)ː?(?!̯)", r'\1ː', segments[i])
                    hyp_segments = segments[:]
                    hyp_segments[i] = lengthened
                    hyp_form = ''.join(hyp_segments)
                    violated_exception = False
                    for exc in compensatory_lengthening_exceptions:
                        if re.search(exc, hyp_form) and not re.search(exc, ''.join(segments)):
                            violated_exception = True
                            break
                    if violated_exception is False:
                        segments[i] = lengthened
                    start_idx = i
                    break
        form = ''.join(segments)

    # Loss of yers /ĭ, ŭ/ > ∅
    strong_front = strong_back = None
    weak_front = weak_back = ""
    if type in ("STRONG", "ALL"):
        strong_front = strong_back = ""
    form = TransformYers(
        form,
        type=type,
        weak_front=weak_front,
        weak_back=weak_back,
        strong_front=strong_front,
        strong_back=strong_back,
        remove_accent=True,
        **kwargs
    )

    # Syllabify liquids
    if syllabify_liquids:
        form = re.sub(rf'([^̩ː̆{VOWELS}̃̀̂̌])([rlɫ])([̀́̂̌]?)(ʲ?)([^̩ʲj{VOWELS}̃ˈ̀́̂̌])', r'\1\2̩\3\4\5', form)
        form = re.sub(r"([̀́̂̌])̩", r'̩\1', form)

    # Pitch accent/stress from lost yer
    if not remove_accent:
        yer = yer_accent.group(1)
        if "ˈ" in yer_accent.group():
            stressed_yer = True
        else:
            yer_accent = yer_accent.group(2)
            stressed_yer = False
        if yer_accent and not re.search(r'[̀́̂̌ˈ]', form):
            yer_idx = original_form.index(yer)
            # Pitch accent/stress remains on resulting syllabic liquid
            if re.search(r"[rlɫ]̩", form[yer_idx:yer_idx+2]):
                if stressed_yer:
                    form = re.sub(r"([rlɫ]̩)", r'ˈ\1', form)
                else:
                    form = re.sub(r"([rlɫ]̩)", r'\1'+yer_accent, form)
            elif re.search(r"[rlɫ]̩", form[yer_idx-1:yer_idx+1]):
                if stressed_yer:
                    form = re.sub(r"([rlɫ]̩)", r'ˈ\1', form)
                else:
                    form = re.sub(r"([rlɫ]̩)", r'\1'+yer_accent, form)
            # Else pitch accent/stress moves to next possible syllable nucleus
            else:
                if stressed_yer:
                    form = re.sub(rf'(?<![̩ː̆{VOWELS}̃])([^{VOWELS}̂̌̀́]*)([{VOWELS}])(.*$)', r'\1ˈ\2\3', form)
                else:
                    form = re.sub(rf'(?<![̩ː̆{VOWELS}̃])([^{VOWELS}̂̌̀́]*)([{VOWELS}])(.*$)', r'\1\2'+yer_accent+r'\3', form)

    return form

def deriveCommonSlavicAccent(word: Reflex):
    """Returns the Proto-Slavic accentual paradigm of the word: acute, neoacute, circumflex, short, unaccented, or unknown"""
    # syllables = syllabify(word.form)
    # nSyl = len(syllables)
    accentual_paradigm = getattr(word, "ACCENTUAL_CLASS", "")
    
    # Accentual class A: Fixed stress on stem
    # Old acute accent
    if accentual_paradigm == "A":
        return ACUTE_ACCENT
    
    # Accentual class B: stress alternates between last syllable of stem and first syllable of inflectional ending
    # Neoacute accent: Stem-stressed forms have rising tone with retention of old quantity/length of syllable
    # Forms with stress on ending have short rising tone
    elif accentual_paradigm.startswith("B"): # TODO B/C?
        return NEOACUTE_ACCENT
    
    # Accentual class C: stress alternates between first syllable of stem and ending
    # Circumflex accent if falling, else short (unsure)
    elif accentual_paradigm == "C":
        if word.matches(r"̂"):
            return CIRCUMFLEX_ACCENT
        else:
            return SHORT_ACCENT
    
    elif accentual_paradigm == "-":
        return UNACCENTED
    
    else:
        return UNKNOWN_ACCENT


def HavliksLaw(word: str) -> tuple[list, list, list]:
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
        elif re.search(rf'[{VOWELS}]', seg):
            yer_type = ['WEAK', 'STRONG']
    weak = [i for i in yers_i if yers_i[i] == 'WEAK']
    strong = [i for i in yers_i if yers_i[i] == 'STRONG']

    return segments, weak, strong


def IvsicsLaw(word):
    """Ivšić's Law: pitch accent shifted one syllable leftward when it falls on a weak yer"""
    segments, weak, _ = HavliksLaw(word)
    
    for weak_idx in weak:
        # Search for pitch accent on weak yer
        pitch_accent = re.search('[́̂̌]', segments[weak_idx])
        if pitch_accent:
            # Extract the pitch accent
            pitch_accent = pitch_accent.group()
            prev_vowel_idx = weak_idx - 1
            # Find the previous vowel segment
            while not re.search(rf'[{VOWELS}]', segments[prev_vowel_idx]):
                prev_vowel_idx -= 1
            
            # Remove the pitch accent from the current weak yer
            segments[weak_idx] = re.sub('[́̂̌]', '', segments[weak_idx])
            # Add the pitch accent to the previous vowel segment
            segments[prev_vowel_idx] = re.sub(rf'^([{VOWELS}][̆̃]*)', rf'\1{pitch_accent}', segments[prev_vowel_idx])
            break
    
    return ''.join(segments)



def toProtoSlavic(word, regions=[], **kwargs):
    word.set_stage('Proto-Slavic', add_regions=regions)
    
    # Regressive voicing assimilation
    word.transform(SlavicRegressiveVoicingAssimilation, description='Regressive voicing assimilation')
    # /tl/ > /dl/
    word.sub('tl', 'dl')

    # /jɑs/ > /is/ (uncertain?)
    word.sub(r'jɑ(́)?s', r'i\1s', description='/jɑs/ > /is/', uncertain=True)

    # First Slavic (velar) palatalization before front vowels
    word.multisub(
        patterns=[
            r'sk(?=[ieɛj])', 'ʃʧj', 
            r'(?<![ŋn])k(?=[ieɛj])', 'ʧj', 
            r'zɡ(?=[ieɛj])', 'ʒʤj',
            r'ɡ(?=[ieɛj])', 'ʤj',
            r'x(?=[ieɛj])', 'ʃj',
        ],
        repls=[
            'ʃʧ', 'ʃʧ',
            'ʧ', 'ʧ',
            'ʒʤ', 'ʒʤ',
            'ʤ', 'ʤ',
            'ʃ', 'ʃ'
        ],
        description='First Slavic palatalization: /k, ɡ, x, sk, zɡ/ > /ʧ, ʤ, ʃ, ʃʧ, ʒʤ/'
    )

    # /ʤ/ > /ʒ/
    word.sub('(?<!ʒ)ʤ', 'ʒ', description='/ʤ/ > /ʒ/')
    # /tj, dj/ > /c, ɟ/
    word.sub('dj', 'ɟ')
    word.sub('tj', 'c')

    # /ai̯/ > /ɛː/
    word.sub(r'a(́)?i̯', r'ɛ\1ː', description='/ai̯/ > /ɛː/')

    # Short /a/ > /o/
    word.sub(r'ɑ(́?)(?![ː́]|.̯)', r'o\1', description='Short /ɑ/ > /o/')
    
    # Long /aː/ shortened
    word.sub(r'ɑ(́)?ː', r'ɑ\1', description='Long /ɑː/ shortened')
    
    # Long /oː/ > /a/
    word.sub(r'o(́)?ː', r'ɑ\1', description='Long /oː/ > /ɑ/')

    # Epenthesis of /w/ before accented word-initial high back vowels
    # most likely occurs before /uː/ > /ɯː/
    word.sub('(?<!.)(?=[uɯ]ː?[̀́̂̌ˀ])', 'w', description='Epenthesis of /w/ before word-initial /u/') 
    
    # Long /uː/ unrounded to *y /ɯː/
    word.sub(r'u(́)?ː', r'ɯ\1ː', description='Long /uː/ unrounded to *y /ɯː/')

    # /ɑu̯/ > /uː/
    word.sub(r'ɑ(́)?u̯', r'u\1ː', description='/ɑu̯/ > /uː/')

    # Long /eː/ lowered to /ɛː/
    word.sub(r'e(́)?ː', r'ɛ\1ː', description='Long /eː/ lowered to /ɛː/')

    # Liquid diphthongs' shift glottalization to vocalic component: /VLˀ/ > /VˀL/
    word.sub(r'([lrmn]́?)ˀ', r'ˀ\1', description="'Sonorant diphthongs' shift glottalization to vocalic component")

    # Dybo's Law: accent shifted one syllable to the right from non-acute and onto acute syllables
    word.sub(rf'([{VOWELS}])́([ː̃]*)([^ˀ{VOWELS}]*[{VOWELS}])(?=ː?̃?ˀ)', r'\1\2\3́',
             description="Dybo's Law: accent shifted one syllable to the right from non-acute and onto acute syllables")    

    # Word-final syllables with the Balto-Slavic acute shortened
    word.sub(rf'(([{VOWELS}]̃?)ː?)ˀ$', r'\2ˀ', description='Word-final syllables with Balto-Slavic acute shortened')

    # Acute (glottalization) lost in unaccented syllables
    word.sub(rf'([{VOWELS}][ː̃]*)ˀ', r'\1', description='Acute lost in unaccented syllables')

    # Non-acuted accented syllables acquire falling pitch
    word.sub('́(?!̃?ː?ˀ)', '̂', description='Non-acuted accented syllables acquire falling pitch')
    # Acute replaces earlier (high) pitch accent on acute syllables (later becomes rising pitch in Common Slavic)
    word.sub('́(?=̃?ː?ˀ)', '', description='Acute glottalization replaces pitch accent on acute syllables')

    # /kt, ɡd/ > /k, ɡ/
    word.sub(r'([kɡ]ʲ?)[td]ʲ?', r'\1', description='/kt, ɡd/ > /k, ɡ/')

    # Second Slavic regressive (velar) palatalization before front vowels
    word.set_rule(
        patterns=[
            r'k(?=[vw]?ˈ?[ieɛj])', 'cj',
            r'ɡ(?=[vw]?ˈ?[ieɛj])', 'ɟj'
            r'x(?=[vw]?ˈ?[ieɛj])', 'ʃj'
        ],
        repls=[
            'c', 'c',
            'ɟ', 'ɟ'
            'ʃ', 'ʃ'
        ],
        exception=[
            # West Slavic does not palatalize velars across /v/, East and South Slavic do
            '[cɟʃ][vw]' if word.in_region(WestSlavic) else ''
        ],
        id='Second Slavic regressive palatalization: /k, ɡ, x/ > /c, ɟ, ʃ/',
        description='Second Slavic regressive palatalization: /k, ɡ, x/ > /c, ɟ, ʃ/'
    )

    # Palatal spirantization: /c, ɟ/ > /ʦ, ʣ/ word-initially
    word.set_rule(
        patterns=['^c(?=[vw]?[ieɛ])', '^ɟ(?=[vw]?[ieɛ])'],
        repls=['ʦ', 'ʣ'],
        id='Palatal spirantization: /c, ɟ/ > /ʦ, ʣ/ word-initially',
        description='Palatal spirantization: /c, ɟ/ > /ʦ, ʣ/ word-initially'
    )
    
    # Third Slavic (progressive) palatalization
    # Velars are palatalized following front vowels
    word.multisub(
        patterns=[
            rf'(i[́̂̌ˀː]*)k(?![{CONSONANTS}])', 'cj',
            rf'(i[́̂̌ˀː]*)ɡ(?![{CONSONANTS}])', 'ɟj'
            rf'(i[́̂̌ˀː]*)x(?![{CONSONANTS}])', 'ʃj'
        ],
        repls=[
            r'\1c', 'c',
            r'\1ɟ', 'ɟ'
            r'\1ʃ', 'ʃ'
        ],
        description='Third Slavic progressive palatalization: /k, ɡ, x/ > /c, ɟ, ʃ/'
    )
    
    # /-os/ suffix reduced to /-us/
    word.sub('o([́̂̌]?)s(?=$)', r'u\1s', description='/-os/ suffix reduced to /-us/', uncertain=True)

    # Loss of nominal/adjectival /-s/ suffix
    if word.is_pos(NOUN_TAG, ADJECTIVE_TAG, NUMERAL_TAG):
        word.sub('s$', '', description='Loss of nominal/adjectival /-s/ suffix')

    # Short /i/ and /u/ reduce to *ь /ĭ/ and *ъ /ŭ/
    word.multisub(
        patterns=['i(?![̯ː̃̆])', 'u(?![̯ː̃̆])'],
        repls=['ĭ', 'ŭ'],
        description='Short /i/ and /u/ reduce to *ь /ĭ/ and *ъ /ŭ/'
    )

    # /ei̯/ > /i/
    word.sub(r'e(́)?i̯', r'i\1', description='/ei̯/ > /i/')

    # Ruki Law: /ʃ/ > /x/ after /r/, /u/, /k/, /i/
    word.sub(rf'([ruki][́̂̌̃ːˀ]*)ʃ(?![{CONSONANTS}])', r'\1x', description='Ruki Law: /ʃ/ > /x/ after /r/, /u/, /k/, /i/')

    # Ivšić's Law
    # Pitch accent shifted one syllable leftward when it falls on a weak yer
    # Acquires rising neoacute pitch accent
    word.transform(IvsicsLaw, description="Ivšić's Law: pitch accent shifted one syllable leftward when it falls on a weak yer")

    # Meillet's law
    # Words with mobile accent paradigm lost the acute feature in the first syllable of the word, if there was one.
    # Such words consequently do not show any difference in intonation in forms where the accent is on the first syllable;
    # the pitch is always falling.
    word.set_property("accent", deriveCommonSlavicAccent(word), inheritable=True)
    if word.accent != ACUTE_ACCENT:
        word.sub(rf"(^[{CONSONANTS}ʲ]*[{VOWELS}]̃?)́", r'\1̂', description="Meillet's Law: words with mobile accent paradigm lose acute in first syllable and acquire falling tone")

    # Unaccented + non-acuted words acquire falling accent on penultimate syllable
    if not word.matches("[̀́̂̌ˀ]"):
        word.transform(shiftAccent,
                       n_syl=-2,
                       accent_ch="̂",
                       description='Formerly unaccented words acquire falling pitch accent on penultimate syllable',
                       uncertain=True
        )

    # Vowels nasalized before NC cluster
    word.multisub(
        patterns=[rf'([{VOWELS}])([̌́̂])[mnŋ](?=[{CONSONANTS}])', rf'([{VOWELS}]̆?)[mnŋ](?=[{CONSONANTS}])'],
        repls=[r'\1̃\2ː', r'\1̃'],
        use_context=True,
        syl_type='CLOSED',
        description='Vowels nasalized before NC syllable coda'
    )
    
    # /ĩ/ > /ẽ/
    word.sub('ĭ?̃', 'ẽ', description='/ĩ/ > /ẽ/')

    # *ź /zʲ/ and *ś /sʲ/ merged with /z/ and /s/
    word.multisub(
        patterns=['zʲ', 'sʲ'],
        repls=['z', 's'],
        description='*ź /zʲ/ and *ś /sʲ/ merged with /z/ and /s/'
    )
    
    # Simplification of clusters
    word.sub('ps', 's', description='Simplification of clusters')

    # Hiatus resolution
    word.multisub(
        patterns=[rf'(u[̂̌]?ː?)([{VOWELS}])(?!̯)', rf'([{VOWELS}]̃?[̂̌]?ː?)([{VOWELS}])(?!̯)'],
        repls=[r'\1w\2', r'\1j\2'],
        description='Hiatus resolution'
    )
   
    # /w/ lost in syllable onset before unaccented rounded vowels
    word.sub(r'^w(?=[uoɔ][ː̃]?($|[^̂́̌ː̃ˀ]))', '', description='Initial /w/ lost before rounded vowels')

    # /w/ > /v/
    word.sub('w', 'v', description='/w/ > /v/')

    return word


def toCommonSlavic(word, regions=[], **kwargs):
    word.set_stage('Common Slavic', add_regions=regions)
    
    # Common Slavic accentual paradigms develop from earlier Proto-(Balto)-Slavic accentual paradigms
    word.set_property("accent", deriveCommonSlavicAccent(word), inheritable=True)

    # Acute accent glottalization becomes rising pitch
    word.sub(r'(ː?)ˀ', r'̌\1', description='Glottalization in old acute syllables becomes rising pitch')

    # Addition of /j/ before word-initial front vowels
    word.sub('(?<!.)(?=[ieɛ])', 'j', description='Addition of /j/ before word-initial front vowels')

    # Liquid metathesis and vowel lengthening in syllables with rising pitch (acute/neoacute): /ǒRC/ > /RǎːC/
    if word.accent in (ACUTE_ACCENT, NEOACUTE_ACCENT):
        word.sub(rf'^(ǒ)(ː?)([rl])([^{VOWELS}̃])', r'\3ɑ̌ː\4', description='Liquid metathesis and vowel lengthening in syllables with rising pitch (acute/neoacute): /ǒRC/ > /Rɑ̌ːC/')

    # Illegal sequences
    word.add_illegal_sequence('[td]ʲ?ʦ', 'ʦ', '/tʦ, dʦ/ > /ʦ/')
    # Disallow palatalized stops before a liquid
    word.add_illegal_sequence(r'([pbtdkɡ])ʲ([rl])', r'\1\2', description='Plosives lose palatalization in clusters with liquids')

    if word.in_region(NorthSlavic):
        # East Slavic + Lechitic + Sorbian (+Czech?, i.e. East Slavic + West Slavic - Slovak)
        word.set_stage('North Slavic')

        # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
        if word.accent in (CIRCUMFLEX_ACCENT, SHORT_ACCENT):
            if word.in_region(Poland, Sorbia): # no lengthening
                word.sub(rf'^(ô)(ː?)([rl])([^{VOWELS}̃])', r'\3\1\4', description='Liquid metathesis in syllables with falling pitch (circumflex/short): /ôRC/ > /RôC/')
            else:
                word.sub(rf'^(ôː?)([rl])([^{VOWELS}̃])', r'\2\1ː\3', description='Liquid metathesis and lengthening in syllables with falling pitch (circumflex/short): /ôRC/ > /RôC/')

    # Vowels lengthen in unstressed syllables preceding weak yer

    # Paradigm leveling in nouns ending in *y: oblique form in *-enь takes over
    if word.is_pos(NOUN_TAG):
        word.sub(r'ɯ([ˀ̌]?)(ː)?$', r'e\1\2nĭ', description='Paradigm leveling in nouns ending in *y: oblique form in *-enь takes over') 

    word.end_rule(id='Second Slavic regressive palatalization: /k, ɡ, x/ > /c, ɟ, ʃ/')
    word.end_rule(id='Palatal spirantization: /c, ɟ/ > /ʦ, ʣ/ word-initially')

    return word


ProtoSlavic = Lect(
    name = "Proto-Slavic",
    ancestor=ProtoBaltoSlavic,
    innovations = [toProtoSlavic]
)

CommonSlavic = Lect(
    name = "Common Slavic",
    ancestor=ProtoSlavic,
    innovations = [toCommonSlavic]
)
