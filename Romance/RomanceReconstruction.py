from collections import defaultdict
import argparse, os, re

def strip_ch(txt, chs=[]):
    return ''.join([ch for ch in txt if ch not in chs])

class Word:
    def __init__(self, form):
        self.form = form
        self.forms = [form]
        self.etymon = self.forms[0]
        self.subs = {}
        self.transforms = {}
        self.n_changes = 0
        self.stage = ''
        self.stages = defaultdict(lambda:[])
        self.stage_indices = {}
        
    def add_form(self, new_form):
        if new_form != self.forms[-1]:
            self.n_changes += 1
        new_form = new_form.strip()
        self.forms.append(new_form)
        self.form = new_form
        if self.stage != '':
            self.stages[self.stage].append(new_form)
    
    def set_stage(self, stage):
        self.stage = stage
        self.stage_indices[self.n_changes + 1] = stage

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
        
        #Auto-generate a description if none is provided based on what matched
        if description == '':
            m = []
            for match in matches:
                if type(match) == tuple:
                    match = set(match)
                    m.extend(match)
                else:
                    m.append(match)
            matches = ', '.join(set(m))
            description = f'/{matches}/ -> /{repl}/'

        self.transforms[len(self.forms)] = description
        self.add_form(new_form)
    
    def multisub(self, patterns, repls, description=''):
        for pattern, repl in zip(patterns, repls):
            self.sub(pattern, repl, description)

    def trace_changes(self, outfile=None):
        if len(self.forms) < 2:
            print(f'No changes to {self.etymon}')
            return #end function
        
        changes = [f'{self.etymon}\t\tEtymon']
        stage_counter = 1
        n_changes = 0
        for i in range(1, len(self.forms)):
            old, new = self.forms[i-1], self.forms[i]
            if old != new:
                n_changes += 1
                old_desc, new_desc = changes[-1].split('\t')[1], self.transforms[i]
                if old_desc != new_desc:
                    if n_changes in self.stage_indices:
                        stage = self.stage_indices[n_changes]
                        changes.append(f'STAGE {stage_counter}: {stage.upper()}')
                        stage_counter += 1
                    changes.append(f'{old} > {new}\t{new_desc}')
                #When multiple changes occur consecutively but the descriptions are the same, combine all the changes into one line
                else:
                    prev_form = changes[-1].split(' > ')[0]
                    changes[-1] = prev_form + f' > {new}\t{new_desc}'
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
        contents.extend([strip_ch(l.strip(), ['\ufeff']) for l in lines])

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
        reflexes = [line[i] for i in range(1,len(line)) if i != parent_i]
        #reflexes = [reflex for reflex in reflexes if reflex.startswith('\*') == False]
        etymon = line[parent_i].split(' / ')[-1]
        if etymon != '':
            for lang, reflex in zip(languages, reflexes):
                if reflex != '':
                    if reflex[0] != '*':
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
                    changes.append(reflex.n_changes) #needs to be adjusted since some changes are combined, see trace_changes
                else:
                    incorrect.append((concept, etymon, reflex, refs))
        n_correct = len(correct)
        total = n_correct + len(incorrect)
        accuracy = (n_correct / total)*100
        try:
            avg_changes = sum(changes) / len(changes)
        except  ZeroDivisionError:
            avg_changes = 0
        print(f'{lang}: {round(accuracy, 1)}% [{n_correct}/{total}] (average {round(avg_changes, 1)} changes)')
        if print_incorrect:
            for concept, etymon, reflex, refs in incorrect:
                hyp = reflex.form
                print(f'"{concept}": /{etymon}/')
                print(f'\t>{lang}: */{hyp}/ - /{"~".join(refs)}/')
                reflex.trace_changes()
                print('\n')
        for concept, etymon, reflex in correct:
            hyp = reflex.form
            print(f'"{concept}": /{etymon}/')
            print(f'\t>{lang}: /{hyp}/ ({reflex.n_changes} changes)')
            if print_correct:
                reflex.trace_changes()
            print('\n')

#%%

#General phonological functions
def degeminate(word, phones):
    for phone in phones:
        word = re.sub(f'{phone}{phone}', phone, word)
        word = re.sub(f'{phone}ː', phone, word)
    return word

def final_devoicing(word, phones):
    devoice_dict = {'b':'p', 'd':'t', 'ɡ':'k', 'ʣ':'ʦ', 'ʤ':'ʧ', 'ʥ':'ʨ', 'v':'f', 'ð':'θ', 'z':'s', 'ʒ':'ʃ'}
    for phone in phones:
        word = re.sub(f'{phone}$', devoice_dict[phone], word)
    return word

#%%
def Latin2Romance(word):
    word = Word(word)
    word.set_stage('Vulgar Latin/Proto-Romance')
    
    #Monophthongization: /ae̯, oe̯/ -> /ɛː, eː/
    word.multisub(
        patterns = ['ae̯', 'oe̯'],
        repls=['ɛː', 'eː'],
        description='Monophthongization: /ae̯, oe̯/ -> /ɛː, eː/'
    )

    #/w/ -> /β/ -> /v/
    word.sub('w', 'β')

    #/au̯/ -> /aw/
    word.sub('au̯', 'aw')

    #/oː, u/ lower to /ɔ/ before /β/
    word.sub('(oː|u)(?=β)', 'ɔ', description='/oː, u/ lower to /ɔ/ before /β/')

    #/Vː/ -> /V/
    word.sub('(?<=[aeɛiou])ː', '', description='Loss of vowel length distinctions')

    #/β/ -> /v/
    word.sub('β', 'v')

    #/h/ -> ø
    word.sub('h', '', description='/h/ -> ø')

    #/ɫ/ -> /l/
    word.sub('ɫ', 'l')

    #/uɔ/ -> /ɔ/ (unsure of timing)
    word.sub('uɔ', 'ɔ')

    #/ɪV, iV, eV/ -> /jV/ -> /ʲV/
    word.multisub(
        patterns=['(?<=^)[ɪie](?=ˈ*[aeɛiɪoɔuʊ])', '(?<=ʲ)[ɪie](?=ˈ*[aeɛiɪoɔuʊ])'],
        repls=['j', 'j'],
        description='Diphthongization of /ɪ, i, e/ + V'
    )
    word.sub('(?<![ˈʎɲ])[ɪie](?=ˈ*[aeɛiɪoɔuʊ])', 'ʲ', description='Palatalization: C + /i, ɪ, e/ + V -> CʲV')
    word.sub('lʲj', 'ʎʎ', description='Palatal cluster simplification')

    #/nʲ/ -> /ɲ/
    word.sub('nʲː?', 'ɲ', description='Palatal fortition: /nʲ/ -> /ɲ/')

    #Dissimilation: /kʷ, ɡʷ/ -> /k, ɡ/ when there is a labialized velar later in the following syllable
    word.sub('ʷ(?=.+ʷ)', '', description='Dissimilation: /kʷ, ɡʷ/ -> /k, ɡ/ when there is a labialized velar in the following syllable')

    #Final /-er/ > /-re/, /-or/ > /-ro/
    word.sub(r'([eɛoɔ])r$', r'r\1', 'Metathesis of final /Er, Or/ -> /rE, rO/')

    #/ʊ/ deleted between /k, ɡ, t/ (also /p, f/?) and /l, r/
    word.sub('(?<=[ptkɡ])ʊ(?=[lr]ˈ?[aeɛiɪoɔuʊ])', '', description='/ʊ/ deleted between /k, ɡ, t/ and intervocalic /l, r/')
 
    #/tl/ -> /kl/
    word.sub('tl', 'kl', description='/tl/ -> /kl/')

    #/pl, kl, fl/ -> /pʎ, kʎ, fʎ/
    word.sub('(?<=[pkf])l', 'ʎ', description='/pl, kl, fl/ -> /pʎ, kʎ, fʎ/')
    #/tl/ -> /kl/ -> /ʎ/ word medially
    #word.sub('(?<=.)tl', 'kl', description='/tl/ -> /kl/ word medially')

    #Loss of final -(u/i)s suffix
    #word.sub('(?<=[ʊɪ])s$', '', description='Loss of nominative -(u/i)s suffix')

    #Loss of final /-t/ suffix
    word.sub('t$', '', description='Loss of final /-t/ suffix')

    #Loss of final nasalization
    word.sub('̃$', '', description='Loss of final nasalization')
    
    return word

def Latin2ItaloWesternRomance(word):
    word = Latin2Romance(word)
    word.set_stage('Italo-Western Romance')

    #Velar palatalization before front vowels: /k, ɡ, sk/ -> /kʲ, ɡʲ, ʃ/
    word.multisub(
        patterns=['k(?=ˈ*[eɛiɪ])', 'ɡ(?=ˈ*[eɛiɪ])'], #'sk(?=ˈ*[eɛiɪ])', 
        repls=['kʲ', 'ɡʲ'], #'ʃ', 
        description='Velar palatalization before front vowels: /k, ɡ/ -> /kʲ, ɡʲ/'
    )

    #Palatalization: /dj~dʲ, gj~ɡʲ/ -> /j/
    word.sub('[dɡ][jʲ]', 'j', description='Palatalization: /dj~dʲ, gj~ɡʲ/ -> /j/')

    #/kʷ, ɡʷ/ -> /kw, ɡw/ before back vowels
    #/kʷ, ɡʷ/ -> /k, ɡ/ before front vowels
    word.sub('(?<=[kɡ])ʷ(?=ˈ?[aoɔuʊ])', 'w', description='/kʷ, ɡʷ/ -> /kw, ɡw/ before back vowels')
    word.sub('(?<=[kɡ])ʷ', '', description='/kʷ, ɡʷ/ -> /k, ɡ/ before front vowels')

    #Loss of intertonic (unstressed and in an interior syllable) vowels between /k/, /ɡ/ and /r/, /l/
    word.sub('(?<=[aeɛiɪoɔuʊ][kɡ])ˈ{0}[aeɛiɪoɔuʊ](?=[rl]ˈ?[aeɛiɪoɔuʊ])', '', description='Loss of intertonic (unstressed and in an interior syllable) vowels between /k/, /ɡ/ and /r/, /l/')

    #/s/ -> /z/ intervocalically
    word.sub('(?<=[aeɛiɪoɔuʊwj])s(?=ˈ?[aeɛiɪoɔuʊwj])', 'z', description='/s/ -> /z/ intervocalically')

    #/aw/ reduces to /a/ before consonant clusters
    word.sub('aw(?=[^aeɛiɪoɔuʊˈ][^aeɛiɪoɔuʊˈ])', 'a', description='/aw/ reduces to /a/ before consonant clusters')

    return word


