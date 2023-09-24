from collections import defaultdict
import argparse, os, re
from reconstruction import Word, Lect, Region, load_reconstruction_file, test_forms
from phonUtils.segment import segment_ipa
from phonUtils.syllables import syllabify, countMorae
from phonUtils.phonTransforms import finalDevoicing, shiftStress, devoice_dict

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
    form = re.sub(r'([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃ʲ̆])ʲ([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆ɲʎjʃʒɕʑʨʥcɟ])(?!ʲ)', r'\1\2', form)
    for soft, hard in depalatal_dict.items():
        form = re.sub(rf'{soft}([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆ɲʎjʃʒɕʑʤʧʨʥcɟ])(?!ʲ)', rf'{hard}\1', form)

    # /CCʲ/ > /CʲCʲ/
    form = re.sub(r'([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆ʲ̩ɲʎjʦʣʃʒɕʑʤʧʨʥcɟ])([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆]ʲ|ɲʎjʃʒɕʑʨʥcɟ)', r'\1ʲ\2', form)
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


# Change standard devoice dict to devoice /ɦ/ to /x/ by default in Slavic instead of to /h/
devoice_dict['ɦ'] = 'x'

def RegressiveVoicingAssimilation(form, devoice_dict=devoice_dict, exception=[], verbose=False):

    original = form[:]
    voicing_dict = {devoice_dict[p]:p for p in devoice_dict}
    all_voiced = devoice_dict.keys()
    voiced_str = ''.join(all_voiced)
    all_voiceless = devoice_dict.values()
    voiceless_str = ''.join(all_voiceless)

    # Voiced C1, voiceless C2
    for voiced, voiceless in devoice_dict.items():
        form = re.sub(rf'{voiced}(?=ʲ?[{voiceless_str}])', voiceless, form)

    # Voiceless C1, voiced C2
    for voiceless, voiced in voicing_dict.items():
        form = re.sub(rf'{voiceless}(?=ʲ?[{voiced_str}])', voiced, form)

    # Cancel the assimilationn if it results in an illegal sequence
    for exc in exception:
        if re.search(exc, form):
            if not re.search(exc, original):
                return original

    if verbose and form != original:
        print(f'Applying rule: /{original}/ > /{form}/')
    
    return form

def SlovakRhythmicRule(form):
    # Rhythmic rule: shorten syllable when the preceding syllable is also long
    syllables = {}
    for pattern, label in zip(['([ɪʊ]̯)ˈ?[aeɛo)]', '[aeɛiou]ː', '[rɫ]̩ː', '(?<![ɪʊ]̯)(^|[^ˈ])[aeɛiou](?!ː)'], ['long', 'long', 'long', 'short']):
        for match in re.finditer(pattern, form):
            start = match.start()
            end = match.end()
            group = match.group()
            syllables[(start, end)] = group, label
    syllabic_i = sorted(list(syllables.keys()))
    if len(syllabic_i) > 1:
        adjust = 0
        shorten_dict = {'aː':'a', 'eː':'e', 'ɛ':'ɛː', 'iː':'i', 'oː':'o', 'uː':'u', 'ʊ̯o':'o', 'ɪ̯a':'a', 'ɪ̯ɛ':'ɛ', 'ɪ̯u':'u'}
        for i in range(len(syllabic_i)-1,0,-1):
            start, end = syllabic_i[i]
            group, label = syllables[(start, end)]
            if label == 'long':
                if syllables[syllabic_i[i-1]][1] == 'long':
                    form = form[:start] + shorten_dict[group] + form[end:]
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

class SlavicWord(Word):
    def __init__(self, word, pos):
        super().__init__(word, pos)
        self.accent = AccentualParadigm(word)

def toCommonSlavic(word, pos='', regions=[], **kwargs):
    word = SlavicWord(word, pos=pos)
    word.set_stage('Common Slavic')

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
    # Add exception for /v/, which doesn't trigger assimilation but does assimilate itself
    word.set_rule(func=RegressiveVoicingAssimilation, immediate=True, exception=['[bdɡʣʤʥzʒɣɦ]ʲ?[vʋ]'], id='regressive voicing assimilation', description='Regressive voicing assimilation')

    if 'North Slavic' in regions:
        # East Slavic + Lechitic + Sorbian (+Czech?, i.e. East Slavic + West Slavic - Slovak)
        word.set_stage('North Slavic')

        # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
        if word.accent == 'CIRCUMFLEX' or word.accent == 'SHORT':
            if 'Lechitic-Sorbian' in regions: # no lengthening
                word.sub(r'^(ô)(ː?)([rl])([^aeɛioɔuỹ])', r'\3\1\4', description='Liquid metathesis in syllables with falling pitch (circumflex/short): /ôRC/ > /RôC/')
            else:
                word.sub(r'^(ôː?)([rl])([^aeɛioɔuỹ])', r'\2\1ː\3', description='Liquid metathesis and lengthening in syllables with falling pitch (circumflex/short): /ôRC/ > /RôC/')

    return word

def toEastSlavic(word, regions=[], **kwargs):
    word.set_stage('East Slavic')

    # /ɲ, ʎ/ merged with /nʲ, lʲ/
    word.multisub(
        patterns=['ɲ', 'ʎ'],
        repls=['nʲ', 'lʲ'],
        description='Proto-Slavic /ɲ, ʎ/ merged with Common Slavic /nʲ, lʲ/'
    )

    # Pitch accent becomes stress accent
    word.sub(r'(.)([̃̆])?[́̀̂̌](̃)?', r'ˈ\1\2\3', description='Pitch accent becomes stress accent')

    # Loss of vowel length, becomes stress in unaccented words (unsure)
    if word.accent == 'UNACCENTED':
        word.sub(r'([aæɑɐeɛəiɨɪoɔɵuʊʉ])ː(?!.*ˈ)', r'ˈ\1ː', description='Long vowels acquire stress in unaccented words')

    word.sub('ː', '', description='Loss of vowel length')

    # Simplification of some word-final clusters
    word.set_rule(
        patterns=[r'[pbtdkɡ]ʲ?(mʲ?)$'], 
        repls=[r'\1'], 
        priority=0, 
        description='Simplification of some word-final clusters')

    # Fleeting vowel epenthesis to resolve illegal sequences 
    word.set_rule(
        patterns=[r'(ˈ)?(.*)([^ˈaæɑɐeɛəiɨɪoɔɵuʊʉlɫrsʲ̆ː̀́̂̌])(ʲ?)(ˈ?)([mnɲlɫr]ʲ?)(?=$|[^ˈaæɑɐeɛəiɨɪoɔɵuʊʉsʲ̆ː̀́̂̌])'],
        repls=[r'\2\3ˈo\6'],
        immediate=True,
        priority=1,
        description='Fleeting vowel epenthesis: /CC#, CCC/ > /CˈoC#, CˈoCC/'
    )

    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation, 
        immediate=False, 
        exception=['[pbkɡ]ʲ[rnm]ʲ', '[pbm]ʲ[^aæɑɐeɛəiɨɪoɔɵuʊʉjˈ]', '[ɦxwŋʂʐɫ]ʲ', '[szʃʒ]ʲ[fv]ʲ', '[td]ʲ[kɡ]', 'rʲ[tdʦʣ]'], 
        priority=2,
        id='regressive palatalization assimilation',
        description='Regressive palatalization assimilation'
    )

    # Pleophony: (R = /r/ or /l/)
    # CoRC > CoRoC
    # CeRC > CeReC
    word.sub(r'([^aeɛioɔuỹ])ʲ?(ˈ)?([o])([r])ʲ?([^ˈaeɛioɔuỹʲ])', r'\1\3\4\2\3\5', description='Pleophony: CorC > CoroC')
    word.sub(r'([^aeɛioɔuỹ])ʲ?([eɛ])([r])ʲ?([^ˈaeɛioɔuỹʲ])', r'\1\2\3ʲ\2\4', description='Pleophony: CerC > CerʲeC')
    word.sub(r'([^aeɛioɔuỹ])ʲ?(ˈ)?([aeɛo])([lɫ])ʲ?([^ˈaeɛioɔuỹʲ])', r'\1oɫ\2o\5', description='Pleophony: CalC~CelC~ColC > ColoC')

    # Palatal assibilation
    word.sub('c(?=[ieɛ])', 'ʨ', description='Palatal assibilation')

    # Loss of weak yers /ĭ, ŭ/
    word.transform(TransformYers, type='WEAK', remove_accent=True, description='Loss of weak yers /ĭ, ŭ/ > ∅')

    # Unaccented words without stress get stress accent on penultimate syllable (unsure)
    if not re.search('ˈ', word.form):
        word.transform(shiftStress, n_syl=-2, description='Unaccented words acquire stress on penultimate syllable')

    # Diphthongs with strong yers /ĭj, ŭj/ > /ij/
    word.sub('[iu]̆j', 'ɨj', description='Contraction of diphthongs with strong yers /ĭj, ŭj/ > /ij/')

    # Strong yers /ĭ, ŭ/ > /e, o/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_front='e', strong_back='o', type='ALL', description='Strong yers /ĭ, ŭ/ > /e, o/')

    # Vowel denasalization
    word.sub('[eɛ]̃', 'æ', description='Vowel denasalization: /ẽ/ > /æ/')
    word.sub('õ', 'u', description='Vowel denasalization: /õ/ > /u/')

    # Word-initial /ɛ/ (reflex of CS <ě>) > /jɛ/
    word.sub(r'^(ˈ?)ɛ', r'j\1ɛ', description='Word-initial /ɛ/ (reflex of CS <ě>) > /jɛ/')

    # /ɛ/ (reflex of CS <ě>) > /a/ after postalveolar sibilants
    word.sub(r'(?<=[ʃʒ])(ˈ?)ɛ', r'\1a', description='/ɛ/ (reflex of CS <ě>) > /a/ after postalveolar sibilants')

    # Non-palatalized /l/ > /ɫ/
    word.sub('l(?!ʲ)', 'ɫ', description='Non-palatalized /l/ > /ɫ/')

    # /tl, dl/ > /l/
    word.sub('[td][lɫ](?!ʲ)', 'ɫ', description='/tl, dl/ > /l/')

    # /kʲ, ɡʲ/ > /ʦ, ʣ/, then /ʣ/ merges with /z/
    word.sub('kʲ', 'ʦ')
    word.sub('ɡʲ', 'ʣ')
    word.sub('ʣ', 'z')

    # Word-initial /je/ > /o/
    word.sub(r'^j(ˈ?)[ɛe]', r'\1o', description='Word-initial /je/ > /o/')

    return word

