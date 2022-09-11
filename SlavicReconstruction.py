from collections import defaultdict
import argparse, os, re


class Word:
    def __init__(self, form):
        self.form = form
        self.forms = [form]
        self.etymon = self.forms[0]
        self.subs = {}
        self.transforms = {}
        self.stages = []
        self.n_changes = 0
        
    def add_form(self, new_form):
        if new_form != self.forms[-1]:
            self.n_changes += 1
        self.forms.append(new_form)
        self.form = new_form

    def transform(self, func, description='', **kwargs):
        form = self.form
        new_form = func(form, **kwargs)
        self.transforms[len(self.forms)] = description
        self.add_form(new_form)

    def sub(self, pattern, repl, description=''):
        form = self.forms[-1]
        matches = re.findall(pattern, form)
        new_form = re.sub(pattern, repl, form)
        if new_form != form:
            self.subs[len(self.forms)] = matches, repl
        if description == '':
            description = f'/{pattern}/ -> /{repl}/'
        self.transforms[len(self.forms)] = description
        self.add_form(new_form)

    def trace_changes(self, outfile=None):
        if len(self.forms) < 2:
            print(f'No changes to {self.etymon}')
            return #end function
            
        changes = [f'{self.etymon}\t\tEtymon']
        for i in range(1, len(self.forms)):
            old, new = self.forms[i-1], self.forms[i]
            if old != new:
                description = self.transforms[i]
                changes.append(f'{old} > {new}\t{description}')
        changes.append(f'{self.form}\t\tFinal form')
        changes = '\n'.join(changes)
        if outfile:
            changes = re.sub(' > ', '\t', changes)
            with open(outfile, 'w') as f:
                f.write(changes)
        else:
            print(changes)


def load_reconstruction_file(input_file, parent, sep='\t'):
    contents = []
    with open(input_file, 'r') as f:
        lines = f.readlines()
        contents.extend([l.strip() for l in lines])

    header = contents[0]
    languages = header.split(sep)[1:]
    try:
        parent_i = languages.index(parent) + 1 # plus 1 because gloss is the first line item
        languages = [lang for lang in languages if lang != parent]
    except ValueError:
        #parent_i = len(languages)
        #languages.append(parent)
        print(f'Error: parent "{parent}" not found')
        raise ValueError
    
    test_data = defaultdict(lambda:defaultdict(lambda:[]))
    for line in contents[1:]:
        line = line.split(sep)
        concept = line[0]
        reflexes = [line[i].split(' / ')[-1] for i in range(1,len(line)) if i != parent_i]
        etymon = line[parent_i].split(' / ')[-1]
        if etymon != '':
            for lang, reflex in zip(languages, reflexes):
                if reflex != '':
                    if not reflex.startswith('*'):
                        forms = reflex.split(' / ')[-1].split('~')
                        test_data[(concept, etymon)][lang].extend(forms)
    return test_data


def test_forms(langs, func, test_data, print_incorrect=True, print_correct=False):
    for lang in langs:
        correct = []
        incorrect = []
        changes = []
        for entry in test_data:
            concept, etymon = entry
            if lang in test_data[entry]:
                reflex = func(etymon)
                hyp = reflex.form
                refs = test_data[entry][lang]
                if hyp in refs:
                    correct.append((concept, etymon, reflex))
                    changes.append(reflex.n_changes)
                else:
                    incorrect.append((concept, etymon, reflex, refs))
        accuracy = (len(correct) / (len(correct)+len(incorrect)))*100
        avg_changes = sum(changes) / len(changes)
        print(f'{lang}: {round(accuracy, 1)}% (average {round(avg_changes, 1)} changes)')
        if print_incorrect:
            for concept, etymon, reflex, refs in incorrect:
                hyp = reflex.form
                print(f'"{concept}": /{etymon}/')
                print(f'\t>{lang}: */{hyp}/ - /{"~".join(refs)}/')
                reflex.trace_changes()
                print('\n')
        if print_correct:
            for concept, etymon, reflex in correct:
                hyp = reflex.form
                print(f'"{concept}": /{etymon}/')
                print(f'\t>{lang}: /{hyp}/ ({reflex.n_changes} changes)')
                #reflex.trace_changes()
                print('\n')