def Latin2WesternRomance(word):
    word = Latin2ItaloWesternRomance(word)
    word.set_stage('Western Romance')

    #/ɪ, ʊ/ -> /e, o/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['e', 'o'],
        description='Western Romance vowel shift: /ɪ, ʊ/ -> /e, o/'
    )

    def FirstLenition(form):
        #Voiced stops become voiced fricatives (/β/, /ð/, /j/)
        #Voiceless stops become voiced stops (/b/, /d/, /ɡ/)
        for phone, lenited in zip(['b', 'd', 'ɡ', 'p', 't', 'k'], ['β', 'ð', 'ɣ', 'b', 'd', 'ɡ']):
            form = re.sub(f'(?<=[aeɛioɔu]){phone}(?!($|[ptkbdɡʦʧʤʎ]))', lenited, form)
        return form

    #First lenition
    #post-vocalic lenition of /p, t, k, b, d, ɡ/ -> /b, d, ɡ, v, ð, j/
    # /tsʲ/ (from /k(e,i)/, /tj/) is pronounced as a single sound and voiced to /dzʲ/, but /ttsʲ/ (from /kk(e,i)/, /kj/) is geminate and so is not voiced. Consonants before /r/ are lenited, also, and /pl/ > /bl/. Final /t/ and /d/ when following a vowel are lenited.
    word.transform(FirstLenition, description='First lenition: /p, t, k, b, d, ɡ/ -> /b, d, ɡ, β, ð, ɣ/')


    #First unstressed vowel loss: loss of intertonic (unstressed and in an interior syllable) vowels except /a/ when pretonic
    word.multisub(
        patterns=[
            r'([aeɛioɔu][mnŋ]?[ptkbdɡβðfvszmnɲʎlrjw][ʲʷ]?)([eɛioɔu])(.*[aeɛioɔu])', 
            r'([aeɛioɔu][ptkbdɡβðfvszmnɲʎlrjw][ʲʷ]?)(a)(?=[aeɛioɔuptkbdɡβðfvszmnɲʎlrjwʲʷ]ˈ)'],
            #'(?<=[aeɛioɔu])[eɛioɔu](?=.*ˈ[aeɛioɔu])', '(?<=[aeɛioɔu][ptkbdɡfθsʃvðzʒmnŋrlʎjw])[eɛioɔu](?=.*ˈ[aeɛioɔu])'],
        repls=[r'\1\3', r'\1'],
        description='Loss of intertonic (unstressed, word medial) vowels except pretonic /a/'
    )

    #Subsequent cluster simplification
    word.multisub(
        patterns=['ð(?=[pbtdkɡ])', '(?<=[pbtdkɡ])ð'],#['dkʲ', 'bd'],
        repls=['j', 'j'],
        description='Cluster simplfication following intertonic vowel loss'
    )

    #/kl/ -> /ʎ/ word medially
    word.sub('(?<=.)kl', 'ʎʎ', description='/kl/ -> /ʎʎ/ word medially')

    #Nasal assimilation: /gn, nn, mb, bn/ -> /ɲɲ, mm, nn/
    word.multisub(
        patterns=['(?<!ŋ)ɡn', '[ɡɣ]n', 'nm', 'mb(?!ʲ)', 'bn'],
        repls=['ɲɲ', 'ɲ', 'mm', 'mm', 'nn'],
        description='Nasal assimilation: /gn, nn, mb, bn/ -> /ɲɲ, mm, nn/'
    )

    #Word-initial epenthesis /sC/ -> /esC/
    word.sub('^(?=s[ptkf])', 'e', description='Word-initial epenthesis /sC/ -> /esC/')

    #Subsequent influence of this epenthetic /e-/ prefix on words beginning with /asC/ and /osC/
    word.sub('^[ao](?=s[^aeɛioɔuˈ])', 'e', description='Influence of epenthetic /e-/ prefix on words beginning with /asC/ and /osC/') 

    #Final unstressed /e/ -> ∅
    word.sub('(?<!ˈ)e$', '', description='Deletion of final unstressed /e/')

    #Palatal assibilation: /kʲ, ɡʲ/ -> /ʦ, ʣ/
    word.multisub(
        patterns=['kʲ', 'ɡʲ'],
        repls=['ʦ', 'ʣ'], 
        description='Palatal assibilation: /kʲ, ɡʲ/ -> /ʦ, ʣ/'
    )

    #/kt, ks/ -> /jt, js/ 
    word.sub('k(?=[ts])', 'j', description='/kt, ks/ -> /jt, js/')

    #loss of gemination in stop consonants
    #word = degeminate(word, phones=['p', 't', 'k', 'b', 'd', 'ɡ'])

    #/l/ -> /j/ in clusters (before other consonants besides /t/?)
    word.sub('l(?=[t])', 'j', description='/l/ -> /j/ in clusters')

    return word


def Latin2GalloRomance(word):
    word = Latin2WesternRomance(word)
    word.set_stage('Gallo-Romance')
    
    #Word-medial /kʎ, pʎ/ -> /ʎ/
    word.sub('(?<!^)[kp]ʎ', 'ʎ', description='Word-medial /kʎ, pʎ/ -> /ʎ/')

    #/mn/ -> /mm/
    word.sub('mn', 'mm')

    #post-vocalic /f, θ, s, ʃ/ -> /v, ð, z, ʒ/
    # word.sub('(?<=[aeɛioɔu])f(?!$)', 'v', description='')
    # word.sub('(?<=[aeɛioɔu])θ(?!$)', 'ð', description='')
    # word.sub('(?<=[aeɛioɔu])s(?!$)', 'z', description='')
    word.sub('(?<=[aeɛioɔuw])s(?=ˈ?[aeɛioɔu])', 'z', description='Post-vocalic /s/ -> /z/')
    # word.sub('(?<=[aeɛioɔu])ʃ(?!$)', 'ʒ', description='')

    #Diphthongization of /ɛ/ and /ɔ/ in stressed, open syllables
    word.multisub(
        patterns=['ˈɛ(?=$|[ptkbdɡfθsʃβvðzʒmnŋrl][aeɛioɔu])', 'ˈɔ(?=$|[ptkbdɡfθsʃvðzʒmnŋrl][aeɛioɔu])'], #jwʎ
        repls=['jˈe', 'wˈo'],
        description='Diphthongization: /ɛ, ɔ/ -> /je, wo/ in stressed, open syllables'
    )

    #Diphthongization of /ɛ/ and /ɔ/ before palatal consonants in closed syllables
    word.multisub(
        patterns=['ˈɛ(?=[jʃʒʎ][ptkbdɡfθsʃβvðzʒmnŋrlʎjw])', 'ˈɔ(?=[jʃʒʎ(lʲ)][ptkbdɡfθsʃvðzʒmnŋrlʎjw])'],
        repls=['jˈe', 'wˈo'],
        description='Diphthongizatio: /ɛ, ɔ/ -> /je, wo/ before palatal consonants in closed syllables'
    )

    #Simplify resulting triphthongs (middle vowel deleted)
    word.multisub(
        patterns=['jˈej', 'wˈoj'],
        repls=['ˈi', 'ˈuj'],
        description='Triphthong simplification: /jej, woj/ -> /i, uj/'
    )
  
    #metathesis /jw/ -> /wj/ (Catalan and Occitan but not French)
    #word.sub('jw', 'wj', description='')

    #/ʎʎ/ -> /ʎ/
    word.sub('ʎʎ', 'ʎ', description='/ʎʎ/ -> /ʎ/')

    #Lengthening of vowels in stressed, open syllables
    word.sub('(?<=ˈ[aeɛioɔu])(?=($|[ptkbdɡfθsʃβvðzʒmnŋrlʎjw][aeɛioɔu]))', 'ː', description='Lengthening of vowels in stressed, open syllables')


    #Loss of final unstressed vowels except /a/
    word.sub('(?<!ˈ)[eɛioɔu]$', '', description='Loss of final unstressed vowels except /a/')
    
    #Resolve resulting word-final clusters (except double consonants) by inserting a schwa
    def ResolveFinalClusters(form):
        #Add schwa between two word-final consonants
        form = re.sub('(?<=[ptkbdɡfθsʃβvðzʒ][ptkbdɡfθsʃβvðzʒ])$', 'ə', form)

        #Excepted: two of the same consonant
        form = re.sub(r'([ptkbdɡfθsʃβvðzʒrlʎjwmnɲŋ])\1ə$', r'\1\1', form)

        return form
    word.transform(ResolveFinalClusters, description='Resolve word-final clusters by inserting a schwa')

    #Loss of gemination in stop consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ'], description='Loss of gemination in stop consonants')

    #Loss of intervocalic /v/ or /β/ adjacent to rounded vowel
    word.multisub(
        patterns=['(?<=[oɔuy])[vβ]ʲ(?=[aɛeioɔuy])', '(?<=[oɔuy])[vβ](?=[aɛeioɔuy])', '(?<=[aɛeioɔuy])[vβ]ʲ(?=ˈ?[oɔuy])', '(?<=[aɛeioɔuy])[βv](?=ˈ?[oɔuy])'],
        repls=['j', '', 'j', ''], 
        description='Loss of intervocalic /v/ adjacent to rounded vowel')

    #Final obstruent devoicing
    word.transform(final_devoicing, phones=['b', 'd', 'ɡ', 'v', 'ð', 'z', 'ʒ'], description='Final obstruent devoicing') #'ʤ'

    #/t~θ V k~ɡ~ɣ~ʦ~j/ -> /ʤ/
    #/d~ð V k~ɡ~ɣ~ʦ~j/ -> /ʤ/
    # word.multisub(
    #     patterns=['[tθ][aeɛioɔu]?[kɡɣʦj]', '[dð][aeɛioɔu]?[kɡɣʦj]'],
    #     repls=['ʤ', 'ʤ'],
    # )

    return word