def toRussian(word, **kwargs):

    # Northeast Slavic sound changes, shared with Belarusian
    word = toNESlavic(word)
    
    word.set_stage('Russian')

    # /ɛ/ (reflex of CS <ě>) > /e/
    word.sub('ɛ', 'e', description='/ɛ/ (reflex of CS <ě>) > /e/')

    # /ʧ/ becomes soft /ʨ/
    word.sub('ʧʲ?', 'ʨ', description='/ʧ/ becomes soft /ʨ/')

    # /s(ʲ)ʨ/ > /ɕː/
    word.sub('sʲ?ʨ', 'ɕː', description='/s(ʲ)ʨ/ > /ɕː/')

    # /æ/ backed to /a/ if not surrounded by palatals on both sides
    word.set_rule(
        patterns=[r'([^ʲjɕʨˈ(ɕː)])ˈæ', r'ˈæ(?![jɕʨ]|.ʲ)'],
        repls=[r'\1ˈa', 'ˈa'],
        description='/æ/ backed to /a/ if not surrounded by palatals on both sides'
    )

    # Unstressed vowel reduction
    word.multisub(
        patterns=['(?<![ˈʦ])[æiɛ]', '(?<![ˈʦj])e(?!$)', '(?<![ˈjʲ])[oɔaeɛ]', '(?<!ˈ)u', 'ə(?=[^aɐeɛəiɪoɔuʊ]+ˈ)'],
        repls=['ɪ', 'ɪ', 'ə', 'ʊ', 'ɐ'],
        description='Unstressed vowel reduction'
    )

    return word

def toRuthenian(word, **kwargs):
    word.set_stage('Ruthenian')

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([iɨ])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable has /i/ or /ɨ/')

    # /ɡ/ > /ɣ/, except in cluster /zɡ/
    word.sub('(?<!z)ɡ', 'ɣ', description='Lenition: /ɡ/ > /ɣ/')

    # /v/ epenthesis word initially before stressed /o, u/
    word.sub('^(?=ˈ[ou])', 'v', description='/v/ epenthesis word initially before stressed /o, u/')

    # /ɫ/ > /w/ in syllable coda, but not word finally
    word.sub_syl(r'([aɐeɛəiɪoɔuʊ].*)ɫ(?!$)', r'\1w', syl_type='CLOSED', use_context=True, description='/ɫ/ > /w/ in syllable coda')

    # /v/ > /w/ in syllable coda
    word.sub_syl(r'([aɐeɛəiɪoɔuʊ].*)vʲ?', r'\1w', syl_type='CLOSED', description='/v/ > /w/ in syllable coda')

    # /ʨ/ > /ʧ/
    word.sub('ʨ', 'ʧ')

    # Ruthenian: sibilants also become palatalized regressively
    # TODO : would be better to directly modify existing regressive palatalization assimilation rule
    word.set_rule(patterns=[r'([ʦʣszʃʒ])([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆]ʲ|ɲʎjʃʒɕʑʨʥcɟ)'], repls=[r'\1ʲ\2'], id='Ruthenian regressive palatalization assimilation', description='Sibilants also become palatalized regressively')

    return word

def toNESlavic(word): # RU + BE
    word.set_stage('Northeast Slavic')

    # Final obstruent devoicing
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'z', 'ʒ', 'ɣ', 'ʁ'], id='final obstruent devoicing', description='Final obstruent devoicing') # 'ʤ'
    
    # /ʃ, ʒ/ harden to /ʂ, ʐ/
    word.multisub(
        patterns=['ʃʲ?', 'ʒʲ?'],
        repls=['ʂ', 'ʐ'],
        description='/ʃ, ʒ/ harden to /ʂ, ʐ/'
    )

    # /ʦʲ/ > /ʦ/ (unsure)
    word.sub('ʦʲ', 'ʦ', description='/ʦʲ/ hardens to /ʦ/')

    # /i, e/ > /ɨ, ɛ/ after non-palatal consonants
    word.set_rule(
        patterns=[r'([^ɲʎʨʲɕj])ˈi', r'([^ɲʎʨʲɕjˈ])[iɪ](?=.*ˈ)', r'([^ɲʎʨʲɕj])ˈe'],
        repls=[r'\1ˈɨ', r'\1ɨ', r'\1ˈɛ'],
        description='/i, e/ > /ɨ, ɛ/ after non-palatal consonants'
    )

    # Stressed /o/ > /ɵ/ after palatal consonants
    word.set_rule(
        patterns=['(?<=[ɲʎʨʲɕj])ˈo'],
        repls=['ˈɵ'],
        description='/o/ > /ɵ/ after palatal consonants'
    )

    # Stressed /e/ after palatals/soft consonants (<ш>, <ж> were still soft when this occurred) and before a hard consonant changes to /o/
    word.sub('(?<=[ʲʧʃʒʨɕɲʎcɟ])ˈe(?=[^ˈaæɑɐeɛəiɨɪoɔuʊʉlɫʧʃʒʨɕɲʎcɟ]([^ʲ]|$))', 'ˈo', description='Stressed /e/ > /o/ between soft and hard consonants: /CʲˈeC/ > /CʲˈoC/')

    # Velars  become palatalized before /i~ɨ/, causes /ɨ/ > /i/
    word.sub(r'([kɡɣ])(ˈ)?[iɨ]', r'\1ʲ\2i', description='Velars become palatalized before /i~ɨ/, causes /ɨ/ > /i/')

    # Loss of final /i/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub(r'([tʧ]ʲ?)i$', r'\1', description='Loss of final /i/ on verbal infinitives')

    return word

def toBelarusian(word, **kwargs):

    # Northeast Slavic sound changes, shared with Russian
    word = toNESlavic(word)

    word.set_stage('Belarusian')

    # Stressed /e/ after palatals/soft consonants (<ш>, <ж> were still soft when this occurred) and before a hard consonant changes to /o/
    # (shared with Russian)
    word.sub('(?<=[ʲʧʃʒʨɕɲʎcɟ])ˈe(?=[^ˈaæɑɐeɛəiɨɪoɔuʊʉlɫʧʃʒʨɕɲʎcɟ]([^ʲ]|$))', 'ˈo', description='Stressed /e/ > /o/ between soft and hard consonants: /CʲˈeC/ > /CʲˈoC/')

    # /ɛ/ (reflex of CS <ě>) > /e/ when stressed, > /a/ elsewhere
    word.multisub(
        patterns=['ˈɛ', '(?<!ˈ)ʲɛ'], 
        repls=['ˈe', 'ʲa'], 
        description='/ɛ/ (reflex of CS <ě>) > /e/ when stressed, > /a/ elsewhere'
    )

    # Palatal assibilation
    word.multisub(
        patterns=['tʲ', 'dʲ'],
        repls=['ʦʲ', 'ʣʲ'],
        description='Palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/'
    )

    # /ɣ/ > /ʁ/
    #word.sub('ɣ(?!ʲ)', 'ʁ')
    #word.set_rule(patterns=['ʁʲ'], repls=['ɣʲ'], immediate=False, description='/ʁʲ/ > /ɣʲ/')
    
    # Palatalization lost on labials word finally
    word.sub(r'(?<=[pbʋm])ʲ(?=$)', '', description='Palatalization lost on labials word finally')
    # Palatalization lost on /r/
    word.modify_rule(id='palatalization', add_exceptions=['rʲ'])
    word.sub('rʲ', 'r', description='Palatalization lost on /r/')

    # Loss of /j/ word-finally (only after /i~ɨ/?)
    word.sub(r'([ɨi])j$', r'\1', description='Loss of /j/ word-finally')

    # Central and low-central vowels /ə, ɐ/ vowels merged with /a/
    # after palatalized consonants, this only happens pre-tonically
    word.set_rule(
        patterns=['(?<![ʲˈ])[oɔeɛ]', 'ʲ[oɔeɛ](?=.*ˈ)'],
        repls=['a', 'ʲa'],
        description='Akanye: unstressed mid vowels /o, ɔ, e, ɛ/ merged with /a/'
    )

    # Stressed /a/ > /æ/ after palatal consonants in stressed or pretonic syllabics
    word.set_rule(
        patterns=[r'(?<=[ɲʎʨʲɕj])ˈa', '(?<=[ɲʎʨʲɕj])a(?=.*ˈ)'], 
        repls=['ˈæ', 'æ'], 
        description='/a/ > /æ/ after palatal consonants'
    )

    # /a/ raises to /ʌ/ in /aCVCˈV/ > /ʌCVCˈV/ sequences
    word.set_rule(patterns=[r'a(?=(([^ˈaæɑɐeɛəiɨɪoɔuʊʉ]*)([aæɑɐeɛəiɨɪoɔuʊʉ])([^ˈaæɑɐeɛəiɨɪoɔuʊʉ]*)*)ˈ)'], repls=[r'ʌ'], description='/a/ raises to /ʌ/ ')

    return word