#%%

def final_devoicing(word, phones):
    devoice_dict = {'b':'p', 'd':'t', 'ɟ':'c', 'ɡ':'k', 'ʣ':'ʦ', 'ʤ':'ʧ', 'ʥ':'ʨ', 'v':'f', 'ð':'θ', 'z':'s', 'ʒ':'ʃ', 'ɣ':'x'}
    for phone in phones:
        word = re.sub(f'{phone}$', devoice_dict[phone], word)
    return word

def HavliksLaw(word):
    """Havlík's law describes the pattern in which weak and strong yers occur. 
    Counting from the last yer in a word, the final yer is weak, 
    the previous yer is strong, the previous yer is weak, etc., 
    until a full vowel is reached, and then the pattern is started 
    again with alternating weak then strong yers."""

    #Identify indices of yers in reverse order
    yers_i = defaultdict(lambda:[])
    yer = ['weak', 'strong']
    for i in range(len(word)-1,-1,-1):
        ch = word[i]
        if ch == '̆': #short diacritic, only found with yers
            yers_i[yer[0]].append(i)
            yer.reverse()
        elif ch in ['a', 'e', 'i', 'o', 'u']:
            try:
                if word[i+1] != '̆':
                    yer = ['weak', 'strong']
            except IndexError:
                pass

    weak = sorted([i for i in yers_i['weak']], reverse=True)
    strong = sorted([i for i in yers_i['strong']], reverse=True)

    return weak, strong

def TransformStrongYers(form, strong_yer):
    weak, strong = HavliksLaw(form)
    form = list(form)
    for i in strong:
        form[i-1] = strong_yer
        form[i] = ''
    return ''.join(form)

def TransformWeakYers(form, weak_yer):
    weak, strong = HavliksLaw(form)
    form = list(form)
    for i in weak:
        form[i-1] = weak_yer
        form[i] = ''
    return ''.join(form)

def NeostokavianShift(form):
    """Shift the pitch accent to the preceding syllabic unit"""
    form = list(form)
    pitch_accents = ['́', '̀', '̂', '̌']
    pitch_accent_i = 0
    for p in pitch_accents:
        if p in form:
            pitch_accent = p
            pitch_accent_i += form.index(pitch_accent)
            break
    if pitch_accent_i > 1:
        shifted = False
        for i in range(max(pitch_accent_i-2, 0),-1,-1): #start from after the vowel preceding the pitch accent diacritic
            if form[i] in ['a', 'e', 'ɛ', 'i', 'ɨ', 'o', 'u', '̩']: #vowels + syllabic diacritic
                form[i] += pitch_accent
                shifted = True
                break
        if shifted:
            del form[pitch_accent_i]
    return ''.join(form)

def SlovakRhythmicRule(form):
    #Rhythmic rule: shorten syllable when the preceding syllable is also long
    syllables = {}
    for pattern, label in zip(['([ɪʊ]̯)[aeɛo)]', '[aeɛiou]ː', '[rɫ]̩ː', '(?<![ɪʊ]̯)[aeɛiou](?!ː)'], ['long', 'long', 'long', 'short']):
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


#%%
def ProtoSlavic2Slavic(word):
    word = Word(word)

    #Monophthongization of diphthongs /aj, (j)aw, ej/ -> /eː, u, i/
    word.sub('aj', 'eː', 'Monophthongization: /aj/ -> /eː/')
    word.sub('j?aw', 'u', 'Monophthongization: /(j)aw/ -> /u/')
    word.sub('ej', 'i', 'Monophthongization: /ej/ -> /i/')
    # word = re.sub('aj', 'eː', word)
    # word = re.sub('j?aw', 'u', word)
    # word = re.sub('ej', 'i', word)

    #Addition of /j/ before word-initial front vowels
    word.sub('(?<!.)(?=[ieɛ])', 'j', description='Addition of /j/ before word-initial front vowels')

    word.stages.append(('Common Slavic', word.form))
    
    return word