def Latin2IberianRomance(word):
    word = Latin2WesternRomance(word)
    word.set_stage('Ibero-Romance')

    #Metathesis: /rɛ/ -> /ɛr/ word-finally after /ʣ/, stress also shifts
    word.sub(r'^(.*)ˈ(.+)ʣr[eɛ]$', r'\1\2ʣˈer', description='Metathesis: /rɛ, re/ -> /ˈɛr/ word-finally after /ʣ/')

    #/kʎ, pʎ/ -> /ʎ/
    word.sub('[kp]ʎ', 'ʎ', description='/kʎ, pʎ/ -> /ʎ/')

    #Word-medial /kʎ, pʎ, fʎ/ -> /jʎ/
    #word.sub('[kpf]ʎ', 'jʎ', description='Word-medial /kʎ, pʎ, fʎ/ -> /jʎ/')

    #Word-initial /j/ deleted in unstressed syllables
    word.sub('^j(?!ˈ)', '', description='Word-initial /j/ deleted in unstressed syllables')

    #Word-initial /j/ -> /ʒ/ in stressed syllables (supposedly only back vowels?)
    word.sub('^j', 'ʒ', description='Word-initial /j/ -> /ʒ/ in stressed syllables')

    #/j/ -> /ʣ/ after /n, r/
    word.multisub(
        patterns=['(?<=[nr])j', 'ŋj'],
        repls=['ʣ', 'nʣ'],
        description='/j/ -> /ʣ/ after /n, r/'
    )

    #/aw/ -> /ow/
    word.sub('aw', 'ow')

    #/e/ deletes word-finally after /j/ (others?)
    word.sub('(?<=[j])[eɛ]$', '', description='/e, ɛ/ delete word-finally after /j/')

    #/ej, ɛj/ -> /e, ej/ word-medially
    word.multisub(
        patterns=['ej(?!$)', 'ɛj(?!$)'],
        repls=['e', 'ej'],
        description='/ej, ɛj/ -> /e, ej/ word-medially'
    )

    #/ss/ -> /ʃ/
    word.sub('ss', 'ʃ')

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([ptkbdɡ])([ptkbdɡ])', '[tdsz]ʦ', 'rs'],
        repls=[r'\2', 'ʦ', 'ss'],
        description='Simplification of consonant clusters'
    )

    #Degeminate consonants except /n/
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'f', 'v', 's', 'z', 'ʎ', 'lʲ', 'm', 'ɲ'], description='Degemination of consonants except /n/')

    #Palatalized stops become affricates: /tʲ, dʲ/ -> /ʦ, ʣ/
    word.multisub(
        patterns=['tʲ', 'dʲ'],
        repls=['ʦ', 'ʣ'],
        description='Palatalized stops become affricates: /tʲ, dʲ/ -> /ʦ, ʣ/'
    )

    #Lenition of intervocalic /f/ -> /v/ (actually /ɸ/ -> /β/)
    word.sub('(?<=[aeɛioɔu])f(?=ˈ?[aeɛioɔu])', 'v', description='Lenition of intervocalic /f/ -> /v/')

    #Syncope of /ð/ between two /e/'s, subsequent simplification of double vowel
    word.sub(r'([eɛ])ð(ˈ?)\1', r'\2\1', description='Syncope of /ð/ between identical vowels') #aeɛioɔu

    #/rʲ/ -> /jr/
    word.sub('rʲ', 'jr')

    #Second lenition: intervocalic /b, d, ɡ, β, ð, ɣ/ -> /β, ð, ɣ, ø/
    word.multisub(
        patterns=[
            '(?<=[aeɛioɔujw])β(?=[aeɛioɔujw])',
            '(?<=[aeɛioɔujw])ð(?=[aeɛioɔujw])',
            '(?<=[aeɛioɔujw])ɣ(?=[aeɛioɔujw])',
            '(?<=[aeɛioɔujwrl])b(?=ˈ?[aeɛioɔujwrl])',
            '(?<=[aeɛioɔujwrl])d(?=ˈ?[aeɛioɔujwrl])',
            '(?<=[aeɛioɔujwrl])ɡ(?=ˈ?[aeɛioɔujwrl])'],
        repls=['', '', '', 'β', 'ð', 'ɣ'],
        description='Second lenition: intervocalic /b, d, ɡ/ -> /β, ð, ɣ/'
    )

    #Final /-ono/ -> /-on/ (unsure)
    word.sub('ono$', 'on', description='Final /-ono/ -> /-on/')

    return word