def toUkrainian(word, **kwargs):
    word.set_stage('Ukrainian')
    
    # End of automatic palatalization before front vowels except /i/
    word.end_rule('palatalization')
    word.set_rule(patterns=['([^aeɛioɔuỹˈʲjcɟʨʥɲ])(?=ˈ?[i])'], repls=[r'\1ʲ'], id='palatalization', description='Palatalization before /i/')
    word.end_rule('regressive palatalization assimilation')
    word.end_rule('Ruthenian regressive palatalization assimilation')

    # Voiced sounds no longer assimilate to voiceless sounds, i.e. C[+voice]C[-voice] > C[+voice]C[-voice] (stays unchanged)
    # whereas earlier it would have been C[-voice]C[-voice], as in the rest of Slavic
    # the opposite still occurs, i.e. C[-voice][+voice] > C[+voice]C[+voice]
    word.modify_rule(id='regressive voicing assimilation', add_exceptions=['[ptkʦʧʨfsʃɕx]ʲ?[ptkʦʧʨfsʃɕx]'])
    for voiced, voiceless in devoice_dict.items():
        if re.search(fr'{voiceless}(?=ʲ?[ptkʦʧʨfsʃɕx])', word.form):
            word.if_inhistory(
                hist_patterns=[rf'{voiced}(?=ʲ?[ptkʦʧʨfsʃɕx])'],
                patterns=[rf'{voiceless}(?=ʲ?[ptkʦʧʨfsʃɕx])'],
                repls=[f'{voiced}'],
                description='Underlyingly voiced obstruents no longer regressively assimilate in voice'
                )
    
    # /i/ merged with /ɪ/, causing preceding palatalization to be lost
    word.sub(r'ʲ(ˈ)?i', r'\1ɪ', description='/i/ merged with /ɪ/')

    # Undo some palatalization assimilation
    word.sub(r'sʲ([tn])ʲ', r's\1ʲ', description='Reversal of palatalization assimilation')

    # /ʦʲ/ hardens to /ʦ/ before other consonants (unsure)
    word.sub('ʦʲ(?=[^aeɛioɔuỹˈ])', 'ʦ', description='/ʦʲ/ hardens to /ʦ/ before other consonants')

    # /ɛ/ (reflex of CS <ě>) > /i/
    # > /ji/ word initially
    # > /a/ after postalveolar sibilants
    # /ɛ/ (reflex of CS <ě>) > /e/
    word.sub('ɛ', 'i', description='/ɛ/ (reflex of CS <ě>) > /i/')

    # /e, o/ > /i/ in closed syllables
    word.sub_syl(r'(ˈ?)[eo]', r'\1i', syl_type='CLOSED', illegal_coda=['b'], description='/e, o/ > /i/ in closed syllables') 

    # /ɨ/ > /ɪ/ (unsure)
    word.sub('ɨ', 'ɪ')

    # /ɣ/ > /ɦ/
    word.sub('ɣ', 'ɦ')

    # /v, w/ merged as /ʋ~w~ʍ/
    word.multisub(
        patterns=['v(?=ˈ?[ɔou])', 'v', 'w(?!ˈ?[ɔou])', 'ʋ(?=[ptksʃx])', 'ʋ$'],
        repls=['w', 'ʋ', 'ʋ', 'ʍ', 'w'],
        description='/v, w/ merged as /ʋ~w~ʍ/'
    )

    # Palatalized labials /Bʲ/ > /Bj/
    # except before /i/
    word.sub(r'(?<=[pbʋm])ʲ(?!ˈ?i|$)', 'j', description='Palatalized labials /Bʲ/ > /Bj/')
    word.sub(r'(?<=[pbʋm])ʲ(?=$)', '', description='Palatalization lost on labials word finally')

    # Loss of palatalization before /e/
    word.sub(r'ʲ(ˈ)?[eɛ]', r'\1ɛ', description='Loss of palatalization before /e/')

    # Palatalization lost on /r/ word finally
    word.sub('rʲ$', 'r', description='Palatalization lost on /r/')

    # /o/ > /ɔ/
    word.sub('o', 'ɔ')

    # Stressed /a/ > /ɑ/, unstressed /a/ > /ɐ/
    word.multisub(
        patterns=['ˈ[aæ]', '(?<!ˈ)[aæ]'],
        repls=['ˈɑ', 'ɐ'],
        description='Stressed /a/ > /ɑ/, unstressed /a/ > /ɐ/'
    )

    # Unstressed /ɪ, u/ > /e, ʊ/
    # /ɪ/ > /e/ only in post-tonic position
    word.multisub(
        patterns=['(ˈ.+)ɪ', '(?<!ˈ)u'],
        repls=[r'\1e', 'ʊ'],
        description='Unstressed /ɪ, u/ > /e, ʊ/'
    )

    return word

def toSouthSlavic(word, **kwargs):
    word.set_stage('South Slavic')

    # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
    if word.accent == 'CIRCUMFLEX' or word.accent == 'SHORT':
        word.sub(r'^(ô)(ː?)([rl])([^aeɛioɔuỹ])', r'\3â\2\4', description='Liquid metathesis in circumflex syllables: /ôRC/ > /RâC/')

   # Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/
    word.multisub(
        patterns=[
            r'([^aeɛioɔuỹ])([eɛa])([̀́̂̌]?)ː?([rl]ʲ)([^aeɛioɔuỹ])', 
            r'([^aeɛioɔuỹ])([eɛa])([̀́̂̌]?)ː?([rl])([^ʲaeɛioɔuỹ])', 
            r'([^aeɛioɔuỹ])([o])([̀́̂̌]?)ː?([rl]ʲ)([^aeɛioɔuỹ])',
            r'([^aeɛioɔuỹ])([o])([̀́̂̌]?)ː?([rl])([^ʲaeɛioɔuỹ])',
            ], 
        repls=[
            r'\1\4\2\3ː\5', 
            r'\1\4\2\3ː\5', 
            r'\1\4a\3ː\5',
            r'\1\4a\3ː\5'
            ], 
        description='Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/'
    )
    
    # Palatal assimilation
    word.sub('(?<=[ptkbdɡszx])(?=([fv]ʲ))', 'ʲ', description='Palatal assimilation: CCʲ > CʲCʲ')
    # word.sub(r'ʲ([ptkbdɡʦʣʧʤfvszʃʒxrɫmn])(?!ʲ)', r'\1', description='Palatal assimilation: CʲC > CC')

    # /kʲ, ɡʲ/ > /ʦ, ʣ/
    word.sub('kʲ', 'ʦ')
    word.sub('ɡʲ', 'ʣ')

    # Syllabification of /r, l/
    word.set_rule(patterns=[r'([rl][̂̌])(?!̩)'], repls=[r'\1̩'], description='Syllabification of /r, l/')

    def SouthSlavicWeakYers(form):
        # Loss of weak yers /ĭ, ŭ/ > ∅
        form = TransformYers(form, type='WEAK')

        # Syllabify liquids
        form = re.sub(r'([^̩ː̆aɐeɛəiɨoɔɤũ̀́̂̌])([rlɫ]ʲ?)([^̩ʲaɐeɛəiɨoɔɤũˈ])', r'\1\2̩\3', form)

        # Pitch accent from lost yer moves to next possible syllable nucleus
        form = re.sub(r'(?<![̩ː̆aɐeɛəiɨoɔɤũ])([̀́̂̌])([^aɐeɛəiɨoɔɤu]*)([aɐeɛəiɨoɔɤu])', r'\2\3\1', form)

        return form
    
    # Loss of weak yers /ĭ, ŭ/
    # Pitch accent from lost yer moves to next possible syllable nucleus
    word.transform(SouthSlavicWeakYers, description='Loss of weak yers /ĭ, ŭ/ > ∅')
    
    # Pretonic short /e/ is deleted after palatals
    # Except where this would produce an illegal sequence (stricter than in West Slavic)
    word.sub('([ʧɲʎcɟ]ʲ?)e(?=[^ː̃].*[̀́̂̌ː])', r'\1', exception=['[ʧɲʎcɟ]ʲ?[pbtdkɡcɟ]ʲ?', '([^aeɛioɔuỹ̀́̂̌ː̆ʲ]ʲ?){3,}'], description='Pretonic /e/ is deleted after palatal consonants')

    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː/
    word.sub('[iu]̆j', 'ɨː', description='Contraction of diphthongs with strong yers /ĭj, ŭj/ > /ɨː/')

    # Simplification of consonant clusters
    # /tl, dl/ > /l/
    # /ʒʤ/ > /ʒd/
    word.multisub(
        patterns=['[td]l', 'ʒʤ'], 
        repls=['l', 'ʒd'], 
        description='Simplification of consonant clusters')

    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

    return word

def toSoutheastSlavic(word, **kwargs):
    word.set_stage('Southeast Slavic')

    # Pitch accent shifts to second syllable in circumflex/short accented words ending in /e, o/ (neuter words?)
    if word.accent in ('CIRCUMFLEX', 'SHORT') and re.search('[eo]$', word.form): # long falling pitch
        word.sub_nsyl(r'̂([^aeɛəioɔu]*)([aeɛioɔu])(ː?)([^aeɛəioɔu]*)(?!.*[aeɛəioɔu])', r'\1\2̂\4', n_syl=2, op='>=',
            description='Falling pitch accents shift to second syllable in words ending in /e, o/: /V̂V/ > /VV̂/')

    # Pitch accent becomes stress accent
    word.sub(r'(.)([̃̆])?([̀́̂̌])', r'ˈ\1\2', description='Pitch accent becomes stress accent')

    # Unaccented words acquire stress on penultimate syllable
    if word.accent == 'UNACCENTED':
        word.transform(shiftStress, n_syl=-2, description='Unaccented words acquire stress on penultimate syllable')

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # Proto-Slavic yat attracts stress, except away from stressed /a/
    word.sub(r'ɛ(.*)ˈ(?!a)', r'ˈɛ\1', description='Stress is attracted to reflex of Proto-Slavic yat <ě>')

    # Vowel denasalization
    word.sub(r'([eɛ])̃', r'\1', description='Vowel denasalization: /ẽ/ > /e/')
    word.sub('õ', 'ɤ', description='Vowel denasalization: /õ/ > /ɤ/')

    # Initial /je/ > /e/
    word.sub(r'^j(ˈ?)e', r'\1e', description='Initial /je/ > /e/')

    # Final devoicing
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    # /ɤ/ between plain consonants, /e/ between palatal(ized)
    word.add_illegal_sequence(r'([ptkbdɡ])([ptkbdɡfvszmnrl]ʲ?)$', r'\1ɤ\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([fvszʃʒx])([mn]ʲ)$', r'\1e\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([fvszʃʒx])([mn])$', r'\1ɤ\2', description='Fleeting vowel epenthesis to break up consonant clusters')

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([i])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    return word

def toBulgarian(word, **kwargs):
    word.set_stage('Bulgarian')

    # Strong yers /ĭ, ŭ/ > /ɤ~e/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='ɤ', strong_front='ɤ', type='ALL', description='Strong yers /ĭ, ŭ/ > /ɤ/')

    # /ʣ/ > /z/
    word.sub('ʣ', 'z')

    # Loss of palatalization
    word.end_rule('palatalization')
    word.multisub(
        patterns=['ʲ(?!ˈɛ|j)', 'ʲj'],
        repls=['', 'ʲ'],
        description='Loss of palatalization except before stressed yat <ě> or /j/' # except before /ɛ/ (<ě>)
    )

    # /l/ darkening
    word.set_rule(
        patterns=['l(?!ˈ?[ʲɛei])', 'lʲ?$'],
        repls=['ɫ', 'ɫ'],
        description='/l/ darkening'
    )

    # /ɲ, ʎ/ merged with /n, l/
    word.multisub(['ɲ', 'ʎ'], ['n', 'l'], description='/ɲ, ʎ/ merged with /n, l/')

    # /c/ > /ʧ/ > /ʃt/
    word.sub('c', 'ʃt', description='/c/ > /ʧ/ > /ʃt/')

    # /ʲɛ/ > /ʲa/ in stressed syllables, unless followed by a front vowel in next syllable
    #word.sub(r'ˈɛː?([tdszʦrlɫnkɡx])(?!ʲ)', r'ˈa\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: ě > a')
    word.sub(r'ˈɛː?(?=([^aeɛioɔuˈ]ʲ?)+($|[^eɛiʲ]))', r'ˈa', description='/ʲɛ/ > /ʲa/ in stressed syllables, unless followed by a front vowel in next syllable: ě > a')

    # Loss of remaining palatalization except before stressed /a/
    word.sub('ʲ(?!ˈa)', '', description='Loss of remaining palatalization except before stressed /a/')

    # /ɤ/ inserted before syllabic liquids
    word.sub(r'([rlɫ])̩', r'ɤ\1', description='/ɤ/ inserted before syllabic liquids')

    # Unstressed vowel reduction
    word.set_rule(
        patterns=['(?<!ˈ)[aɤ]', '(?<!ˈ)[oɔ]'], # '(?<!ˈ)ɛ'
        repls=['ɐ', 'o'], # 'ɤ'
        description='Unstressed vowel reduction: /a~ɤ, ɔ~o/ > /ɐ, o/'
    )

    # Stressed mid vowels vowels > open
    word.set_rule(
        patterns=['e', 'ˈo'],
        repls=['ɛ', 'ˈɔ'],
        description='Mid vowels open: /e, o/ > /ɛ, ɔ/'
    )

    return word