def Slavic2EastSlavic(word):
    word = ProtoSlavic2Slavic(word)

    #Palatalization of certain consonants before front vowels <i, ь, e, ę, ě> /i, ĭ, e, ẽ, ɛː/
    word.sub('(?<![ʲjʦ])(?=[ieɛ])', 'ʲ', description='Palatalization before front vowels <i, ь, e, ę, ě> /i, ĭ, e, ẽ, ɛː/')

    #/tl, dl/ -> /l/
    word = re.sub('[td]l', 'l', word)

    word.stages.append(('East Slavic', word.form))

    return word

def Slavic2SouthSlavic(word):
    word = ProtoSlavic2Slavic(word)

    #Palatalization of certain consonants before <ě> /ɛː/
    word.sub('(?<![ʲjʦ])(?=ɛ)', 'ʲ', description='Palatalization of certain consonants before <ě> /ɛː/')

    #Loss of short vowels
    #word.sub(r'(?<![aeɛiourl])[iu]̆([̂̌])([aeɛiourl])', r'\2\1', 'Loss of short vowels')
    #word.sub('[iu]̆', '', 'Loss of short vowels')

    #Palatal assimilation
    word.sub('(?<=[ptkbdɡszx])(?=([fv]ʲ))', 'ʲ', description='Palatal assimilation: CCʲ -> CʲCʲ')
    #word.sub(r'ʲ([ptkbdɡʦʣʧʤfvszʃʒxrɫmn])(?!ʲ)', r'\1', description='Palatal assimilation: CʲC -> CC')

    #/kʲ, ɡʲ/ -> /ʦ, ʣ/
    word.sub('kʲ', 'ʦ')
    word.sub('ɡʲ', 'ʣ')

    #Strong yers /ĭ, ŭ/ -> /ə/
    word.transform(TransformStrongYers, strong_yer='ə', description='Strong yers /ĭ, ŭ/ -> /ə/')
    
    #Loss of weak yers /ĭ, ŭ/
    word.transform(TransformWeakYers, weak_yer='', description='Loss of weak yers: /ĭ, ŭ/ -> ∅')

    #Simplification of consonant clusters
    #/tl, dl/ -> /l/
    word.sub('[td]l', 'l', '/tl, dl/ -> /l/')
    word.sub('[td]ʦ', 'ʦ', '/tʦ, dʦ/ -> /ʦ/')

    #/ɨ/ -> /i/
    word.sub('ɨ', 'i', description='/ɨ/ -> /i/')

    word.stages.append(('South Slavic', word.form))

    return word

def Slavic2SouthwestSlavic(word):
    word = Slavic2SouthSlavic(word)

    #Loss of palatalization except /lʲ, nʲ/
    word.sub('(?<![ln])ʲ', '', description='Loss of palatalization except /lʲ, nʲ/')

    #/ʣ/ -> /z/
    word.sub('ʣ', 'z')

    #/v/ -> /ʋ/
    word.sub('v', 'ʋ')

    word.stages.append(('Southwest Slavic', word.form))

    return word

def Slavic2Slovenian(word):
    word = Slavic2SouthwestSlavic(word)

    word.stages.append(('Slovenian', word.form))

    return word