def Latin2Spanish(word):
    word = Latin2IberianRomance(word)

    #OLD SPANISH
    word.set_stage('Old Spanish')

    #Despirantization: /ʦ, ʣ, ʤ/ -> /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Despirantization: /ʦ, ʣ, ʤ/ -> /s̪, z̪, ʒ/'
    )

    #/v/ deleted between /i/ and unstressed vowel
    word.sub('(?<=[i])v(?=[aeɛioɔujw])', '', description='/v/ deleted between /i/ and unstressed vowel')
    
    #/v/ -> /b/ --> /β/
    word.multisub(
        patterns=['v', '(?<=[aeɛioɔujwrl])b'],
        repls=['b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #/nn/ -> /ɲ/
    word.sub('nn', 'ɲ')

    #Nasal dissimilation: /NN/ -> /NR/
    word.sub(r'([mnɲŋ])[mnɲŋ]', r'\1ɾ', description='Nasal dissimilation: /NN/ -> /Nɾ/')

    #Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['m[rɾ]', 'n[rɾ]', 'ŋ[rɾ]'],
        repls=['mbɾ', 'ndɾ', 'ŋɡɾ'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    #Vowel raising before syllable-final nasal (if not preceded by a stop): /ɔ, ɛ/ -> /o, e/
    word.multisub(
        patterns=[
            r'(?<![ptkbdɡˈ])ɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))', 
            r'(?<![ptkbdɡ])ˈɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))', 
            r'(?<![ptkbdɡˈ])ɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡ])ˈɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))'],
        repls=[r'o', r'ˈo', r'e', r'ˈe'],
        description='Vowel raising before syllable-final nasal: /ɔ, ɛ/ -> /o, e/'
    )

    #Final /m/ -> /n/
    word.sub('m$', 'n', description='Final /m/ -> /n/')

    #Vowel raising before palatals /j, ʎ, ɲ, Cʲ/: /a, ε, ɔ, e, o/ -> /e, e, o, i, u/
    word.multisub(
        patterns=[
            #'e(?=[jʎɲ])', 
            '[aε](?=[j])', #ʎɲ 
            'o(?=([mnpbβ]ʲ)|[jʎɲ])', 
            'ɔ(?=([mnpbβ]ʲ)|[jʎɲ])'],
        repls=[
            #'i', 
            'e', 'u', 'o'],
        description='Vowel raising before palatals: /a, ε, ɔ, e, o/ -> /e, e, o, i, u/'
    )

    #/eo, ɛɔ/ -> /jo/
    word.sub(r'(ˈ?)[eɛ][oɔ]', r'j\1o', description='/eo, ɛɔ/ -> /jo/')

    #Word-initial /j/ -> /ɟ͡ʝ/
    word.sub('^j', 'ʝ', description='Word-initial /j/ -> /ʝ/')

    #Loss of palatalization except /lʲ/: /Cʲ/ -> /Cj/ or /C/
    word.multisub(
        patterns=['(?<![rl])ʲ', 'rʲ'],
        repls=['j', 'jr'],
        description='/Cʲ/ -> /Cj/ except /r/'
    )

    #Post-vocalic /ʎ/ -> /ʒ/
    word.sub('(?<=[aeɛioɔu])ʎ', 'ʒ', description='Post-vocalic /ʎ/ -> /ʒ/')

    #/lʲ/ -> /ʎ/
    word.sub('lʲ', 'ʎ')

    #/z, ʒ/ -> /s, ʃ/
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice'
    )

    #/ʃ/ -> /x/
    word.sub('ʃ', 'x')

    #/s̪/ -> /θ/
    word.sub('s̪', 'θ')

    #/ow/ -> /o/
    word.sub('ow', 'o')

    #/ejr/ -> /er/
    word.sub('ejr', 'er')

    #Diphthong simplification: /ije, ij/ -> /ej, i/
    word.multisub(
        patterns=[r'ij(ˈ?)e', 'ij'],
        repls=[r'\1ej', 'i'],
        description='Diphthong simplification: /ije, ij/ -> /ej, i/'
    )

    #/jt/ -> /tʲ/ -> /ʧ/
    word.sub('jt', 'tʲ')
    word.sub('tʲ', 'ʧ')

    #Stressed /ɛ, ɔ/ -> /je, we/
    word.multisub(
        patterns=['ˈɛ', 'ˈɔ'],
        repls=['jˈe', 'wˈe'],
        description='Stressed /ɛ, ɔ/ -> /je, we/'
    )

    #/je/ -> /i/ before /ʎ/ (and syllable-final /s/, example?)
    word.multisub(
        patterns=['je(?=ʎ)', 'jˈe(?=ʎ)'],
        repls=['i', 'ˈi'],
        description='/je/ -> /i/ before /ʎ/'
    )

    #/uj/ -> /we/
    word.sub(r'(ˈ?)uj', r'w\1e', description='/uj/ -> /we/')

    #Syncope of word-final /e/ after intervocalic coronals
    word.sub('(?<=[aeɛioɔu][tdʦʣθðsznrl])[eɛ]$', '', 'Syncope of word-final /e/ after intervocalic coronals')

    #unstressed /ɛ, ɔ/ -> /e, o/
    word.sub('ɛ', 'e', description='')
    word.sub('ɔ', 'o', description='')

    #/f/ -> /h/ -> ∅
    word.sub('^f(?![rw])', 'h', description='Initial /f/ -> /h/ except before /r, w/')
    word.sub('(?<!^)f', '', description='/f/ deleted word-medially')
    word.sub('h', '', description='/h/ -> ∅')

    #/rr, r/ -> /r, ɾ/
    word.multisub(
        patterns=['rr', '(?<!^)r', 'R'], #temporarily convert double /rr/ to /R/ in order to isolate single /r/
        repls=['R', 'ɾ', 'r'],
        description='/rr, r/ -> /r, ɾ/'
    )

    #Word-final /i/ -> /e/
    word.sub('i$', 'e', description='Word-final /i/ -> /e/')

    #Vowel inversion in certain -er verbs
    word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

    #MODERN SPANISH
    word.set_stage('Modern Spanish')

    #Word-initial and post-nasal /ʝ/ -> /ɟ͡ʝ/
    word.multisub(
        patterns=['^ʝ', '(?<=[mnɲ])ʝ'],
        repls=['ɟ͡ʝ']*2, 
        description='Word-initial and post-nasal /ʝ/ -> /ɟ͡ʝ/'
    )

    #Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/
    word.multisub(
        patterns=['^[ʎʝ]', '(?<=[mnɲ])[ʎʝ]', 'ʎ'],
        repls=['ɟ͡ʝ', 'ɟ͡ʝ', 'ʝ'],
        description='Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/'
    )
    
    return word


def Latin2GalicianPortuguese(word):
    word = Latin2IberianRomance(word)
    word.set_stage('Galician-Portuguese')

    #/m, n/ -> /ŋ/ intervocalically and in syllable coda
    word.multisub(
        patterns=['(?<=[aeɛioɔu])[mn](?=[aeɛioɔu])', '[mn]$', '[mn](?!ˈ?[aeɛioɔu])'],
        repls=['ŋ', 'ŋ', 'ŋ'],
        description='/m, n/ -> /ŋ/ intervocalically and in syllable coda'
    )

    #Nasalization of vowels before /ŋ/
    word.multisub(
        patterns=['a(?=ŋ)', '[eɛ](?=ŋ)', 'i(?=ŋ)', '[oɔ](?=ŋ)', 'u(?=ŋ)'],
        repls=['ã', 'ẽ', 'ĩ', 'õ', 'ũ'],
        description='Nasalization of vowels before /ŋ/'
    )

    #Unstressed /ɛ, ɔ/ -> /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ -> /e, o/'
    )

    return word

def Latin2Galician(word):
    word = Latin2IberianRomance(word)
    word.set_stage('Medieval Galician')
    word.set_stage('Modern Galician')


    return word

def Latin2Portuguese(word):
    word = Latin2GalicianPortuguese(word)
    word.set_stage('Old Portuguese')

    #Deletion of /ŋ/ after nasalized vowel
    word.sub('(?<=̃)ŋ', '', description='Deletion of /ŋ/ after nasalized vowel')

    #Resolution of nasal vowels in hiatus
    word.multisub(
        patterns=[
            r"ˈ([aeiou])̃\1", #stressed nasal followed by identical oral vowel becomes a single nasal vowel
            r"([aeiou])ˈ\1̃", #stressed nasal following identical oral vowel becomes a single nasal vowel
            r"ã[ou]", 
            r"ã[ei]",
            r"([aeiou])̃(ˈ?)a",
            "ĩ(?=[aeiou])"
        ],
        repls=[
            r"ˈ\1̃",
            r"ˈ\1̃",
            "ãw̃",
            "ãj̃",
            r"\1\2a",
            'iɲ'
        ],
        description='Resolution of nasal vowels in hiatus'
    )

    #/ã/ -> /ɐ̃/
    word.sub('ã', 'ɐ̃')

    #/s̪, z̪/ merged with /s, z/
    word.sub('̪', '', description='/s̪, z̪/ merged with /s, z/')

    #Diphthongization before palatals /ʃ, ʎ, ɲ/
    word.sub('(?<=[aɛe])(?=[ʎɲʃ])', 'j', description='Diphthongization before palatals /ʃ, ʎ, ɲ/')

    #/pʎ, fʎ, kʎ/ -> /ʎ/ -> /ʃ/
    word.multisub(
        patterns=['^[pfk]?ʎ', 'fʎ'],
        repls=['ʃ', 'ʃ'],
        description='/pʎ, fʎ, kʎ/ -> /ʎ/ -> /ʃ/'
    )

    #Syncope of word-final /e, o/ after intervocalic coronals
    #word.sub('(?<=[aeɛioɔu][tdðsznrl])[eɛ]$', '', 'Syncope of word-final /e/ after intervocalic coronals')
    word.sub('(?<=[aeɛioɔu][nr])[eɛoɔ]$', '', 'Syncope of word-final /e, o/ after intervocalic /n, r, l/')

    #/r/ -> /ʁ/ when geminate, word-initial or post-nasal; else /ɾ/
    word.multisub(
        patterns=['rr', '^r', '(?<=[mnɲŋ])r', 'r'],
        repls=['ʁ', 'ʁ', 'ʁ', 'ɾ'],
        description='/r/ -> /ʁ/ when geminate, word-initial or post-nasal; else /ɾ/'
    )

    # #Vowel nasalization before syllable-final nasal consonants
    # word.multisub(
    #     patterns=[
    #         r'a([mnɲŋ])(?!ˈ?[aeɛioɔu])',
    #         r'[eɛ]([mnɲŋ])(?!ˈ?[aeɛioɔu])',
    #         r'[oɔ]([mnɲŋ])(?!ˈ?[aeɛioɔu])',
    #         r'u([mnɲŋ])(?!ˈ?[aeɛioɔu])'
    #         ],
    #     repls=[r'ɐ̃\1', r'ẽ\1', r'õ\1', r'ũ\1'],
    #     description='Vowel nasalization before syllable-final nasal consonants'
    # )

    # #Deletion of nasal consonants after nasal vowels
    # word.multisub(
    #     patterns=['(?<=̃)[mnɲŋ](?!$)', '(?<=ẽ)[mnɲŋ]$', '(?<=[ɐou]̃)[mnɲŋ]$'],
    #     repls=['', 'j̃', 'w̃'],
    #     description='Nasal consonants after nasal vowels reduce to glides word-finally, delete elsewhere'
    # )
    # #word.sub('(?<=̃)[mnɲŋ]', '', description='Subsequent deletion of nasal consonants after nasal vowels')

    #Deletion of intervocalic /l, n/
    word.sub('(?<=[aeɛioɔu])[ln](?=ˈ?[aeɛioɔu])', '', description='Deletion of intervocalic /l, n/')

    #Loss of palatalization
    word.sub('ʲ', '', description='Loss of palatalization')

    #/ɛo/ -> /ɛw/
    word.sub('ɛɔ', 'ew')

    #De-geminate any remaining geminate consonants
    word.transform(degeminate, phones=['n'], description='De-geminate remaining geminate consonants')

    #Unstressed vowel reduction /a ɛ e ɔ o/ -> /ɐ ɛ ɨ ɔ u/ and -> /ɐ ɨ u/ in final syllables
    word.multisub(
        patterns=['(?<!ˈ)a', '(?<!ˈ)e', '(?<!ˈ)o', '(?<!ˈ)ɛ$', '(?<!ˈ)ɔ$'],
        repls=['ɐ', 'ɨ', 'u', 'ɨ', 'u'],
        description='Unstressed vowel reduction'
    )

    #Diphthongization after vowel reduction
    word.sub('(?<=[aeɛioɔu])u', 'w', description='Diphthongization: /Vu/ -> /Vw/')

    #/uj/ -> /u/
    word.sub('uj', 'u')

    #Modern Portuguese
    word.set_stage('Modern Portuguese')

    #/s/ -> /ʃ/ before obstruents
    word.sub('s(?=[ptk])', 'ʃ', description='/s/ -> /ʃ/ before obstruents')

    #/s, z/ -> /ʃ/ word-finally
    word.multisub(
        patterns=['s$', 'z$'],
        repls=['ʃ', 'ʃ'], #ʒ
        description='/s, z/ -> /ʃ, ʒ/ word-finally'
    )

    #Diphthong shifts
    word.multisub(
        patterns=['[ɛe]j', 'ɔj'],
        repls=['ɐj', 'oj'],
        description='Diphthong shifts'
    )

    return word



def Latin2Catalan(word):
    word = Latin2GalloRomance(word)
    word.set_stage('Catalan')

    #/ʦ/ -> /s/
    word.sub('ʦ', 's', description='')

    #word final /v/ -> /w/
    word.sub('v$', 'w', description='')
    
    #/v/ -> /b/
    word.sub('v', 'b', description='')

    #lenition of post-vocalic, non-final voiced stops
    word.sub('(?<=[aeɛioɔu])b(?=.)', 'β', description='')
    word.sub('(?<=[aeɛioɔu])d(?=.)', 'ð', description='')
    word.sub('(?<=[aeɛioɔu])ɡ(?=.)', 'ɣ', description='')
    
    #/nn/ -> /ɲ/
    word.sub('nn', 'ɲ', description='')

    #chain vowel shift:
    #/e/ -> /ə/
    #/ɛ/ -> /e/
    #stressed /ə/ -> /ɛ/
    #preserve /ɛ/ before certain consonants, /r, l/
    word.sub('e', 'ə', description='')
    word.sub('ɛ', 'e', description='')
    word.sub('ˈə', 'ˈɛ', description='')
    word.sub('e(?=[rl])', 'ɛ', description='')

    #word initial /l/ -> /ʎ/
    word.sub('^l', 'ʎ', description='')

    #/js/ -> /ʃ/
    word.sub('js', 'ʃ', description='')

    #deletion of certain word-final consonants
    word.sub('n$', '', description='')
    word.sub('nt$', 'n', description='')
    word.sub('mp$', 'm', description='')

    #Final obstruent devoicing
    word.transform(final_devoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'ʒ'], description='Final obstruent devoicing')
    #word = final_devoicing(word, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'ʒ'])

    #word-final /v/ -> /w/
    word.sub('v$', 'w', description='')

    #/rr, r/ -> /r, ɾ/
    word.sub('rr', 'r', description='')
    word.sub('(?<=.)r', 'ɾ', description='')

    #unstressed vowel reduction
    word.sub('(?<!ˈ)[aeɛ]', 'ə', description='')
    word.sub('(?<!ˈ)[oɔ]', 'u', description='')

    #add schwa after word-final consonant cluster
    word.sub('(?<=[^ˈaeɛəioɔu][^ˈaeɛəioɔu])$', 'ə', description='')

    return word

def Latin2Occitan(word):
    word = Latin2GalloRomance(word)
    word.set_stage('Occitan')

    #/ʦ/ -> /s/
    word.sub('ʦ', 's', description='')

    #/kw, ɡw/ -> /k, ɡ/
    word.sub('(?<=[kɡ])w', '', description='')

    #word final /v/ -> /w/
    word.sub('v$', 'w', description='')

    #lenition of intervocalic voiced stops
    word.sub('(?<=[aeɛioɔu])b(?=ˈ*[aeɛioɔu])', 'β', description='')
    word.sub('(?<=[aeɛioɔu])d(?=ˈ*[aeɛioɔu])', 'ð', description='')
    word.sub('(?<=[aeɛioɔu])ɡ(?=ˈ*[aeɛioɔu])', 'ɣ', description='')

    #/jt/ -> /ʧ/
    word.sub('jt', 'ʧ', description='')

    #deletion of certain word-final consonants
    word.sub('n$', '', description='')

    #Final obstruent devoicing
    word.transform(final_devoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'ʒ'], description='Final obstruent devoicing')
    #word = final_devoicing(word, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'ʒ'])

    #/u/ -> /y/
    word.sub('u', 'y', description='')

    #word-final /a/ -> /ɔ/
    word.sub('a$', 'ɔ', description='')

    return word