def toMacedonian(word, **kwargs):
    word.set_stage('Macedonian')

    # Syllabification of /r, l/ between consonants, or after a consonant word finally
    word.set_rule(patterns=[r'([^aeɛiɨɪoɔɤũː̀́̂̌̆])([lɫr])(ʲ)?(?=$|[^ˈaeɛiɨɪoɔɤũːʲ̩̝])'], repls=[r'\1\2̩'], description='Syllabification of /r, l/')

    # Strong yers /ĭ, ŭ/ > /o/
    # type='ALL' because weak yers were already lost
    #word.transform(TransformYers, strong_back='o', strong_front='o', type='ALL', description='Strong yers /ĭ, ŭ/ > /o/')
    word.multisub(
        patterns=['rˈ[iu]̆', '[iu]̆(?!r)', '[iu]̆'],
        repls=['r', 'o', ''],
        description='Strong yers /ĭ, ŭ/ > /o/ or deleted'
    )

    # /ɤ/ merged with /a/
    word.multisub(
        patterns=[r'([aeɛiɨɪoɔɤu])([^aeɛiɨɪoɔɤu]*)ɤ'],
        repls=[r'\1\2\1'],
        description='/ɤ/ harmonizes to preceding vowel'
    )
    word.sub('ɤ', 'a', description='/ɤ/ merged with /a/ elsewhere')

    # Loss of palatalization
    word.end_rule('palatalization')
    word.multisub(
        patterns=['ʲ', r'(^|[aeɛiɨɤoɔu])ʎ', 'ʎ'],
        repls=['', r'\1l', 'j'],
        description='Loss of palatalization'
    )

    # /ʧ/ > /ʦ/ before /r/ (shared with Shtokavian)
    word.set_rule(patterns=[r'ʧ(ˈ)?r'], repls=[r'ʦ\1r'], immediate=True, description='/ʧ/ > /ʦ/ before /r/')

    # /x/ lost or merged with /v/ in post-vocalic (back vowels only) position
    word.multisub(
        patterns=['(?<=[aou])x', '(?<![aeoiu])x'], 
        repls=['v', ''], 
        description='/x/ lost or merged with /v/')

    # Stress becomes fixed on penultimate syllable in 2-syllabic words, antepenultimate in 3-syllabic words
    word.transform(shiftStress, n_syl=-3, description='Stress fixed on antepenultimate syllable')

    # /l/ darkening
    word.set_rule(
        patterns=['l(?!ˈ?[ʲɛei])', 'lʲ?$'],
        repls=['ɫ', 'ɫ'],
        description='/l/ darkening'
    )

    # Stressed mid vowels vowels > /ɛ, o/
    word.set_rule(
        patterns=['e', '[oɔ]'],
        repls=['ɛ', 'o'],
        description='Mid vowels: /e, o/ > /ɛ, o/'
    )

    return word

def toSouthwestSlavic(word, **kwargs):
    word.set_stage('Southwest Slavic')

    word.count_syllables()
    if word.accent == 'SHORT' and word.n_syl == 1:
        word.sub(r'([aeɛioɔu][̀́̂̌])(?!ː)', r'\1ː', description='Proto-Slavic falling accents merge as circumflex in monosyllabic words')
        word.accent = 'CIRCUMFLEX'

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([i])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    # Strong yers /ĭ, ŭ/ > /ə/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='ə', strong_front='ə', type='ALL', description='Strong yers /ĭ, ŭ/ > /ə/')

    # Loss of palatalization
    word.end_rule('palatalization')
    word.sub('ʲ', '', description='Loss of palatalization')

    # /ʣ/ > /z/
    word.sub('ʣ', 'z')

    # /v/ > /ʋ/
    word.sub('v', 'ʋ')

    return word