def Slavic2Croatian(word):
    word = Slavic2SouthwestSlavic(word)

    #/l/ -> /w/ in syllable coda
    word.sub('l(?=[ptkbdɡʦʣʧʤfvszʃʒxrmn]([ptkbdɡʦʣʧʤfvszʃʒxrmn]|$))', 'w', description='/l/ -> /w/ in syllable coda')

    #/Vw/ -> /uː/
    word.sub('[aeɛəiou][̂̌]?ː?w', 'uː')

    #/ə/ -> /a, ∅/
    word.sub('ə(?![̂̌]r)', 'a', description='Strong yer reflex /ə/ -> /a/')
    word.sub(r'ə([̂̌])r', r'r\1', description='Strong yer reflex /ə/ deleted before /r/')

    #Syllabification of /r, l/
    word.sub(r'([rl][̂̌])', r'\1̩', description='Syllabification of /r, l/')

    #Denasalization: /ẽ, õ/ -> /eː, uː/
    word.sub('ẽ', 'eː', description='Denasalization: /ẽ/ -> /eː/')
    word.sub('õ', 'uː', description='Denasalization: /õ/ -> /uː/')

    #Rising tones in initial syllables of polysyllabic words shift to falling tones 
    if len(re.findall('[aeɛiou̩]', word.form)) > 1:
        word.sub(r'(^[^aeɛiou̩]*[aeɛiou̩])̌(?=.*[aeɛiou̩])', r'\1̂', description='Rising tones in initial syllables of polysyllabic words shift to falling tones')
        
    #Falling tones added to unaccented monosyllabic words
    if len(re.findall('[aeɛiou̩]', word.form)) == 1:
        if len(re.findall('[̂̌]', word.form)) == 0:
            word.sub(r'([aeɛiou̩])', r'\1̂', 'Falling tones added to unaccented monosyllabic words')

    #Fleeting vowel epenthesis to break up word-final consonant clusters
    word.sub(r'([ptkbdɡ])([ptkbdɡfvszmn]ʲ?)$', r'\1a\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.sub(r'([fvszʃʒx])([mn]ʲ?)$', r'\1a\2', description='Fleeting vowel epenthesis to break up consonant clusters')

    #Shift pitch accent to preceding syllable
    word.transform(NeostokavianShift, description='Neo-Štokavian accent shift')

    #Rising tones shift to falling tones in monosyllabic words
    word.sub('̌(?!.*[aeɛiou̩])', '̂', description='Rising tones shift to falling tones in monosyllabic words')

    #/ɛ/ -> /je/
    word.sub('(?<!ʲ)ɛ', 'je', description='/ɛ/ -> /je/')
    word.sub('(?<=ʲ)ɛ', 'e', description='/ɛ/ -> /(j)e/')

    #Palatal fortition: /lʲ, nʲ/ -> /ʎ, ɲ/
    word.sub('lʲ', 'ʎ', description='Palatal fortition: /lʲ/ -> /ʎ/')
    word.sub('nʲ', 'ɲ', description='Palatal fortition: /nʲ/ -> /ɲ/')

    word.stages.append(('Croatian', word.form))

    return word


def Slavic2WestSlavic(word):
    word = ProtoSlavic2Slavic(word)

    #Palatalization of certain consonants before front vowels <i, ь, e, ę, ě> /i, ĭ, e, ẽ, ɛː/
    word.sub('(?<![ʲjʦʃʒ])(?=[ieɛ])', 'ʲ', description='Palatalization before front vowels <i, ь, e, ę, ě> /i, ĭ, e, ẽ, ɛː/')

    #/mlʲ/ -> /mj/
    word.sub('mlʲ', 'mj', description='/mlʲ/ -> /mj/')

    #Strong yers /ĭ, ŭ/ -> /e/
    word.transform(TransformStrongYers, strong_yer='ɛ', description='Strong yers /ĭ, ŭ/ -> /ɛ/')

    #Loss of weak yers /ĭ, ŭ/
    word.transform(TransformWeakYers, weak_yer='', description='Loss of weak yers: /ĭ, ŭ/ -> ∅')

    #Loss of pitch accent
    word.sub('[̂̌]', '', description='Loss of pitch accent')

    #Final devoicing
    word.transform(final_devoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')

    word.stages.append(('West Slavic', word.form))

    return word

def Slavic2Czechoslovak(word):
    word = Slavic2WestSlavic(word)

    #/tʲ, dʲ, nʲ/ -> /c, ɟ, ɲ/
    word.sub('tʲ', 'c', description='Palatalization strengthening: /tʲ/ -> /c/')
    word.sub('dʲ', 'ɟ', description='Palatalization strengthening: /dʲ/ -> /ɟ/')
    word.sub('nʲ', 'ɲ', description='Palatalization strengthening: /nʲ/ -> /ɲ/')

    #/ɨ/ -> /i/
    word.sub('ɨ', 'i', description='/ɨ/ -> /i/')

    #/ɡ/ -> /ɦ/
    word.sub('ɡ', 'ɦ', description='/ɡ/ -> /ɦ/')

    #Vowel denasalization
    word.sub('[eɛ]̃', 'æ', description='Vowel denasalization: /ẽ/ -> /æ/')
    word.sub('õ', 'u', description='Vowel denasalization: /õ/ -> /u/')

    #Contraction of diphthongs /ej/ -> /iː/
    word.sub('ɛj', 'iː', description='/ɛj/ -> /iː/')

    word.stages.append(('Czech-Slovak', word.form))

    return word


def Slavic2Czech(word):
    word = Slavic2Czechoslovak(word)

    #Labial Cʲ -> Cj
    word.sub('(?<=[pbfvm])ʲ(?!$)', 'j', description='Labial Cʲ -> Cj')

    #/rʲ/ -> /r̝/
    word.sub('rʲ', 'r̝', description='/rʲ/ -> /r̝/')

    #Voicing assimilation
    word.sub('(?<=[ptkfsʃx])r̝', 'r̝̊', description='Voicing assimilation')

    #Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')

    #/ɛː/ -> /iː, ɛ/
    word.sub('jɛː', 'iː', description='Reflex of yat /jɛː/ -> /iː/')
    word.sub('ɛː', 'ɛ', description='Reflex of yat /ɛː/ -> /ɛ/')

    #Short /i/ -> /ɪ/
    word.sub('i(?!ː)', 'ɪ', description='Short /i/ -> /ɪ/')

    #/mj/ -> /mɲ/
    word.sub('mj', 'mɲ', description='Nasal assimilation: /mj/ -> /mɲ/')

    #Depalatalization of word-final obstruents
    word.sub('c$', 't', description='Depalatalization of word-final obstruents: /c/ -> /t/')
    word.sub('ɟ$', 'd', description='Depalatalization of word-final obstruents: /ɟ/ -> /d/')

    #/e, æ/ -> /ɛ/
    word.sub('e|æ', 'ɛ', description='/e, æ/ -> /ɛ/')

    word.stages.append(('Czech', word.form))

    return word

def Slavic2Slovak(word):
    word = Slavic2Czechoslovak(word)

    #Fleeting vowel epenthesis to break up consonant clusters
    word.sub(r'(?<![aeɛiɨou]ː)([mnɲ]ʲ?)(?=$)', r'e\1', description='Fleeting vowel epenthesis: CN# -> CeN#')
    word.sub(r'(?<![aeɛiɨou])([mnɲ]ʲ?)(?=$)', r'e\1', description='Fleeting vowel epenthesis: CN# -> CeN#')

    #Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')

    #/ɛː/ -> /ɪ̯ɛ/
    word.sub('ɛː', 'ɪ̯ɛ', description='Reflex of yat /jɛː/ -> /ɪ̯ɛ/')

    #Rhythmic rule: shorten syllable when the preceding syllable is also long
    word.transform(SlovakRhythmicRule, description='Rhythmic rule: shortening of the second of two consecutive long syllables')

    #/l/ -> /ɫ/
    word.sub('l', 'ɫ', description='/l/ darkening')

    #/v/ -> /ʋ/
    word.sub('v', 'ʋ', description='/v/ -> /ʋ/')

    #/e, o/ -> /ɛ, ɔ/
    word.sub('e', 'ɛ', description='/e/ -> /ɛ/')
    word.sub('o', 'ɔ', description='/o/ -> /ɔ/')

    word.stages.append(('Slovak', word.form))

    return word

def Slavic2Polish(word):
    word = Slavic2WestSlavic(word)

    #/õ/ -> /võ/ word-initially
    word.sub('^õ', 'võ', description='/õ/ -> /võ/ word-initially')

   #Contraction of diphthong /ɛj/ -> /ɨ/
    word.sub('ɛj', 'ɨ', description='Contraction of diphthong /ɛj/ -> /ɨ/')

    #Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o, ě > a
    word.sub(r'ɛː?([tdszʦrln])(?!ʲ)', r'a\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: ě > a')
    word.sub(r'e([tdszʦrln])(?!ʲ)', r'o\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o')

    #Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    #Voicing assimilation
    word.sub('(?<=[ptkf])ʐ', 'ʂ', description='Voicing assimilation')
    word.sub('(?<=[ptkfsʃx])v', 'f', description='Voicing assimilation')

    #/l/ -> /ɫ/ -> /w/
    word.sub('l(?!ʲ)', 'ɫ', description='/l/ -> /ɫ/')
    word.sub('ɫ', 'w', description='/ɫ/ -> /w/')

    #/lʲ/ -> /l/
    word.sub('lʲ', 'l', description='/lʲ/ -> /l/')

    #Labial Cʲ -> Cj
    word.sub('(?<=[pbfvm])ʲ(?!$)', 'j', description='Labial Cʲ -> Cj')

    #Palatal assimilation (not labials)
    word.sub('(?<=[ptkbdɡfvszxmn])(?=(.ʲ|[ɲ]))', 'ʲ', description='Palatal assimilation: CCʲ -> CʲCʲ')
    word.sub(r'ʲ([ptkbdɡʦʣʧʤfvszʃʒxrɫmn])(?!ʲ)', r'\1', description='Palatal assimilation: CʲC -> CC')

    #/tʲ, dʲ, sʲ, zʲ, rʲ, nʲ/ -> /ʨ, ʥ, ɕ, ʑ, ʐ, ɲ/
    word.sub('tʲ', 'ʨ', description='Palatalization strengthening: /tʲ/ -> /ʨ/')
    word.sub('dʲ', 'ʥ', description='Palatalization strengthening: /dʲ/ -> /ʥ/')
    word.sub('sʲ', 'ɕ', description='Palatalization strengthening: /sʲ/ -> /ɕ/')
    word.sub('zʲ', 'ʑ', description='Palatalization strengthening: /zʲ/ -> /ʑ/')
    word.sub('rʲ', 'ʐ', description='Palatalization strengthening: /rʲ/ -> /ʐ/')
    word.sub('nʲ', 'ɲ', description='Palatalization strengthening: /nʲ/ -> /ɲ/')

    #Loss of palatalization elsewhere, except after velar stops
    word.sub('(?<![kɡ])ʲ', '', description='Loss of palatalization elsewhere')

    #Fleeting vowel epenthesis to break up consonant clusters
    word.sub(r'(?<![aeɛiɨou])([mnɲ])(?=$)', r'e\1', description='Fleeting vowel epenthesis: CN# -> CeN#')

    #Consonant cluster simplification
    word.sub('[td]ʦ', 'ʦ', description='Consonant cluster simplification: /tʦ, dʦ/ -> /ʦ/')

    #/e, o/ -> /ɛ, ɔ/
    word.sub('e', 'ɛ', description='/e/ -> /ɛ/')
    word.sub('o', 'ɔ', description='/o/ -> /ɔ/')

    #Ṽ(C) -> /VNC, Vw̃(C)/
    word.sub('̃(?=[pb])', 'm', description='ṼC -> VNC')
    word.sub('̃(?=[td])', 'n', description='ṼC -> VNC')
    word.sub('̃(?=[ʨʥ])', 'ɲ', description='ṼC -> VNC')
    word.sub('̃(?=[kɡ])', 'ŋ', description='ṼC -> VNC')
    word.sub('̃', 'w̃', description='Nasal diphthongization: Ṽ -> Vw̃')

    word.stages.append(('Polish', word.form))

    return word

if __name__ == "__main__":
    test_data = load_reconstruction_file('SlavicReconstruction.csv', 'Proto-Slavic', sep=',')

    for lang, func in zip(['Štokavian', 'Slovak', 'Czech', 'Polish'], [Slavic2Croatian, Slavic2Slovak, Slavic2Czech, Slavic2Polish]):
        test_forms([lang], func, test_data, print_correct=True)
        print('\n')
        #write_forms(start_forms=[entry[1] for entry in test_data if 'FRENCH' in test_data[entry]], funcs=[Latin2Romance, Latin2WesternRomance, Latin2GalloRomance, Latin2OldFrench, Latin2MiddleFrench, Latin2ModernFrench],
        #func_labels=['ROMANCE', 'WESTERN ROMANCE', 'GALLO-ROMANCE', 'OLD FRENCH', 'MIDDLE FRENCH' 'FRENCH'], outfile='French_evolution.tsv')
        