def Latin2OldFrench(word):
    word = Latin2GalloRomance(word)

    #EARLY OLD FRENCH
    word.set_stage('Early Old French')

    #/β/ -> /v/
    word.sub('β', 'v')

    #/j/ -> /ʤ/ word initially, or medially when preceded by a consonant
    word.multisub(
        patterns=['^j', '(?<=[aeɛəioɔu][ptkbdɡʧʤfθðsʃhvzʒrlʎjmnɲŋ])j'],
        repls=['ʤ', 'ʤ'],
        description='/j/ -> /ʤ/ word initially, or medially when preceded by a consonant'
    )

    #Palatalization: /ka, ɡa/ -> /ʧa, ʤa/
    word.multisub(
        patterns=['k(?=ˈ?a)', 'ɡ(?=ˈ?a)'],
        repls=['ʧ', 'ʤ'],
        description='Velar palatalization before /a/: /ka, ɡa/ -> /ʧa, ʤa/'
    )

    #/oj/ -> /uj/ (unsure, but necessary for ploja>pluie)
    word.sub('oj', 'uj')

    #Palatalization spreading
    #/jC/ -> /jCʲ/
    word.sub('(?<=j[ptkbdɡʧʤfθðsʃhvzʒrlʎjmnɲŋ])', 'ʲ', description='Palatalization spreading: /jC/ -> /jCʲ/')
    #/Cʲ/ -> /jC/ or /Cj/ in certain contexts
    word.multisub(
        patterns=[
            '(?<=[aeɛəioɔu])(?=[tkdɡθðszr]{1}ʲ)', #ejects /j/ onto end of preceding open syllable
            '(?<=[aeɛəioɔu]ː)(?=[tkdɡθðszr]{1}ʲ)', #ejects /j/ onto end of preceding open syllable
            '(?<=[aoɔu])(?=ʎ)', #/j/ ejected from /ʎ/ onto end of preceding open syllable with back(?) vowel
            '(?<=[aoɔu]ː)(?=ʎ)', #/j/ ejected from /ʎ/ onto end of preceding open syllable with back(?) vowel
            '(?<=[tkdɡfvθðszr]{1}ʲ)(?=ˈ[aeɛi]([ptkbdɡʧʤfθðsʃhvzʒrlʎjmnɲŋ]?[aeɛəioɔu]|$))', #ejects /j/ onto beginning of following open syllable with stressed front vowel
            '(?<=[tkdɡfvθðszr]{1}ʲ)(?=ˈ[aeɛi]ː)', #ejects /j/ onto beginning of following open syllable with stressed front vowel
            '(?<=[ʧʤ])(?=ˈ[aeɛi]([ptkbdɡʧʤfθðsʃhvzʒrlʎjmnɲŋ]?[aeɛəioɔu]|$))', #ejects /j/ onto beginning of following open syllable with stressed front vowel
            '(?<=[ʧʤ])(?=ˈ[aeɛi]ː)'], #ejects /j/ onto beginning of following open syllable with stressed front vowel
        repls=['j']*8,
        description='Palatalization spreading: /Cʲ/ -> /jC, Cj, jCj/'
    )

    #Metathesis of /j/ and /a/ before /rʲ/: /ajrʲ/ -> /jarʲ/
    word.multisub(
        patterns=['ˈajrʲ', 'ajrʲ'], #'r(?=jˈ?arʲ)'],
        repls=['jˈarʲ', 'jarʲ'],# 'ri'],
        description='Metathesis of /aj/ before /rʲ/: /ajrʲ/ -> /jarʲ/'
    )

    #Word medial palatalized labials become affricates
    #/pʲ, fʲ/ -> /ʧ/
    #/bʲ, vʲ/ -> /ʤ/
    #/mʲ/ -> /nʤ/
    word.multisub(
        patterns=['(?<=.)[pf]ʲ', '(?<=.)[bv]ʲ', '(?<=.)mʲ'],
        repls=['ʧ', 'ʤ', 'nʤ'],
        description='Word medial palatalized labials become affricates: /pʲ~fʲ, bʲ~vʲ, mʲ/ -> /ʧ, ʤ, nʤ/'
    )
    
    #except /vʲV/~/viV/ from Latin /viV/, which -> /vejV/: inVIAre, VIAticum, conVIAre, VIA > enVEIer, VEIage~VOIage, conVEIer~conVOIer, VEIe~VOIe >  enVOYer, VOYage, conVOYer, VOIe
    word.sub('v(ʲ|ˈ?i)(?=ˈ?[aeɛəioɔujw])', 'vej', description='/vʲV/~/viV/ (< Latin /viV/) -> /vejV/')

    #Palatalized labials: /Bʲ/ -> /Bj/
    word.sub('(?<=[pfbvm])ʲ', 'j', description='Palatalized labials: /Bʲ/ -> /Bj/')

    #Other patalized consonants lose palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    #Diphthongization of /e, o, a/ -> /ej, ow, ae̯/ in stressed, open syllables, not followed by a palatal sound or nasal
    word.multisub(
        patterns=[
            'ˈeː?(?=$|[mnɲŋ][aeɛəioɔu]|[ptkbdɡfvsz]?[rlw]?[aeɛəioɔu])',
            'ˈoː?(?=$|[mnɲŋ][aeɛəioɔu]|[ptkbdɡfvsz]?[rlw]?[aeɛəioɔu])',
            'ˈaː?(?=$|[mnɲŋ][aeɛəioɔu]|[ptkbdɡfvsz]?[rlw]?[aeɛəioɔu])'],
            #'ˈeː?(?=([mnɲŋ]?[ptkbdɡfvsz]?[rlw]?[aeɛəioɔu])|$)', 
            #'ˈoː?(?=([mnɲŋ]?[ptkbdɡfvsz]?[rlw]?[aeɛəioɔu])|$)',
            #'ˈaː?(?=([mnɲŋ]?[ptkbdɡfvsz]?[rlw]?[aeɛəioɔu])|$)'],
        repls=['ˈej', 'ˈow', 'ˈae̯'],
        description='Diphthongization of /e, o, a/ -> /ej, ow, ae̯/ in stressed, open syllables, not followed by a palatal sound or nasal'
    )

    #Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of vowel length')

    #Second lenition
    #voiced stops and unvoiced fricatives become voiced fricatives (/ð/, /v/, /j/); unvoiced stops become voiced stops. /tsʲ/ (from /k(e,i)/, /tj/) is pronounced as a single sound and voiced to /dzʲ/, but /ttsʲ/ (from /kk(e,i)/, /kj/) is geminate and so is not voiced. Consonants before /r/ are lenited, also, and /pl/ > /bl/. Final /t/ and /d/ when following a vowel are lenited.
    #post-vocalic lenition of /p, t, k, b, d, ɡ/ -> /b, d, ɡ, v, ð, j/
    # word.sub('(?<=[aeɛioɔu])b(?!$)', 'v', description='')
    # word.sub('(?<=[aeɛioɔu])d(?!$)', 'ð', description='')
    word.multisub(
        patterns=['(?<=[aeɛioɔuy])ɣ(?=[aeɛioɔuy])', '(?<=[aeɛioɔuy])ɣ(?![ˈaeɛioɔuy])'],
        repls=['j', 'j'],
        description='Second lenition: intervocalic /ɣ/ -> /j/ before unstressed vowels and post-vocalically'
    )
    #word.sub('(?<=[aeɛioɔu])ɣ(?![aeɛioɔuy])', 'j', description='Second lenition: intervocalic /ɣ/ deleted, other post-vocalic /ɣ/ -> /j/')
    # word.sub('(?<=[aeɛioɔu])p(?!$)', 'b', description='')
    # word.sub('(?<=[aeɛioɔu])t(?!$)', 'd', description='')
    # word.sub('(?<=[aeɛioɔu])k(?!$)', 'ɡ', description='')
    #post-vocalic /f, θ, s, ʃ/ -> /v, ð, z, ʒ/
    # word.sub('(?<=[aeɛioɔu])f(?!$)', 'v', description='')
    # word.sub('(?<=[aeɛioɔu])θ(?!$)', 'ð', description='')
    # word.sub('(?<=[aeɛioɔu])s(?!$)', 'z', description='')
    # word.sub('(?<=[aeɛioɔu])ʃ(?!$)', 'ʒ', description='')

    #Final obstruent devoicing
    word.transform(final_devoicing, phones=['b', 'd', 'ɡ', 'v', 'ð', 'z', 'ʒ'], description='Final obstruent devoicing')

    #Loss of unstressed post-tonic /o/ (usually from Latin accusative plural /osː/) (unsure of timing/placement)
    word.sub(r'(ˈ.+)o', r'\1', description='Loss of unstressed post-tonic /o/')
    #word.sub('(?<=ˈ.+)o', '', description='')

    #/ɲs, ʎs/ -> /ɲts, ʎts/ #e.g. yeux
    word.sub('(?<=[ɲʎ])s', 'ʦ', description='/t/ epenthesis between /ɲ, ʎ/ and /s/')

    #/ɲ, ʎ/ de-palatalize to /jn, l/ when word-final (except if /j/ precedes) or before another consonant
    word.multisub(
        patterns=['ɲ(?=$|[ptkbdɡʦʧʤfθðsʃhvzʒrlʎjmnɲŋ])', 'ʎ(?=[ptkbdɡʦʧʤfθðsʃhvzʒrlʎjmnɲŋ])', '(?<!j)ʎ$'],
        repls=['jn', 'l', 'l'], 
        description='/ɲ, ʎ/ de-palatalize to /jn, l/ word-finally or before another consonant'
    )

    #/jej, woj/ -> /i, uj/
    # word.multisub(
    #     patterns=['jej', 'woj'],
    #     repls=['i', 'uj'],
    #     description='Triphthong simplification: /jej, woj/ -> /i, uj/'
    # )

    #Vowel nasalization (all rules not yet here)
    word.multisub(
        patterns=[
            #/a(G), e(G), o(G)/ -> /ã(G), ẽ(G), õ(G)/ before any nasal
            'a(?=[jw]?[mnɲŋ])',
            'e(?=[jw]?[mnɲŋ])',
            'ɛ(?=[mnɲŋ])',
            'o(?=[jw]?[mnɲŋ])',
            'ɔ(?=[mnɲŋ])',

            #/i, u(G), y/ -> /ĩ, ũ(G), ỹ/
            'i(?=[mnɲŋ])',
            'u(?=[jw]?[mnɲŋ])',
            'y(?=[jw]?[mnɲŋ])'],
        repls=['ã', 'ẽ', 'ɛ̃', 'õ', 'ɔ̃', 'ĩ', 'ũ', 'ỹ'],
        description='Vowel nasalization'
    )

    #Nasal vowel shifts in late closed syllables (Vulgar Latin: CVCV, Gallo-Romance: CVC)
    word.multisub(
        patterns=[
            #/JãC/ -> /Jjɛ̃C/ (/JãCC/ does not change, late closed only)
            '(?<=[ʧʤʃʒɲʎ])ã(?=[ptkbdɡʦʣʧʤfvθðszʃʒlʎrmnɲŋ]($|ˈ?[aeɛəioɔuy]))', #include j in palatals?
            '(?<=[ʧʤʃʒɲʎ])ˈã(?=[ptkbdɡʦʣʧʤfvθðszʃʒlʎrmnɲŋ]($|ˈ?[aeɛəioɔuy]))', #include j in palatals?

            #/ã/ -> /ɛ̃/ in other late closed syllables
            'ã(?=[ptkbdɡʦʣʧʤfvθðszʃʒlʎrmnɲŋ]($|ˈ?[aeɛəioɔuy]))',

            #/ẽ/ -> /ã/ in other late closed syllables
            'ẽ(?=[ptkbdɡʦʣʧʤfvθðszʃʒlʎrmnɲŋ]($|ˈ?[aeɛəioɔuy]))'],
        repls=['jɛ̃', 'jˈɛ̃', 'ɛ̃', 'ã'],
        description='Nasal vowel shifts in late closed syllables'
    )

    #De-geminate consonants
    word.transform(degeminate, phones=['m', 'n', 'ɲ', 'l'], description='De-geminate consonants')

    #/a/ -> /ɑ/ before /s/
    word.sub('a(?=s)', 'ɑ', description='/a/ -> /ɑ/ before /s/')

    #/ae̯, Jae̯, ae̯N/ -> /ɛ, jɛ, aj/
    word.multisub(
        patterns=['(?<![ʧʤʃʒʎjɲ])ae̯(?=[mnɲŋ])', '(?<=[ʧʤʃʒʎjɲ])ae̯', 'ae̯'],
        repls=['aj', 'jɛ', 'ɛ'],
        description='/ae̯, Jae̯, ae̯N/ -> /ɛ, jɛ, aj/'
    )

    #Unstressed /a/ -> /ə/ (not nasal /ã/ nor before approximants #diphthong /aw/)
    word.sub('(?<!ˈ)a(?![̃wjrlʎ])', 'ə', description='Unstressed /a/ -> /ə/')


    #OLD FRENCH, c. 1100
    word.set_stage('Old French')

    #Final /f, p, k/ deleted before /s, t/
    word.sub('[fpk](?=[st]$)', '', description='Final /f, p, k/ deleted before /s, t/')

    #/ij/ -> /ej/ (unsure)
    word.sub('ij', 'ej', description='Lowering of /i/ to /e/ before /j/')

    #Lenition of /θ, ð, ɣ/ -> /j/ before /r/ (unsure but seems to work, e.g. père)
    word.sub('[θðɣ](?=r)', 'j', description='Lenition of /θ, ð, ɣ/ -> /j/ before /r/')

    #Loss of dental fricatives /θ, ð/ 
    word.multisub(
        patterns=[
            'a(?=[θð][aeɛioɔuy])',  #where this results in /aV/, /a/ -> /ə/ (unless the following vowel is itself /ə/)
            'jˈ?e(?=[θð][aeɛəioɔuy])', #/jeV/ resulting from deleted dental -> /ejV/ (unsure but seems to work, e.g. soie)
            '[θð]'], #deleted elsewhere
        repls=['ə', 'ej', ''],
        description='Loss of dental fricatives /θ, ð/ and vowel shifts around deletion'
    )

    #Loss of velar fricative /ɣ/
    word.sub('ɣ', '', description='Loss of velar fricative /ɣ/') #deleted elsewhere

    #Resulting hiatus of double vowels simplified
    word.sub(r'([aeɛioɔuy])ˈ?\1', r'\1', description='Simplification of double vowels in hiatus')

    #Insertion of /v/ to break hiatus when V1 is rounded (before other vowels too?)
    word.sub(r'([oɔuy])(ˈ?[eɛ])', r'\1v\2', description='Insertion of /v/ to break hiatus when first vowel is rounded')

    #Vowel changes before /r/ (unsure)
    word.multisub(
        patterns=['er', 'ɛjr', 'ar'], #as with /ajr/ after palatalization spreading
        repls=['ejr', 'jɛr', 'e'],
        description='Vowel changes before /r/: /er, ɛjr, ar/ -> /ejr, jɛr, e/'
    )

    #/ej, ow, wo/ -> /oj, ew, we/
    word.multisub(
        patterns=[
            'ej', 
            'ow(?=[mbpvf])', #except before labial consonants
            '(?<=w)o', 
            '(?<=wˈ)o'],
        repls=['oj', 'ew', 'e', 'e'],
        description='Diphthong shifts: /ej, ow, wo/ -> /oj, ew, we/'
    )

    #Unstressed word-final /a/ -> /ə/
    word.sub('(?<!ˈ)a$', 'ə', description='Unstressed word-final /a/ -> /ə/')
    
    #Stressed /a/ -> /e/ in open syllables
    word.sub('ˈa(?=($|ˈ?[aeɛəioɔuy]))', 'ˈe', description='Stressed /a/ -> /e/ in open syllables')
    
    #Loss of /s/ before another consonant, lengthens vowel
    word.sub('(?<=[aɑeɛəioɔuy])s(?=[ptkbdɡʧʤfsʃhvzʒrlʎjmnɲŋ])', 'ː', description='Loss of /s/ before another consonant, lengthens vowel')

    #/u/ -> /y/
    word.sub('u', 'y')

    #Word final /rm, rn/ -> /r/
    word.sub('(?<=r)[mn]$', '', description='Word final /rm, rn/ -> /r/')

    #Loss of distinctive stress
    word.sub('ˈ', '', description='Loss of distinctive stress')

    #LATE OLD FRENCH, c. 1250–1300
    word.set_stage('Late Old French')

    #/o, ɔ/ -> /u/ (not when nasal or in a diphthong)
    word.sub('[oɔ](?!̃?[wj])', 'u', description='/o, ɔ/ -> /u/')

    #/ew, we/ -> /œ/ (blocked if vowel is nasal)
    word.multisub(
        patterns=['ew', 'we(?!̃)'],
        repls=['œ']*2,
        description='/ew, we/ -> /œ/'
    )

    #/kw, ɡw/ -> /k, ɡ/
    word.sub('(?<=[kɡ])w', '', description='/kw, ɡw/ -> /k, ɡ/')

    #Rising diphthongs emerge
    word.multisub(
        patterns=['yj', 'uj', 'ỹj', 'ũj'],
        repls=['ɥi', 'wi', 'ɥĩ', 'wĩ'],
        description='Rising diphthongs emerge: /yj, ỹj, uj, ũj/ -> /ɥi, ɥĩ, wi, wĩ/'
    )

    #/aj/ -> /ɛ/
    #palatal + /aj/ -> /i/
    # print(word.form)
    # word.multisub(
    #     patterns=['(?<=[ʃʒj])aj', 'aj'],
    #     repls=['i' 'ɛ'],
    #     description='/aj, Jaj/ -> /ɛ, i/'
    # ) #multisub not working here for some reason
    word.sub('(?<=[ʃʒj])aj', 'i', description='/Jaj/ -> /i/')
    word.sub('aj', 'ɛ', description='/aj/ -> /ɛ/')

    #/el/ -> /ɛw/ (but not /jel/)
    word.sub('(?<!j)el', 'ɛw', description='/el/ -> /ɛw/')
    #/e/ -> /ɛ/ in other closed syllables
    word.sub('e(?![ptkbdɡfvszʃʒnmŋ]?[rljw]?[aeɛəioɔu])', 'ɛ', description='/e/ -> /ɛ/ in closed syllables') #ʎ

    #/wɛ̃/ -> /ɔ̃/
    word.sub('wɛ̃', 'ɔ̃')

    #/oj, õj, ɔj, ɔ̃j/ -> /wɛ, wɛ̃/ (unsure about /ɔ̃j/)
    word.multisub(
        patterns=['oj', 'õj', 'ɔj', 'ɔ̃j'],
        repls=['wɛ', 'wɛ̃', 'wɛ', 'wɛ̃'],
        description='/oj, õj, ɔj, ɔ̃j/ -> /wɛ, wɛ̃/'
    )

    #/ɛ, e/ -> /ɛj, ej/ before /ʎ/
    #needed for folia < feuille and oculus < œil to work
    word.sub('(?<=[eɛ])ʎ', 'jʎ', description='/ɛ, e/ -> /ɛj, ej/ before /ʎ/')

    #/wɛ/ -> /œ/ in open syllables, unless /j/ follows
    #/wɛj/ -> /œj/ in closed syllables (unsure)
    #word.sub('wˈ?ɛj(?=($|[ptkbdɡʦʣʧʤfvszʃlʎrmnɲŋ][aeɛəioɔuy]))', 'œj', description='')
    word.sub('wˈ?ɛj(?![aeɛəioɔuy])', 'œj', description='/wɛj/ -> /œj/ in closed syllables')
    word.sub('wˈ?ɛ(?=($|[ptkbdɡʦʣʧʤfvszʃlʎrmnɲŋ][aeɛəioɔuy]))', 'œ', description='/wɛ/ -> /œ/ in open syllables')

    #/ɛl/ -> /ɛal/ in closed syllables, but not after glides
    word.multisub(
        patterns=['(?<![jw])ɛl(?=[ptkbdɡfvszʃʒnmŋ])', '(?<![jw])ɛl$'],
        repls=['ɛal']*2,
        description='/ɛl/ -> /ɛal/ in closed syllables'
    )
    
    #/wɛl/ -> /wɛw/ in closed syllables, then /wɛw/ dissimilates to /jɛw/
    word.sub('(?<=[wj])ɛl(?=$|[ptkbdɡfvszʃʒnmŋ]{2,}|[ʦʧʤ])', 'ɛw', description='/wɛl, jɛl/ -> /wɛw, jɛw/ in closed syllables')
    word.sub('wɛw', 'jɛw', description='Dissimilation: /wɛw/ --> /jɛw/')

    #/l/ -> /w/ in certain closed syllables, then deleted after high vowels
    word.multisub(
        patterns=[
            'al$',
            'al(?=[ptkbdɡfvszʃʒnmŋ][aeɛəioɔuy])',
            'al(?=[nmŋ])',
            'ɛl$',
            '(?<=[ɔo])l(?![ptkbdɡfvszʃʒnmŋ]?[rlʎjw]?[aeɛəioɔuy])',
            '(?<=[iuy])l(?![ptkbdɡfvszʃʒnmŋ]?[rlʎjw]?[aeɛəioɔuy])'],
        repls=['aw', 'aw', 'aw', 'ɛw', 'w', 'w'],
        description='/l/ -> /w/ in certain closed syllables'
    )
    word.sub('(?<=[iuy])w(?![ptkbdɡfvszʃʒnmŋ]?[rlʎjw]?[aeɛəioɔuy])', '', description='/w/ deleted after high vowels')

    #/ʦ, ʧ, ʤ/ -> /s, ʃ, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʧ', 'ʤ'],
        repls=['s', 'ʃ', 'ʒ'],
        description='Despirantization: /ʦ, ʧ, ʤ/ -> /s, ʃ, ʒ/'
    )

    #syllable final consonant loss: how to represent? example?

    #Simplification of hiatus and double vowels (except when second vowel is schwa, that is deleted later)
    word.multisub(
        patterns=['ɛa(?!w)', r'([aeɛəioɔuy]{1})([aeɛioɔuy])(?![jw])'],
        repls=['ɛja', r'\2ː'],
        description='Resolution of hiatus and double vowels'
    )
    #word.sub(r'([aeɛəioɔuy]{1})([aeɛioɔuy])(?![jw])', r'\2ː', description='Simplification of hiatus and double vowels: V1V2 -> V2ː') #V1V2 -> V2ː

    return word