def toSlovenian(word, **kwargs):
    word.set_stage('Slovenian')

    # Strong yers /ĭ, ŭ/ > /e, o/
    # type='ALL' because weak yers were already lost
    # word.transform(TransformYers, strong_back='e', strong_front='e', type='ALL', description='Strong yers /ĭ, ŭ/ > /e/')

    # /ɛ/ > /e/
    word.sub('ɛ', 'e', description='/ɛ/ <ě> > /e/')

    # /c/ > /ʧ/
    word.sub('c', 'ʧ')

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    word.add_illegal_sequence(r'([ptkbdɡ])([ptkbdɡfvszmnrl]ʲ?)$', r'\1ə\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([fvszʃʒx])([mn]ʲ?)$', r'\1ə\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    
    # Vowel denasalization: /õ, ẽ/ > /ɔː, ɛː/
    word.sub(r'õ([̀́̂̌])?ː?', r'o\1ː', description='Vowel denasalization: /õ/ > /oː/')
    word.sub(r'ẽ([̀́̂̌])?ː?', r'e\1ː', description='Vowel denasalization: /ẽ/ > /eː/')

    # Pitch accent shifts
    if word.accent in ('SHORT', 'CIRCUMFLEX'): # falling pitch
        word.sub_nsyl('̂ː?', '́ː', n_syl=1, op='=', description='Slovene accentual shift: falling pitch accents (circumflex/short) become long high pitch accent: /V̂/ > /V́ː/')
        word.multisub(
            patterns=[r'̂([^aeɛəioɔu]*)([aeɛioɔu])(ː?)([^aeɛəioɔu]*)(?!.*[aeɛəioɔu])', r'̂ː?'],
            repls=[r'\1\2́ː\4', r'́ː'],
            n_syl=2,
            op='>=',
            description='Slovene accentual shift: falling pitch accents (circumflex/short) become long high pitch: /V̂V, VV̂/ > /VV́ː/')
    
    elif word.accent == 'NEOACUTE': # rising pitch without earlier glottalization
        # Long neoacute
        word.sub_nsyl('̌ː', '̀ː', n_syl=1, op='=', description='Long neoacute (rising) accent becomes long low pitch accent: /V̌ː/ > /V̀ː/')
        word.multisub(
            patterns=[r'([aeɛəioɔu])(ː?)(.*)̌ː', r'̌ː'],
            repls=[r'\1̀ː\3', r'̀ː'],
            n_syl=2,
            op='=',
            description='Long neoacute (rising) accent becomes long low pitch accent: /V̌ːV, VV̌ː/ > /V̀ːV/')

        # Short neoacute
        word.sub_nsyl('̌(?!ː)', '́', n_syl=1, op='=', description='Short neoacute (rising) accent becomes short high pitch accent in monosyllabic words: /V̌/ > /V́/')
        word.multisub(
            patterns=[r'([aeɛəioɔu])(ː?)(.*)̌(?!ː)', r'̌(?!ː)'],
            repls=[r'\1̀ː\3', r'̀ː'], 
            n_syl=2, 
            op='>=', 
            description='Short neoacute (rising) accent becomes long low pitch accent in polysyllabic words: /VV̌, V̌V/ > /V̀ːV/')
    
    elif word.accent == 'ACUTE': # rising pitch with earlier glottalization
        word.sub_nsyl('̌ː?', '́', n_syl=1, op='=', description='Old acute (rising) accent becomes short high pitch accent: /V̌/ > /V́/')
        word.multisub(
            patterns=[r'([aeɛəioɔu])(ː?)(.*)̌ː?(?!.*[aeɛəioɔu])', r'([aeɛəioɔu])(ː?)(.*)̌ː?(?=.*[aeɛəioɔu].*$)', r'̌ː?'],
            repls=[r'\1̀ː\3', r'\1\2\3̀ː', r'̀ː'], # doesn't change position in >2 syllabic words
            n_syl=2, 
            op='>=', 
            description='Old acute (rising) accent becomes long low pitch accent in polysyllabic words: /VV̌, V̌V/ > /V̀ːV/')

    # Short stressed /ɛ, e/ neutralized to /ɛ/, /ɔ, o/ to /ɔ/
    word.multisub(
        patterns=[r'([ɛe])([́̂̌̀])(?!ː)', r'([ɔo])([́̂̌̀])(?!ː)'],
        repls=[r'ɛ\2', r'ɔ\2'],
        description='Short stressed /ɛ, e/ neutralized to /ɛ/, /ɔ, o/ to /ɔ/'
    )
    # # Long low pitch causes mid vowels to open in disyllabic words: /èː, òː/ > /ɛ̀ː, ɔ̀ː/
    # word.count_syllables()
    # # if word.accent not in ('NEOACUTE', 'ACUTE'):
    # if word.accent == 'NEOACUTE' and word.n_syl == 2:
    #     word.multisub(
    #         patterns=['òː'],# 'èː'],
    #         repls=['ɔ̀ː'],# 'ɛ̀ː'],
    #         #description='Long low pitch causes mid vowels to open in disyllabic words: /èː, òː/ > /ɛ̀ː, ɔ̀ː/'
    #         description='Long low pitch causes mid vowels to open in disyllabic words: /òː/ > /ɔ̀ː/'
    #         )
    # Unstressed /ɛ, e, ɔ, o/ neutralize to /e, o/ in pretonic syllables
    word.multisub(
        patterns=['[oɔ](?=.+[̀́̂̌])', '[eɛ](?=.+[̀́̂̌])'],
        repls=['o', 'e'],
        description='Unstressed /ɛ, e, ɔ, o/ neutralize to /e, o/ in pretonic syllables'
    )
    # Unstressed /ɛ, e, ɔ, o/ neutralize to /ɛ, ɔ/ in posttonic syllables
    word.multisub(
        patterns=[r'([̀́̂̌])(.*)[oɔ]', r'([̀́̂̌])(.*)[eɛ]'],
        repls=[r'\1\2ɔ', r'\1\2ɛ'],
        description='Unstressed /ɛ, e, ɔ, o/ neutralize to /ɛ, ɔ/ in posttonic syllables'
    )

    # Loss of vowel length distinction in unstressed syllables
    word.sub('(?<![̀́̂̌])ː', '', description='Loss of vowel length distinction in unstressed syllables')

    # Final obstruent devoicing
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ʤ'], description='Final obstruent devoicing')

    # /nʲ, lʲ/ merged with /n, l/ 
    word.multisub(
        patterns=['ɲ|nʲ', 'ʎ|lʲ'],
        repls=['n', 'l'],
        description='/nʲ~ɲ, lʲ~ʎ/ merged with /n, l/')

    # /l/ vocalizes to /w/ in syllable coda
    word.sub_syl(r'([aeɛəioɔu].*)l(?=.*$)', r'\1w', syl_type='CLOSED', description='/l/ vocalizes to /u̯/ in syllable coda')

    return word

def toKajkavian(word, **kwargs):
    word.set_stage('Kajkavian')

    # Vowel denasalization: /õ, ẽ/ > /ɔː, ɛː/
    word.sub(r'o([̀́̂̌])?̃', r'o\1ː', description='Vowel denasalization: /õ/ > /ɔː/')
    word.sub(r'e([̀́̂̌])?̃', r'ɛ\1ː', description='Vowel denasalization: /ẽ/ > /ɛː/')

    # /c/ > /ʧ/
    word.sub('c', 'ʧ')

    return word

def toChakavian(word, **kwargs):
    word.set_stage('Čakavian')

    return word

def toShtokavian(word, regions=[], **kwargs):
    word.set_stage('Štokavian')

    # Falling tones added to unaccented monosyllabic words
    word.sub_nsyl(r'([aeɛiou̩]̃?)(?!.*[̀́̂̌])', r'\1̂', n_syl=1, op='=', description='Falling tones added to unaccented monosyllabic words')

    # /c/ > /ʨ/
    word.sub('c', 'ʨ')

    # /ʧ/ > /ʦ/ before /r/ (shared with Macedonian)
    word.set_rule(patterns=['ʧr'], repls=['ʦr'], description='/ʧ/ > /ʦ/ before /r/')

    # Denasalization: /ẽ, õ/ > /eː, uː/
    word.sub(r'ẽ([̀́̂̌])?ː?', r'e\1ː', description='Denasalization: /ẽ/ > /eː/')
    word.sub(r'õ([̀́̂̌])?ː?', r'u\1ː', description='Denasalization: /õ/ > /uː/')

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    word.set_rule(
        patterns=[r'([ptkbdɡ])([ptkbdɡfvszmnrl]ʲ?)$', r'([fvszʃʒx])([mn]ʲ?)$'],
        repls=[r'\1a\2', r'\1a\2'],
        description='Fleeting vowel epenthesis to break up consonant clusters'
    )

    # Neo-Štokavian accent retraction/shift    
    # Step 1: Loss of pitch distinction, all rising accents become falling
    word.sub('̌', '̂', description='Neo-Štokavian shift: Loss of pitch distinction, all rising accents become falling')
    # Step 2: All non-initial accents are shifted backwards one syllable; when this results in initial stress, the pitch becomes rising
    word.sub(r'([aeɛiou̩])(.+)̂', r'\1̌\2', description='Neo-Štokavian shift: non-initial accents are retracted and become rising')

    # /Vw/ > /uː/
    word.set_rule(patterns=[r'[aəiou]([̂̌])ː?w'], repls=[r'u\1ː'], immediate=True, description='/Vw/ > /uː/')

    # Final /w/ is fully vocalized to /o/
    word.set_rule(patterns=['w$'], repls=['o'], description='Word-final /w/ vocalized to /o/')

    # /ə/ > /a, ∅/
    word.sub('ə(?![̂̌]r)', 'a', description='Strong yer reflex /ə/ > /a/')
    word.sub(r'ə([̂̌])r', r'r\1', description='Strong yer reflex /ə/ deleted before /r/')

    # /lj, nj/ sequences will be merged with /ʎ, ɲ/ if not part of a long diphthong
    word.set_rule(
        patterns=['(?<!^)lj(?!e[̀́̂̌]?ː)', '(?<!^)nj(?!e[̀́̂̌]?ː)'],
        repls=['ʎ', 'ɲ'],
        description='/lj, nj/ sequences merged with /ʎ, ɲ/'
    ) 

    return word

def toCroatian(word, yat_reflex='IJE', **kwargs):

    if yat_reflex.strip().upper() not in {'IJE', 'E', 'I'}:
        raise AssertionError(f'Error: value of arg yat_reflex must be one of "IJE", "E", or "I", not {yat_reflex} !')

    yat_reflex = yat_reflex.strip().upper()
    if yat_reflex != 'IJE':
        word.set_stage(f'Croatian ({yat_reflex[0]}{yat_reflex[1:].lower()}kavian)')
    else:
        word.set_stage(f'Standard Croatian')

    # Yat <ě> reflex
    # Ijekavian: /ɛ/ > /je/
    if yat_reflex == 'IJE':
        word.sub('(?<![ʲʎɲ])ɛ', 'je', description='Ijekavian: yat of yat <ě> /ɛ/ > /je/')
        word.sub('(?<=[ʲʎɲ])ɛ', 'e', description='Ijekavian: reflex of yat <ě> /ɛ/ > /(j)e/')
    # Ekavian: /ɛ/ > /e/, Ikavian /ɛ/ > /i/
    else:
        word.sub(f'ʲ?ɛ', yat_reflex.lower(), description=f'{yat_reflex[0]}{yat_reflex[1:].lower()}kavian:  reflex of yat <ě> /ɛ/ > /{yat_reflex.lower()}/')

    # /l/ > /w/ in syllable coda, unless preceded by diphthong /je/
    word.set_rule(patterns=[r'([aeɛəiou].*)l(?=.*$)'], repls=[r'\1w'], syl_type='CLOSED', exception=[r'je[̂̌]?ː?w'], description='/l/ > /w/ in syllable coda')

    return word

def toSerbian(word, yat_reflex='E', **kwargs):

    if yat_reflex.upper() not in {'IJE', 'E'}:
        raise AssertionError(f'Error: value of arg yat_reflex must be one of "IJE", "E", not {yat_reflex} !')

    yat_reflex = yat_reflex.strip().upper()
    if yat_reflex != 'E':
        word.set_stage(f'Serbian ({yat_reflex[0]}{yat_reflex[1:].lower()}kavian)')
    else:
        word.set_stage(f'Standard Serbian')

    # Yat <ě> reflex
    # Ijekavian: /ɛ/ > /je/
    if yat_reflex == 'IJE':
        word.sub('(?<![ʲʎɲ])ɛ', 'je', description='Ijekavian: yat of yat <ě> /ɛ/ > /je/')
        word.sub('(?<=[ʲʎɲ])ɛ', 'e', description='Ijekavian: reflex of yat <ě> /ɛ/ > /(j)e/')
    # Ekavian: /ɛ/ > /e/
    else:
        word.sub(f'ʲ?ɛ', yat_reflex.lower(), description=f'{yat_reflex[0]}{yat_reflex[1:].lower()}kavian:  reflex of yat <ě> /ɛ/ > /{yat_reflex.lower()}/')
        
    # /l/ > /w/ in syllable coda, unless preceded by diphthong /je/
    word.set_rule(patterns=[r'([aeɛəiou].*)l(?=.*$)'], repls=[r'\1w'], syl_type='CLOSED', exception=[r'je[̂̌]?ː?w'], description='/l/ > /w/ in syllable coda')


    return word

def toWestSlavic(word, regions=[], **kwargs):
    word.set_stage('West Slavic')

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([iɨ])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    # Fleeting vowel epenthesis to resolve illegal sequences  #^([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)+([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)+([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)+$
    word.set_rule(
        patterns=[
            r'([^aæeɛiɨɪoɔusʲː̀́̂̌])(ʲ?ː?)([mnɲ]ʲ?)(?=$)', 
            r'^(([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)?([^aæeɛiɨɪoɔũː̀́̂̌ʲrlɫ]ʲ?)+)([^aæeɛiɨɪoɔũː̀́̂̌ʲrlɫ]ʲ?)+$',
            r'^(([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?))([^aæeɛiɨɪoɔũː̀́̂̌ʲrlɫ]ʲ?)+$',
            r'^([ʧ]ʲ?)(([^ˈaæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?){2,})',
            r'(kʲ?)(tʲ?)$'],
        repls=[r'\1\2ɛ\3', r'\1ɛ\4', r'\1ɛ\3', r'\1ɛ\2', r'\1ɛ\2'],
        immediate=False,
        priority=0,
        id='fleeting vowel epenthesis',
        description='Fleeting vowel epenthesis to resolve illegal clusters'
    )

    # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
    if word.accent == 'CIRCUMFLEX' or word.accent == 'SHORT':
        word.sub(r'^(ô)(ː?)([rl])([^aeɛioɔuỹ])', r'\3â\2\4', description='Liquid metathesis in circumflex syllables: /ôRC/ > /RâC/')

    # Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/
    # In Lechitic /o/ remains unchanged but in Czech/Slovak it becomes /a/
    # In Czech, it is additionally lengthened to /aː/ (not in Slovak) (unsure -- source said it is lengthened in both CZ/SK, but doesn't seem to be the case)
    patterns=[
        r'([^aeɛioɔuỹ])ʲ?([eɛa])([̀́̂̌]?)ː?([rl]ʲ)([^aeɛioɔuỹ])', 
        r'([^aeɛioɔuỹ])ʲ?([eɛa])([̀́̂̌]?)ː?([rl])([^ʲaeɛioɔuỹ])']
    repls = [r'\1\4\2\3ː\5', r'\1\4\2\3ː\5']
    if 'Lechitic-Sorbian' in regions: # PL + Sorbian
        patterns.extend([r'([^aeɛioɔuỹ])ʲ?([oɔ][̀́̂̌]?ː?)([rl]ʲ)([^aeɛioɔuỹ])', r'([^aeɛioɔuỹ])ʲ?([oɔ][̀́̂̌]?ː?)([rl])([^ʲaeɛioɔuỹ])'])
        repls.extend([r'\1\3\2\4', r'\1\3\2\4'])
        description='Liquid metathesis in medial syllables: /CVRC/ > /VRVC/'
    elif 'North Slavic' in regions: # CZ
        patterns.extend([r'([^aeɛioɔuỹ])ʲ?([o])([̀́̂̌]?)ː?([rl]ʲ)([^aeɛioɔuỹ])', r'([^aeɛioɔuỹ])ʲ?([o])([̀́̂̌]?)ː?([rl])([^ʲaeɛioɔuỹ])'])
        repls.extend([r'\1\4a\3ː\5', r'\1\4a\3ː\5'])
        description='Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/'
    else: # SK
        patterns.extend([r'([^aeɛioɔuỹ])ʲ?([o])([̀́̂̌]?)(ː)?([rl]ʲ)([^aeɛioɔuỹ])', r'([^aeɛioɔuỹ])ʲ?([o])([̀́̂̌]?)(ː)?([rl])([^ʲaeɛioɔuỹ])'])
        repls.extend([r'\1\5a\3\4\6', r'\1\5a\3\4\6'])
        description='Liquid metathesis in medial syllables: /CVRC/ > /VRVC/'
    word.multisub(patterns=patterns, repls=repls, description=description)

    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation, 
        immediate=False, 
        exception=['[pbtdkɡ]ʲ[rv]ʲ', '[pbm]ʲ[^aæɑɐeɛəiɨɪoɔuʊʉjˈ]', '[ɦxwŋʂʐ]ʲ', '[td]ʲ[kɡ]', 'ʲvʲ'], #'rʲ[tdʦʣ]' 
        description='Regressive palatalization assimilation'
    )

    # Pretonic short /e/ is deleted after palatals
    word.sub('([ʧɲʎcɟ]ʲ?)e(?=[^ː̃].*[̀́̂̌ː])', r'\1', description='Pretonic /e/ is deleted after palatal consonants')

    # End of automatic palatalization before front vowels
    word.end_rule('palatalization')

    # Palatal assibilation
    word.sub('c(?=[ieɛ])', 'ʦ', description='Palatal assibilation')

    # /mlʲ/ > /mj/
    word.sub('(?<!^)mʲ?lʲ', 'mj', description='/mlʲ/ > /mj/ word medially')

    # Loss of weak yers /ĭ, ŭ/
    # def WestSlavicWeakYers(form):
    #     # loss of yer causes compensatory lengthening in preceding syllable
    #     with_yers = form[:]
    #     without_yers = TransformYers(form, type='WEAK', remove_accent=True)
    #     pre_syls = syllabify(with_yers)
    #     post_syls = syllabify(without_yers)
    #     sorted_pre_syls = sorted(list(pre_syls.keys()))
    #     syls_to_lengthen = []
    #     for i in pre_syls:
    #         if re.search('̆', pre_syls[i].syl):
    #             index = sorted_pre_syls.index(i)
    #             if (index - 1) >= 0:
    #                 syls_to_lengthen.append(sorted_pre_syls[index-1])
    #     new_form = ''
    #     for i in post_syls:
    #         if i in syls_to_lengthen:
    #             if not re.search('ː', post_syls[i].nucleus[0]):
    #                 lengthened = ''.join(post_syls[i].onset) + ''.join(post_syls[i].nucleus) + 'ː' + ''.join(post_syls[i].coda)
    #                 new_form += lengthened
    #             else:
    #                 new_form += post_syls[i].syl
    #         else:
    #             new_form += post_syls[i].syl
    #     return new_form

    # if word.etymon == 'sôlĭ' and 'Lechitic' in regions:
    #     word.transform(WestSlavicWeakYers)
    word.transform(TransformYers, type='WEAK', remove_accent=True, description='Loss of weak yers /ĭ, ŭ/ > ∅')


    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː/
    word.sub('[iu]̆j', 'ɨː', description='Contraction of diphthongs with strong yers /ĭj, ŭj/ > /ɨː/')

    # Loss of final /i/ on verbal infinitives
    if word.pos == 'VERB':
        word.sub(r'(tʲ|ʦ)i$', r'\1', description='Loss of final /i/ on verbal infinitives')

    return word

def toCzechSlovak(word, **kwargs):
    word.set_stage('Czech-Slovak')

    # Syllabification of /r, l/ between consonants, or after a consonant word finally
    word.set_rule(patterns=[r'([^aeɛiɨɪoɔũː̀́̂̌])([lɫr])(ʲ)?(?=$|[^ˈaeɛiɨɪoɔũːʲ̩̝])'], repls=[r'\1\2̩'], description='Syllabification of /r, l/')

    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

    # /ɡ/ > /ɦ/
    word.sub('ɡʲ?', 'ɦ', description='/ɡ/ > /ɦ/')

    # Vowel denasalization
    word.sub('[eɛ]̃', 'æ', description='Vowel denasalization: /ẽ/ > /æ/')
    word.sub('õː?', 'u', description='Vowel denasalization: /õ/ > /u/')

    # Strong yers /ĭ, ŭ/ > deleted
    # type='ALL' because weak yers were already lost
    word.transform(
        TransformYers, 
        strong_back='', strong_front='', type='ALL', remove_accent=True,
        description='Strong yers /ĭ, ŭ/ deleted')

    return word

def CzechVowelLength(form, n_syl, pos):
    # oversimplification because it seems to be morphosyntactically conditioned, but may work
    # at least nouns appear to require nominative singular with 1-2 syllables to be 2 morae
    # if one syllable: vowel must be long
    # if 2 syllables, both vowels must be short
    
    new_form = form[:]
    if n_syl == 1:
        # Monosyllabic nouns should be bi- or trimoraic so the vowel must be long
        # Unless the syllable is superheavy, i.e. the coda contains >1 consonant
        nMorae = countMorae(form, codaMora=True)
        # Lengthen non-final vowels in roots with fewer than 3 morae
        if nMorae < 3:
            new_form = re.sub(r'([oai])(?!ː|$)', r'\1ː', new_form)
        # If the syllable is superheavy, also shorten any long vowels except /oː/
        elif nMorae > 3:
            new_form = re.sub('(?<!o)ː', '', new_form)


    else:
        # Split form into root and theme
        match = re.search('(.*)([aeɛiɪoɔu]ː?[^aeɛiɪoɔuː]*)', form)
        if match:
            root, theme = match.groups()

            long_themes = [
                ('ADJ', 'iː') # <-ý> : ADJ; MASC, NOM, SG 
            ]
            long_root_short_themes = [
                ('NOUN', 'o'), # <-o> : NOUN; NEU, NOM, SG
                ('NOUN', 'a') # <-a> : NOUN; FEM, NOM, SG + MASC/NEU, GEN, SG
            ]
            short_root_themes = [
                ('NOUN', 'a') # <-a> : NOUN; FEM, NOM, SG + MASC/NEU, GEN, SG
            ]
            short_themes = [
            ]

            if n_syl == 2:
                # Disyllabic words with monosyllabic roots should be trimoraic 
                # If the theme is one which is allowed to be long, shorten the root
                if (pos, theme) in long_themes:
                    root = re.sub('(?<![ɛu])ː', '', root)
                    root = re.sub('uː', 'ou̯', root)
                # If the theme is one which allows long root, lengthen (non-initial) /o/ in root
                elif (pos, theme) in long_root_short_themes:
                    root = re.sub(r'(^[^ˈ]+.*)([o])', r'\1\2ː', root)

                # Else shorten the theme
                else:
                    if (pos, theme) in short_themes:
                        pass
                    theme = re.sub('ː', '', theme)

                new_form = root + theme
                
            else:
                #print(f'Warning: not yet implemented Czech vowel length rules for words with >2 syllables: {form}')
                # no relevant words found yet
                pass
    
    return new_form