def Latin2MiddleFrench(word, metropolitan=True):
    word = Latin2OldFrench(word)

    #MIDDLE FRENCH, c. 1500
    word.set_stage('Middle French')

    #/aw, ɛaw/ -> /o/
    word.sub('ɛ?aw', 'o', description='/aw, ɛaw/ -> /o/')

    #/ej/ -> /ɛ/ (not in Québec)
    if metropolitan:
        word.sub('ej', 'ɛ', description='Metropolitan: /ej/ -> /ɛ/')

    #Denasalization of nasal vowels in open syllables
    word.sub('̃(?=[mnɲŋ]ˈ?[aeɛəioɔuy])', '', description='Denasalization of nasal vowels in open syllables')

    #Loss of nasal consonants after nasalized vowels: /ṼN/ -> /Ṽ/
    word.sub('̃[nmɲŋ]', '̃', description='Loss of nasal consonants after nasalized vowels: /ṼN/ -> /Ṽ/')

    #/ẽ, ɛ̃/ -> /ɑ̃/ in (early) closed syllables
    word.sub('[eɛ]̃(?=[ptkbdɡfvszʃʒnmŋlʎrjw])', 'ɑ̃', description='/ẽ, ɛ̃/ -> /ɑ̃/ in (early) closed syllables')

    #/uN/ -> /ɔN/
    word.sub('u(?=[nmɲŋ])', 'ɔ', description='/uN/ -> /ɔN/')
    
    #apical /s/ <s> and dental/alveolar /s/ <c> merged

    return word

def Latin2ModernFrench(word, metropolitan=True):
    word = Latin2MiddleFrench(word, metropolitan=metropolitan)

    #EARLY MODERN FRENCH, c. 1700
    word.set_stage('Early Modern French')

    #reintroduced Germanic /h/ elided
    word.sub('h', '', description='Elision of reintroduced Germanic /h/')

    #/wɛ/ -> /wa/ (not nasalized)
    word.sub('wɛ(?!̃)', 'wa', description='/wɛ/ -> /wa/')

    #Most remaining final consonants are deleted (not /f, k, l, ʎ, j, w/)
    word.sub('[ptsʃ]$', '', description='Deletion of most final consonants')

    #final /r/ deleted only in certain contexts
    word.sub('(?<=e)r$', '', description='Deletion of final /r/ after /e/')

    #/ɛw/ -> /ø/ in late closed syllables 
    word.sub('ɛw(?=($|[ptkbdɡfvszʃʒnmŋlʎrjw]))', 'ø', description='/ɛw/ -> /ø/ in late closed syllables')

    #Loss of long vowels except /ɛː/
    word.sub('(?<!ɛ)ː', '', description='Loss of long vowels except /ɛː/')

    #/ʎ/ -> /l/ except after /i, j/ (unsure)
    word.sub('(?<![ij])ʎ', 'l', description='Depalatalization: /ʎ/ -> /l/ except after /i, j/')

    #/ɛw/ -> /o/
    word.sub('ɛw', 'o', description='/ɛw/ -> /o/')

    #MODERN FRENCH, c. 2000
    word.set_stage('Modern French')

    #/r/ -> /ʁ/
    word.sub('r+', 'ʁ')

    #/(j)ʎ/ -> /j/
    word.sub('j?ʎ', 'j', description='Merger of /ʎ/ with /j/')
    
    #Elision of final /ə/ except where a 3-consonant cluster at the end of the word would be produced
    word.sub('(?<![ptkbdɡfθsʃvðzʒʁljwmnɲŋ][ptkbdɡfθsʃvðzʒʁljwmnɲŋ][ptkbdɡfθsʃvðzʒʁljwmnɲŋ])ə$', '', description='Elision of final /ə/ except after illicit consonant clusters')

    #Collapse of hiatus: /əV/ -> /V/, /Və/ -> /V/
    word.multisub(
        patterns=['ə(?=[aeɛioɔuy])', '(?<=[aeɛioɔuy])ə'],
        repls=['']*2,
        description='Collapse of hiatus: /əV/ -> /V/, /Və/ -> /V/'
    )

    #Nasal vowel lowering
    word.multisub(
        patterns=['ỹ', '[ie]̃', '[uo]̃'],
        repls=['œ̃', 'ɛ̃', 'ɔ̃'],
        description='Nasal vowel lowering: /ỹ, ĩ~ẽ, ũ~õ/ -> /œ̃, ɛ̃, ɔ̃/'
    )

    #Metropolitan French: not in Belgium, Switzerland, Quebec
    if metropolitan:
        #/ɛː/ -> /ɛ/
        word.sub('ɛː', 'ɛ', description='Metropolitan merger of /ɛː/ with /ɛ/')

    #Raise vowels in open syllables: /ɛ, ɔ, œ/ -> /e, o, ø/
    word.multisub(
        patterns=[
            'ɛ(?=($|[ptkbdɡfsʃvzʒʁlʎjwmnɲŋ][aeɛəioɔuy]))', 
            'ɔ(?=($|[ptkbdɡfsʃvzʒʁlʎjwmnɲŋ][aeɛəioɔuy]))', 
            'œ(?=($|[ptkbdɡfsʃvzʒʁlʎjwmnɲŋ][aeɛəioɔuy]))'],
        repls=['e', 'e', 'ø'],
        description='Vowel raising in open syllables: /ɛ, ɔ, œ/ -> /e, o, ø/'
    )

    #Lower vowels in closed syllables: /e, ø/ -> /ɛ, œ/ (not /o/ -> /ɔ/)
    word.multisub(
        patterns=[
            'e(?!($|[ptkbdɡfsʃvzʒʁlʎjwmnɲŋ][aeɛəioɔuy]))',
            'ø(?!($|[ptkbdɡfsʃvzʒʁlʎjwmnɲŋ][aeɛəioɔuy]))'],
        repls=['ɛ', 'œ'],
        description='Vowel lowering in closed syllables: /e, ø/ -> /ɛ, œ/'
    )

    #Vowel changes before syllable-final /ʁ/ (unsure)
    word.sub('o(?=(ʁ$|[ptkbdɡfsʃvzʒʁlʎjwmnɲŋ][ptkbdɡfsʃvzʒʁlʎjwmnɲŋ]))', 'ɔ', description='Vowel changes before syllable-final /ʁ/')
    
    if metropolitan:
        word.set_stage('Modern Metropolitan French')
        #/œ̃/ -> /ɛ̃/
        word.sub('œ̃', 'ɛ̃', description='Metropolitan merger of /œ̃/ with /ɛ̃/')

        #/ɑ/ -> /a/ (not /ɑ̃/)
        word.sub('ɑ(?!̃)', 'a', description='Metropolitan merger of /ɑ/ with /a/')

        #/ã/ -> /ɑ̃/
        word.sub('ã', 'ɑ̃', description='Metropolitan backing: /ã/ --> /ɑ̃/')

        #/ə/ -> /ø/
        #word.sub('ə', 'ø', description='')

        #Word final /ɔ/ -> /o/
        word.sub('ɔ$', 'o', description='Metropolitan merger of word final /ɔ/ with /o/')

    return word