def toCzech(word, **kwargs):
    word.set_stage('Czech')

    # Final obstruent devoicing
    word.devoice_dict = {d:devoice_dict[d] for d in devoice_dict}
    word.devoice_dict['ɦ'] = 'x'
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ɦ', 'ʤ'], devoice_dict=word.devoice_dict, id='final devoicing', description='Final obstruent devoicing')

    if word.accent == 'ACUTE':
        word.sub('̌ː?(?=.*[aeɛəiɪɨoɔʊ]($|[^ː]))', 'ː', description='Old acute accent becomes distinctive vowel length in pre-final syllables: /V̌/ > /Vː/')
        # unless another long vowel immediately follows
    elif word.accent == 'CIRCUMFLEX':
        word.sub('ː(?!$)', '', description='Non-final vowels shortened in words with circumflex accent')
    # Loss of pitch accent
    word.sub('[̂̌́]', '', description='Loss of other pitch accents')

    # Stress fixed on first syllable
    word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')

    # Morphosyntactically determined vowel length (WIP)
    word.count_syllables()
    word.transform(CzechVowelLength, n_syl=word.n_syl, pos=word.pos, description='Czech vowel length conditioned by syllable structure and morphology')

    # /oː/ diphthongizes to /ʊ̯o/
    word.sub('oː', 'ʊ̯o', description='/oː/ diphthongizes to /ʊ̯o/')

    # /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/
    word.multisub(
        patterns=['tʲ(?=ˈ?[æɛi])', 'dʲ(?=ˈ?[æɛi])', 'nʲ(?=ˈ?[æɛi])'],
        repls=['c', 'ɟ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/ before reflexes of <ě>, <ę>, <i>'
    )

    # Labial Cʲ > Cj
    word.sub('(?<=[pbfvm])ʲ(?!$)', 'j', description='Labial Cʲ > Cj')

    # Syllabification of /m/
    word.set_rule(patterns=[r'([^aeɛiɨɪoɔũː̀́̂̌])([m])(?=$|[^ˈaeɛiɨɪoɔũʲ̩̝ː])'], repls=[r'\1\2̩'], description='Syllabification of /m/')

    # /rʲ/ > /r̝/
    word.sub('rʲ', 'r̝', description='/rʲ/ > /r̝/')
    word.devoice_dict['r̝'] = 'r̝̊' # TODO: set dictionary of consonants to devoice as attibute of word/lect that finalDevoicing function can access  
    word.modify_rule(id='final devoicing', func=finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ɦ', 'ʤ', 'r̝'], devoice_dict=word.devoice_dict)

    # Voicing assimilation
    word.sub('(?<=[ptkfsʃx])r̝', 'r̝̊', description='Voicing assimilation')

    # Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')
    # /ʎ/ merged with /l/
    word.sub('ʎ', 'l', description='/ʎ/ merged with /l/')

    # /ɛː/ > /iː, ɛ/
    word.sub(r'jˈɛː', r'ˈiː', description='Reflex of yat /jɛː/ > /iː/ in stressed syllables')
    word.sub_syl(r'([ɲʎcɟ])ˈɛː?', r'\1ˈiː', syl_type='CLOSED', description='Reflex of yat /Jɛ/ > /iː/ in closed syllables')
    word.sub(r'jɛː', r'jɛ', description='Reflex of yat /(j)ɛː/ > /ɛ/ in unstressed syllables')
    word.sub('ɛː', 'ɛ', description='Reflex of yat /ɛː/ > /ɛ/')
    # /ʊ̯o/ > /uː/
    word.sub('ʊ̯o', 'uː', description='Monophthongization: /ʊ̯o/ > /uː/')

    # Short /i/ > /ɪ/
    word.sub('i(?!ː)', 'ɪ', description='Short /i/ > /ɪ/')

    # /mj/ > /mɲ/
    word.sub('mj', 'mɲ', description='Nasal assimilation: /mj/ > /mɲ/')

    # Fleeting vowel epenthesis to resolve illegal sequences 
    word.add_illegal_sequence(
        pattern=r'([ʧʦ]|[^aeɛiɨoɔusʲːˈ̩]{2,})(ˈ)?([^aeɛiɨoɔusʲː])(̩)?([mnɲ])',
        repl=r'\1\2ɛ\3\5',
        immediate=False,
        description='Fleeting vowel epenthesis: CN# > CɛN#'
    )

    # Depalatalization of word-final obstruents
    word.sub('c$', 't', description='Depalatalization of word-final obstruents: /c/ > /t/')
    word.sub('ɟ$', 'd', description='Depalatalization of word-final obstruents: /ɟ/ > /d/')

    # /e, æ/ > /ɛ/
    word.sub('e|æ', 'ɛ', description='/e, æ/ > /ɛ/')

    return word

def toSlovak(word, **kwargs):
    word.set_stage('Slovak')

    # Final obstruent devoicing
    word.devoice_dict = {d:devoice_dict[d] for d in devoice_dict}
    word.devoice_dict['ɦ'] = 'x'
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'z', 'ʒ', 'ɦ', 'ʤ'], devoice_dict=word.devoice_dict, id='final devoicing', description='Final obstruent devoicing')

    # /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/
    word.multisub(
        patterns=['tʲ', 'dʲ', 'nʲ'],
        repls=['c', 'ɟ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/'
    )

    # # Pitch accent turns into vowel length contrast
    # if word.accent == 'NEOACUTE':
    #     word.sub('̌ː?(?=(.*[aeɛəiɪɨoɔʊ]($|[^ː])))', 'ː', description='Neoacute (rising) pitch accent becomes distinctive vowel length: /V̌(ː)/ > /Vː/')
    #     # unless there is already a long vowel in following syllable, or unless the accented syllable is final

    # Loss of pitch accent
    # Quantity is preserved in neoacute accent, quantity in other accents lost (to be confirmed)
    if word.accent == 'NEOACUTE':
        word.sub('[̂̌́]', '', description='Pitch accents are lost (neoacute: vowel length preserved)')
    else:
        word.sub('[̂̌́]ː?', '', description='Pitch accents are lost')
    # Stress fixed on first syllable
    word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')

    # Make fleeting vowel epenthesis to resolve illegal sequences stricter 
    word.modify_rule(
        id='fleeting vowel epenthesis',
        add_patterns=[r's(ʲ?)([mnɲ]ʲ?)(?=$)', r'([st])([kr])̩?$'],
        add_repls=[r's\1e\2', r'\1o\2'],
        immediate=True)

    # /ɛː/ > /ɪ̯ɛ, ɛ/
    word.multisub(
        patterns=[r'(?<=[cɟɲ])ɛ[̀́̂̌]?ː?', r'ˈɛ[̀́̂̌]?ː?', r'ɛ[̀́̂̌]?ː?'],
        repls=[r'ɪ̯ɛ', r'ɪ̯ˈɛ', r'ɛ'],
        n_syl=1, op='>',
        description='Reflex of yat /jɛ(ː)/ > /ɛ/~/ɪ̯ɛ/'
    )
    
    # Rhythmic rule: shorten syllable when the preceding syllable is also long
    word.set_rule(func=SlovakRhythmicRule, description='Rhythmic rule: shortening of the second of two consecutive long syllables')

    # /lʲ/ > /ʎ/ word finally and before /æ/ (why? unsure)
    word.sub('lʲ(?=$|æ)', 'ʎ', description='/lʲ/ > /ʎ/ word finally and before /æ/')

    # Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')

    # /l/ > /ɫ/
    word.sub('l(?!ˈ?[iɪeɛæ])', 'ɫ', description='/l/ darkening')

    # /v/ > /ʋ/
    word.sub('v(?!ˈ?[pbtkcɟdɡfvszʃʒxɦmnɲlɫʎr])', 'ʋ', description='/v/ > /ʋ/')

    # Lenition of certain stops/affricates before another stop
    # /p/ > /f~v/
    # /ʧ/ > /ʃ/
    # /k/ > /x/ ?
    word.multisub(
        patterns=['p(?=[tkcɟdɡ])', 'b(?=[tkcɟdɡ])', 'ʧ(?=[pbtkcɟdɡ])', '[kɡ](?=[pbtkcɟdɡ])'],
        repls=['f', 'v', 'ʃ', 'x'],
        description='Lenition of certain stops/affricates before another stop'
    )

    # Long stressed /æː/ > /ɪ̯a/
    word.sub('ˈæː', 'ɪ̯ˈa', description='Long stressed /æː/ > /ɪ̯a/')

    # /æ/ merged with /a/ except after labials
    word.sub(r'(?<![ˈmpbvʋ])(ˈ)?æ', r'\1a', description='/æ/ merged with /a/ except after labials')

    # /e, o/ > /ɛ, ɔ/
    word.sub('e', 'ɛ', description='/e/ > /ɛ/')
    word.sub('o', 'ɔ', description='/o/ > /ɔ/')

    return word

def toSorbian(word, **kwargs):
    word.set_stage('Sorbian')

    # Pitch accent becomes stress accent
    word.sub(r'(.)([̃̆])?[́̀̂̌](̃)?', r'ˈ\1\2\3', description='Pitch accent becomes stress accent')

    # Vowel denasalization
    word.sub('[eɛ]̃', 'ɛ', description='Vowel denasalization: /ẽ/ > /æ/')
    word.sub('õː?', 'u', description='Vowel denasalization: /õ/ > /u/')
    
    # Short /o/ > /ɔ/
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')

    # Final obstruent devoicing
    word.devoice_dict = {d:devoice_dict[d] for d in devoice_dict}
    word.devoice_dict['ɦ'] = 'x'
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ɦ', 'ʣ', 'ʤ', 'ʥ'], devoice_dict=word.devoice_dict, id='final devoicing', description='Final obstruent devoicing')
    
    # Chain shift:
    # Non-palatalized /l/ > /ɫ/ > /w/
    # Palatalized /lʲ, ʎ/ > /l/
    word.sub('l(?!ʲ)', 'w', description='Non-palatalized /l/ > /ɫ/ > /w/')
    word.sub('lʲ|ʎ', 'l', description='Palatalized /lʲ/ > /l/')

    # Loss of palatalization except before /i, e, j/
    word.sub('ʲ(?!ˈ?[ieɛj])', '', description='Loss of palatalization except before front vowels')

    # /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/
    word.multisub(
        patterns=['tʲj?', 'dʲj?', 'sʲj?', 'zʲj?', 'nʲj?'],
        repls=['ʨ', 'ʥ', 'ɕ', 'ʑ', 'ɲ'],
        description='Palatal assibilation: /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/'
    )

    # Loss of vowel length distinctions
    word.sub('ː', '', description='Loss of vowel length distinctions')
    
    return word

def toUpperSorbian(word, **kwargs):
    word.set_stage('Upper Sorbian')

    # /ɡ/ > /ɦ/
    word.sub('ɡʲ?', 'ɦ', description='/ɡ/ > /ɦ/')

    # /r/ > /ʀ/
    word.sub('r', 'ʀ')
    
    # /v, vʲ/ > /β, ɥ/
    word.multisub(
        patterns=['v', '[vβ]ʲ'],
        repls=['β', 'ɥ'],
        description='/v, vʲ/ > /β, ɥ/'
    )
    
    return word

def toLowerSorbian(word, **kwargs):
    word.set_stage('Lower Sorbian')
    
    # Loss of initial /v/ before rounded vowels
    word.sub(r'^v(?=ˈ?[oɔu])', '', description='Loss of initial /v/ before rounded vowels')
    
    # /ʨ, ʥ/ merged with /ɕ, ʑ/
    word.multisub(
        patterns=['ʨ', 'ʥ'],
        repls=['ɕ', 'ʑ'],
        description='/ʨ, ʥ/ merged with /ɕ, ʑ/'
    )
    
    return word

def toLechitic(word, **kwargs):
    word.set_stage('Lechitic')
    
    # Loss of pitch accent
    word.sub('[̂̌́]', '', description='Loss of pitch accent')
    # Stress fixed on penultimate syllable
    word.transform(shiftStress, n_syl=-2, description='Stress fixed on penultimate syllable')

    # Strong yers /ĭ, ŭ/ > /e, o/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='ɛ', strong_front='ɛ', type='ALL', description='Strong yers /ĭ, ŭ/ > /ɛ/')

    # /ʦʲ/ > /ʦ/ (unsure)
    word.sub('ʦʲ', 'ʦ', description='/ʦʲ/ hardens to /ʦ/')

    # Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o, ě > a
    word.sub(r'ɛː?([tdszʦrln])(?!ʲ)', r'a\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: ě > a')
    word.sub(r'e([tdszʦrln])(?!ʲ)', r'o\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o')

    # Loss of vowel length on oral vowels
    word.sub('(?<!̃)ː', '', description='Loss of vowel length on oral vowels')

    # /o/ lengthens to /oː/ before word-final voiced consonants, apart from nasals
    word.sub(r'o(̃)?(?=[bdɡvzʒʐɣɦlɫʎr]+$)', r'o\1ː', description='/o/ lengthens to /oː/ before word-final voiced consonants')

    return word

def toPolish(word, **kwargs):
    word.set_stage('Old Polish')

    # Nasal vowels /ẽ/ and /õ/ merge as /ã/ (c. 12th century)
    word.sub('[eo]̃', 'ã', description='Nasal vowels /ẽ/ and /õ/ merge as /ã/')

    # Certain long vowels raise before being shortened
    # /oː/ > /uː/
    # /ãː/ > /ɔ̃ː/
    # Omitted for simplicity since they revert back to how they were before in Standard Polish, add later if necessary
    # /aː/ > /ɑ/ or /ɒ/, originally written á or å, but eventually merged back to short /a/ by the 18th century
    # /ɛː/ > /e/ > /i/ or /ɨ/, written as é in the 19th century, but eventually it merged with short /ɛ/
    word.multisub(
        patterns=['[oɔ]ː', r'ãː(?!.ʲ|ʎɲ)'], 
        repls=['uː', r'ɔ̃ː'], 
        description='Long vowel raising: /oː, ãː/ > /uː, ɔ̃ː/')

    # Short /ã/ > /ɛ̃/
    #word.sub(r'(?<![ʲˈ])(ˈ)?ã', r'\1ɔ̃', description='Short /ã/ > /ɔ̃/')
    word.sub('ãː?', 'ɛ̃', description='Short /ã/ > /ɛ̃/')

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # Final obstruent devoicing
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ', 'ʐ', 'ɦ'], description='Final obstruent devoicing')

    # Voicing assimilation
    word.sub(r'([ptkf]ʲ?)ʐ', r'\1ʂ', description='Voicing assimilation')
    word.sub(r'([ptkfsʃx]ʲ?)v(ʲ?)', r'\1f\2', description='Voicing assimilation')
    
    word.set_stage('Modern Polish')

    # /l/ > /ɫ/ > /w/
    word.sub('l(?!ʲ)', 'ɫ', description='/l/ > /ɫ/')
    word.sub('ɫ', 'w', description='/ɫ/ > /w/')

    # Velar plosives become palatalized before /i~ɨ/, causes /ɨ/ > /i/ (shared with RU+BE)
    # PL only: also labial plosives
    word.sub(r'([kɡpb])(ˈ)?[iɨ]', r'\1ʲ\2i', description='Velar and labial plosives become palatalized before /i~ɨ/, causes /ɨ/ > /i/')

    # /tʲ, dʲ, sʲ, zʲ, rʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ʐ, ɲ/
    word.multisub(
        patterns=['rʲj?(?=$|ˈ?[aeɛiɨoɔu])', 'tʲj?', 'dʲj?', 'sʲj?', 'zʲj?', 'nʲj?'],
        repls=['ʐ', 'ʨ', 'ʥ', 'ɕ', 'ʑ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, dʲ, sʲ, zʲ, rʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ʐ, ɲ/'
    )

    # /lʲ/ > /l/
    word.sub('lʲ|ʎ', 'l', description='/lʲ, ʎ/ merged with /l/')

    # Make fleeting vowel epenthesis stricter
    word.modify_rule(
        id='fleeting vowel epenthesis',
        add_patterns=[r's(ʲ?)([mnɲ]ʲ?)(?=$)'], 
        add_repls=[r's\1e\2'], 
        immediate=True)

    # Labial Cʲ > Cj
    word.multisub(
        patterns=['(?<=[pbfvm])ʲ(?!$|ˈ?i)', '(?<=[pbfvm])ʲ'], 
        repls=['j', ''], 
        description='Labial Cʲ > Cj~C'
    )

    # # Palatal assimilation (not labials)
    # word.sub('(?<=[ptkbdɡfvszxmn])(?=(.ʲ|[ɲ]))', 'ʲ', description='Palatal assimilation: CCʲ > CʲCʲ')
    # word.sub(r'ʲ([ptkbdɡʦʣʧʤfvszʃʒxrɫmn])(?!ʲ)', r'\1', description='Palatal assimilation: CʲC > CC')

    # /ʧ, ʃ, ʒ/ harden to /ʈ͡ʂ, ʂ, ʐ/
    word.multisub(patterns=['ʧʲ?', 'ʃʲ?', 'ʒʲ?'], repls=['ʈ͡ʂ', 'ʂ', 'ʐ'], description='/ʧ, ʃ, ʒ/ harden to /ʈ͡ʂ, ʂ, ʐ/')
    word.add_illegal_sequence('ɕʈ͡ʂ', 'ʂʈ͡ʂ', description='Regressive palatalization assimilation')

    # Loss of palatalization elsewhere # except after velar stops
    #word.sub('(?<![kɡ])ʲ', '', description='Loss of palatalization elsewhere')
    word.multisub(
        patterns=['ʲ(?=ˈ?i|[^ˈaɑɐeɛəiɪoɔuʊ])', 'ʲ'],
        repls=['', 'j'],
        description='Loss of palatalization elsewhere'
    )

    # # Fleeting vowel epenthesis to break up consonant clusters
    # word.sub(r'(?<![aeɛiɨou])([mnɲ])(?=$)', r'e\1', description='Fleeting vowel epenthesis: CN# > CeN#')

    # Consonant cluster simplification
    word.sub('[td]ʦ', 'ʦ', description='Consonant cluster simplification: /tʦ, dʦ/ > /ʦ/')

    # /e, o/ > /ɛ, ɔ/
    word.sub('e', 'ɛ', description='/e/ > /ɛ/')
    word.sub('o', 'ɔ', description='/o/ > /ɔ/')

    # Ṽ(C) > /VNC, Vw̃(C)/
    word.sub('̃(?=[pbfv])', 'm', description='ṼC > VNC')
    word.sub('̃(?=[tdʈʦ])', 'n', description='ṼC > VNC')
    word.sub('̃(?=[ʨʥɕʑ])', 'ɲ', description='ṼC > VNC')
    word.sub('̃(?=[kɡx])', 'ŋ', description='ṼC > VNC')
    word.sub('̃', 'w̃', description='Nasal diphthongization: Ṽ > Vw̃')

    return word

def toKashubian(word, **kwargs):
    word.set_stage('Kashubian')
    
    # /ɨ/ merged with /i/
    word.sub('ɨ', 'i', description='/ɨ/ merged with /i/')
    
    return word

# Define regions
NorthSlavic = Region(name = 'North Slavic')
NortheastSlavic = Region(name = 'Northeast Slavic', macroregion=NorthSlavic)
LechiticSorbian = Region(name = 'Lechitic-Sorbian', macroregion=NorthSlavic) # TODO: region for now, can be a Lect later

# Define lects
CommonSlavic = Lect(
    name = "Common Slavic",
    innovations = [toCommonSlavic]
)

ProtoWestSlavic = Lect(
    name = "Proto-West Slavic",
    ancestor = CommonSlavic,
    innovations = [toWestSlavic]   
)

Czech = Lect(
    name = "Czech",
    ancestor = ProtoWestSlavic,
    innovations = [toCzechSlovak, toCzech],
    regions = [NorthSlavic]
)

Slovak = Lect(
    name = "Slovak",
    ancestor = ProtoWestSlavic,
    innovations = [toCzechSlovak, toSlovak]
)

UpperSorbian = Lect(
    name = "Upper Sorbian",
    ancestor = ProtoWestSlavic,
    innovations = [toSorbian, toUpperSorbian],
    regions = [LechiticSorbian]
)

LowerSorbian = Lect(
    name = "Lower Sorbian",
    ancestor = ProtoWestSlavic,
    innovations = [toSorbian, toLowerSorbian],
    regions = [LechiticSorbian]
)

ProtoLechitic = Lect(
    name = "Proto-Lechitic",
    ancestor = ProtoWestSlavic,
    innovations = [toLechitic],
    regions = [LechiticSorbian]
)

Polish = Lect(
    name = "Polish",
    ancestor = ProtoLechitic,
    innovations = [toPolish],
)

Kashubian = Lect(
    name = "Kashubian",
    ancestor = ProtoLechitic,
    innovations = [toKashubian]
)

ProtoEastSlavic = Lect(
    name = "Proto-East Slavic",
    ancestor = CommonSlavic,
    innovations = [toEastSlavic],
    regions = [NorthSlavic]
)

Russian = Lect(
    name = "Russian",
    ancestor = ProtoEastSlavic,
    innovations = [toRussian],
    regions = [NortheastSlavic]
)

Ruthenian = Lect(
    name = "Ruthenian",
    ancestor = ProtoEastSlavic,
    innovations = [toRuthenian],
)

Belarusian = Lect(
    name = "Belarusian",
    ancestor = Ruthenian,
    innovations = [toBelarusian],
    regions = [NortheastSlavic]
)

Ukrainian = Lect(
    name = "Ukrainian",
    ancestor = Ruthenian,
    innovations = [toUkrainian],
    regions = [NorthSlavic]
)

ProtoSouthSlavic = Lect(
    name = "Proto-South Slavic",
    ancestor = CommonSlavic,
    innovations = [toSouthSlavic]
)

Slovenian = Lect(
    name = 'Slovenian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toSlovenian]
)

Kajkavian = Lect(
    name = 'Kajkavian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toKajkavian]
)

Chakavian = Lect(
    name = 'Čakavian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toChakavian]
)

Croatian = Lect(
    name = 'Croatian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toShtokavian, toCroatian]
)

Serbian = Lect(
    name = 'Serbian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toShtokavian, toSerbian]
)

Bulgarian = Lect(
    name = 'Bulgarian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSoutheastSlavic, toBulgarian]
)

Macedonian = Lect(
    name = 'Macedonian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSoutheastSlavic, toMacedonian]
)

# TODO: can make Southeast/Southwest Slavic into regions within South Slavic?
# TODO: can make Czech/Slovak as region within West Slavic?

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='Slavic/SlavicReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='Proto-Slavic', help='Ancestral variety')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False)
    args = parser.parse_args()

    lang_functions = {
        'Czech':Czech,
        'Slovak':Slovak,
        'Upper Sorbian':UpperSorbian,
        'Lower Sorbian':LowerSorbian,
        'Polish':Polish,
        'Kashubian':Kashubian,
        'Ukrainian':Ukrainian,
        'Belarusian':Belarusian,
        'Russian':Russian,
        'Bulgarian':Bulgarian,
        'Macedonian':Macedonian,
        #'Serbian':Serbian,
        'Štokavian':Croatian,
        #'Čakavian (Cres)':CresChakavian,
        #'Čakavian (Istra)':IstrianChakavian,
        #'Kajkavian':Kajkavian,
        'Slovenian':Slovenian,
    }

    # Reconstruct all available languages by default
    if args.langs is None:
        langs = list(lang_functions.keys())
    else:
        langs = args.langs

    if args.words is not None:
        for word in args.words:
            for lang in langs:
                s = ''
                func = lang_functions[lang.upper()].reflex
                if type(func) == tuple:
                    func, kwargs = func
                else:
                    kwargs = {}
                reflex = func(word, **kwargs)
                l1 = f'{args.ancestor} /{word}/' 
                l2 = f'\t>{lang}: /{reflex.form}/ ({reflex.n_changes} changes)'
                s += '\n\n' + l1 + '\n' + l2
                changes = reflex.trace_changes()
                s += '\n' + changes
                print(s)
            print('\n')
        exit()


    if 'test' in args.do:
        test_data = load_reconstruction_file(args.file, args.ancestor, sep=args.sep)


        for lang in langs:
            try:
                func = lang_functions[lang].reflex
                if isinstance(func, tuple):
                    func, kwargs = func
                else:
                    kwargs = {}
                lang_name = ''.join([w[0].upper() + w[1:].lower() for w in lang.split()])
                test_forms([lang], func, test_data, trace_incorrect=True, trace_correct=True, warn_unused=args.warn_unused, log=f'Slavic/{lang_name}Evolution.txt', **kwargs)
            except KeyError:
                raise KeyError(f'Variety "{lang}" not found in {args.file}')