def Latin2Italian(word):
    word = Latin2ItaloWesternRomance(word)
    word.set_stage('Italian')

    #/ŋ[kɡ]/ lengthens preceding vowel
    word.multisub(
        patterns=['(?<=[aeɛiɪoɔuʊ])(?=ŋ[kɡ])', 'ɪː', 'ʊː', 'ɛː', 'ɔː'],
        repls=['ː', 'iː', 'uː', 'eː', 'oː'],
        description='/ŋk, ŋɡ/ lengthens preceding vowel'
    )
    
    #/ɪ, ʊ/ -> /e, o/
    #/ɪ/ -> /i/ in posttonic, non-final syllables
    word.multisub(
        patterns=[r'(ˈ.+)ɪ(?=.*[aeɛiɪoɔuʊ])', 'ɪ', 'ʊ'],
        repls=[r'\1i', 'e', 'o'],
        description='Vowel shift: /ɪ, ʊ/ -> /e~i, o/'
    )

    #Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    #Palatalized stops become affricates: /tʲ, dʲ, kʲ, ɡʲ/ -> /ʦ, ʣ, ʧ, ʤ/
    word.multisub(
        patterns=['kʲ', 'ɡʲ', 'tʲ', 'dʲ'],
        repls=['ʧ', 'ʤ', 'ʦ', 'ʣ'],
        description='Palatalized stops become affricates: /tʲ, dʲ, kʲ, ɡʲ/ -> /ʦ, ʣ, ʧ, ʤ/'
    )

    #Vowel lowering before velars (unsure)
    word.multisub(
        patterns=['i(?=[k])', 'u(?=[k])'], #ɡ
        repls=['e', 'ɔ'],
        description='Vowel lowering before /k/'
    )

    #Italian Lenition 
    def ItalianLenition(form, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}):
        original = form[:]
        #Iterate through word and count syllables and record indices of vowels and stress
        vowels_i = []
        stressed_i = []
        for i in range(len(form)):
            ch = form[i]
            if ch in ['a', 'e', 'ɛ', 'i', 'o', 'ɔ', 'u', 'ˌ']:
                if ch == 'ˌ':
                    vowels_i.append(i-1)
                else:
                    vowels_i.append(i)
            if ch == "ˈ":
                stressed_i.append(i+1)
        try:
            stressed_i = stressed_i[0]
        except IndexError:
            print(f'Error: form /{form}/ has no marked stress')
            raise IndexError

        for target, reflex in lenition_dict.items(): 
            # Lenition:
            # - between stressed and unstressed /a/: /p, t, k, b/ -> /b, d, ɡ, v/
            form = re.sub(f'(?<!ˈ)a{target}(?=ˈa)', f'a{reflex}', form)
            form = re.sub(f'(?<=ˈ)a{target}(?=a)', f'a{reflex}', form)
            
        #- after unstressed /a/, before stressed /o/
        #    /k/
        form = re.sub('(?<!ˈ)akˈo', 'aɡˈo', form)

        #- after unstressed/a/, before stressed /e/
        #    /t/
        form = re.sub('(?<!ˈ)atˈe', 'adˈe', form)

        #- after stressed /a/, followed by /r/
        #   /t/
        form = re.sub('(?<=ˈ)atr', 'adr', form)

        #- after stressed /i, e, u/, followed by unstressed /a/
        form = re.sub(r'ˈ([iue])ka', r'ˈ\1ɡa', form)

        #- after stressed vowel (/e/, others?), followed by /r/: /ɡ/ -> /j/
        form = re.sub('(?<=ˈ[aeɛioɔu])ɡ(?=r)', 'j', form) 

        #Paroxytone rules only
        if len(vowels_i) >= 2:
            if vowels_i[-2] == stressed_i: #stressed vowel index equals index of penultimate vowel
                form = re.sub('ˈako', 'ˈaɡo', form)

            #Proparoxytones rules only
            # elif vowels_i[-3] == stressed_i: #stressed vowel index equals index of antepenultimate vowel


        return form

    word.transform(ItalianLenition, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}, description='Italian sporadic VC(r)V lenition')

    #Consonant clusters become geminates
    word.multisub(
        patterns=['[pk]t', '[pk][ʦʧ]', 'ks(?=a)', 'ks(?=o)', 'mn', 'ɡn'],
        repls=['tt', 'ʧʧ', 'ʃʃ', 'ss', 'nn', 'ɲɲ'],
        description='Consonant clusters become geminates'
    )

    #/kʎ, pʎ, fʎ/ -> /(k)kj, (p)pj, (f)fj/ (geminated when not word initial)
    word.multisub(
        patterns=[r'^([pkf])ʎ', r'([pkf])ʎ'], 
        repls=[r'\1j', r'\1\1j'],
        description='/kʎ, pʎ, fʎ/ -> /(k)kj, (p)pj, (f)fj/'
    )

    #Word medial palatalized labials become affricates (rules modified from French)
    #/vʲ/ -> /ʤ/
    # alternatively for pioggia: *pʎowja > pʎoja > pʎoʤa > pjoʤa > pjoʤʤa
    # word.multisub(
    #     patterns=['(?<=[aeɛioɔu])[v]ʲ'],
    #     repls=['ʤ'],
    #     description='Word medial palatalized labials become affricates: /vʲ/ -> /ʤ/'
    # )

    #/eji, ej/ -> /i, e/
    word.multisub(
        patterns=['eji', r'[ieɛ]j(ˈ?)[ieɛ]'],
         #'ej', 'ije', 'ijˈe', 'iji'],
        repls=['i', r'\1e'],
        #'e', 'ˈe', 'e'],
        description='Monophthongization: /eji, ije, iji, (e)je/ -> /i, e, e, e/'
    )

    #Word-initial /j/ -> /ʤ, ʣ/
    word.sub('^j', 'ʤ', description='Word-initial /j/ -> /ʤ/')
    word.sub('(?<=[aeɛioɔu])j(?=ˈ?[aeɛioɔu])', 'ʣ', description='Intervocalic /j/ -> /ʣ/')


    #Depalatalization: /Cʲ/ -> /Cj, C/
    word.multisub(
        patterns=['lʲ', 'r?ʲ'],#'(?<!r)ʲ'
        repls=['l', 'j'],
        description='Depalatalization: /Cʲ/ -> /Cj, C/'
    )

    #Cluster simplification: /rj/ -> /j/
    #word.sub('rj', 'j', description='Cluster simplification: /rj/ -> /j/')
    
    #Stressed /ɔ, ɛ/ -> /wɔ, jɛ/ in open syllables (not after /ʧ, ʤ/)
    word.sub('(?<![ʧʤ])ˈɔ(?![ptkbdɡʦʣʧʤfvszʃlʎrmnɲŋ][ptkbdɡʦʣʧʤfvszʃlʎrmnɲŋ])', 'wˈɔ', description='Stressed /ɔ, ɛ/ -> /wɔ, jɛ/ in open syllables')
    word.sub('(?<![ʧʤ])ˈɛ(?![ptkbdɡʦʣʧʤfvszʃlʎrmnɲŋ][ptkbdɡʦʣʧʤfvszʃlʎrmnɲŋ])', 'jˈɛ', description='Stressed /ɔ, ɛ/ -> /wɔ, jɛ/ in open syllables')

    #/aw/ -> /ɔ/
    word.sub('aw', 'ɔ')

    #Unstressed /ɛ, ɔ/ -> /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ -> /e, o/'
    )

    #/ʎ, ɲ, ʃ, ʦ, ʣ, ʤ/ always geminated intervocalically
    word.multisub(
        patterns=[
            '(?<=[aeɛioɔu])ʎ(?=ˈ?[aeɛioɔu])', 
            '(?<=[aeɛioɔu])ɲ(?=ˈ?[aeɛioɔu])',
            '(?<=[aeɛioɔu])ʃ(?=ˈ?[aeɛioɔu])',
            '(?<=[aeɛioɔu])ʦ(?=ˈ?[aeɛioɔu])',
            '(?<=[aeɛioɔu])ʣ(?=ˈ?[aeɛioɔu])'],
        repls=['ʎʎ', 'ɲɲ', 'ʃʃ', 'ʦʦ', 'ʣʣ'],
        description='/ʎ, ɲ, ʃ, ʦ, ʣ/ always geminated intervocalically'
    )

    return word

def Latin2EasternRomance(word):
    word = Latin2Romance(word)
    word.set_stage('Eastern Romance')

    #/ɪ, ɔ, ʊ/ -> /e, o, u/
    word.multisub(
        patterns=['ɪ', 'ɔ', 'ʊ'],
        repls=['e', 'o', 'u'],
        description='Eastern Romance vowel shift: /ɪ, ɔ, ʊ/ -> /e, o, u/'
    )

    #/ˈe/ -> /ˈɛ/
    #/ɛ/ -> /e/
    word.sub('ˈe', 'ˈɛ', description='')
    word.sub('(?<!ˈ)ɛ', 'e', description='')

    #/kʷ/ -> /p/
    word.sub('kʷ', 'p', description='')

    #/kt, ɡn, ks, sk/ -> /pt, mn, ps, ʃt/
    word.sub('kt', 'pt', description='')
    word.sub('ɡn', 'mn', description='')
    word.sub('ks', 'ps', description='')
    word.sub('sk', 'ʃt', description='')

    return word

def Latin2Romanian(word):
    word = Latin2EasternRomance(word)
    word.set_stage('Romanian')

    #velar palatalization
    #/kE, kI/ -> /ʧE, ʧI/
    #/ɡE, ɡI/ -> /ʤE, ʤI/
    word.sub('k(?=ˈ*[eɛi])', 'ʧ', description='')
    word.sub('ɡ(?=ˈ*[eɛi])', 'ʤ', description='')

    #intervocalic /l/ -> /r/
    word.sub('(?<=[aeɛiou])l(?=ˈ*[aeɛioɔu])', 'r', description='')

    #/ʎ/ -> /j/
    word.sub('ʎ', 'j', description='')

    #final /o, u/ -> ∅
    word.sub('[ou]$', '', description='')

    #/ɛ/ -> /je/
    word.sub('ˈɛ', 'jˈe', description='')

    #/i/ -> /ɨ/ before nasals
    #word.sub('i(?=[mnŋ])', 'ɨ', description='')

    #/v/ -> /w/ after vowels
    word.sub('(?<=[aeəiɨou])v', 'w', description='')

    return word

def Latin2Sardinian(word):
    word = Latin2Romance(word)
    word.set_stage('Sardinian')

    #/ɛ, ɪ, ɔ, ʊ/ -> /e, i, o, u/
    word.sub('ɛ', 'e', description='')
    word.sub('ɪ', 'i', description='')
    word.sub('ɔ', 'o', description='')
    word.sub('ʊ', 'u', description='')

    #/v/ -> /b/
    word.sub('v', 'b', description='')

    #/kʷ/ -> /b/
    word.sub('kʷ', 'b', description='')

    #/ʎ/ -> /ɭɭ/
    word.sub('ʎ', 'ɭɭ', description='')

    #Simplification of consonant clusters
    word.sub('ɡn', 'nn', description='')
    word.sub('kt', 'tt', description='')
    word.sub('kt', 'tt', description='')

    #De-gemination of consonants except /n/ and /ɭ/
    word.sub('tt', 't', description='')

    return word



if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', required=True, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='RomanceReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='LATIN', help='Ancestral variety')
    parser.add_argument('-t','--trace_correct', default=True, help='Bool: whether to trace correctly reconstructed forms')
    args = vars(parser.parse_args())

    trace_correct = args['trace_correct']
    if trace_correct != True:
        if trace_correct.lower() in ['0', 'false', 'no', 'n']:
            trace_correct = False
        else:
            trace_correct = True

    test_data = load_reconstruction_file(args['file'], args['ancestor'], sep=',')

    lang_functions = {'SARDINIAN':Latin2Sardinian,
    'ROMANIAN':Latin2Romanian,
    'ITALIAN':Latin2Italian,
    'FRENCH':Latin2ModernFrench,
    'OCCITAN':Latin2Occitan,
    'CATALAN':Latin2Catalan,
    'SPANISH':Latin2Spanish,
    'GALICIAN':Latin2Galician,
    'PORTUGUESE':Latin2Portuguese,    
    }

    for lang in args['langs']:
        lang = lang.upper()
        try:
            func = lang_functions[lang]
            test_forms([lang], func, test_data, print_correct=trace_correct)
            print('\n')
        except KeyError:
            raise KeyError(f'Variety "{lang}" not found in {args["file"]}')

