from collections import defaultdict
import re
from operator import lt, gt, le, ge, eq, ne
from phonUtils.ipaTools import normalize_ipa_ch
from phonUtils.segment import segment_ipa, _is_vowel
from phonUtils.syllables import syllabify

def strip_ch(string, to_remove):
    """Removes a set of characters from strings"""
    to_remove_regex = '|'.join(to_remove)
    string = re.sub(to_remove_regex, '', string)
    return string

class Region:
    def __init__(self, name, macroregion=None):
        self.name = name
        self.regions = []
        self.macroregion = macroregion
        self.compile_regions()
    
    def compile_regions(self):
        if self.macroregion is not None:
            self.regions.extend(self.macroregion.regions)
        self.regions.append(self.name)

class Lect:
    def __init__(
        self,
        name=None,
        ancestor=None,
        innovations=[],
        regions=[],
        ):
        self.name = name

        # Specify another lect as an ancestor and it will inherit all sound changes 
        # that occurred until and inclusive of that ancestor
        self.ancestor = ancestor
        self.stages = []
        self.compile_stages()

        # Phylogenetic functions can accept an optional "regions" argument to allow regional variations to sound changes
        # Any regions a Lect is initialized with will be passed to all ancestral stages to generate a region-specific recipe
        self.regions = regions
        self.compile_regions()

        # Innovations: list of additional sound change transformations (functions) to apply, 
        # specific to this lect, after inheriting ancestors' sound changes
        self.innovations = innovations

        # Compile all ancestral sound changes and regional variations into a single recipe
        self.recipe = self.compile_recipe()

        # Phonological inventory and constraints
        # self.constraints = []
        # self.vowels = []
        # self.consonants = []
        # self.tonemes = []

    def compile_stages(self):
        if self.ancestor:
            self.stages.extend(self.ancestor.stages)
        self.stages.append(self)
    
    def compile_regions(self):
        all_regions = []
        if self.ancestor is not None:
            all_regions.extend(self.ancestor.regions)
        for region in self.regions:
            if isinstance(region, str):
                all_regions.append(region)
            else:
                all_regions.extend(region.regions)
        self.regions = set(all_regions)
    
    def compile_recipe(self):
        # Inherit all sound changes from ancestors with any regional variations
        components = []
        for stage in self.stages:
            for transform in stage.innovations:
                if isinstance(transform, tuple):
                    transform, kwargs = transform
                    kwargs['regions'] = self.regions
                else:
                    kwargs = {'regions':self.regions}
                components.append((transform, kwargs))

        # Chain component functions into a single "recipe" of sound changes for the lect
        def recipe(form, components, **kwargs):
            r = form
            for transform, args in components:
                r = transform(r, **args, **kwargs)
            return r

        func = lambda form, **kwargs: recipe(form, components, **kwargs)
        return func

    def reflex(self, form, **kwargs):
        return self.recipe(form, **kwargs)

class Word: # TODO rename to reflex?
    def __init__(self, form, pos=''):
        self.form = form
        self.forms = [form]
        self.etymon = self.forms[0]
        self.pos = pos
        self.subs = {}
        self.n_transforms = 0
        self.n_changes = 0
        self.transforms = {}
        self.illegal_sequences = {}
        self.rules = {}
        self.rule_counter = 0
        self.stage = ''
        self.stages = defaultdict(lambda:[])
        self.stage_indices = {}
        
    def add_form(self, new_form, description='', resolve_illegal_seqs=True, apply_rules=True):
        self.n_transforms += 1
        self.transforms[self.n_transforms] = description, self.form, new_form
        if new_form != self.form:
            self.n_changes += 1
        new_form = new_form.strip()
        self.forms.append(new_form)
        self.form = new_form
        if self.stage != '':
            self.stages[self.stage].append(new_form)
        if resolve_illegal_seqs:
            self.resolve_illegal_sequences()
        if apply_rules:
            self.apply_rules()
    
    def getNchanges(self):
        n_changes = 1
        for i in range(len(self.transforms), 1, -1):
            if self.transforms[i][0] != self.transforms[i-1][0]:
                if self.transforms[i][2] != self.transforms[i][1]:
                    n_changes += 1
        return n_changes
    
    def set_stage(self, stage):
        self.stage = stage
        self.stage_indices[self.n_changes + 1] = stage
    
    def count_syllables(self, **kwargs):
        self.syllables = syllabify(self.form, **kwargs)
        self.n_syl = len(self.syllables)

    def transform(self, func, description='', apply_rules=True, **kwargs):
        form = self.form
        new_form = func(form, **kwargs)
        self.add_form(new_form, description, apply_rules=apply_rules)

    def sub(self, pattern, repl, description='', exception=None, resolve_illegal_seqs=True, apply_rules=True):
        form = self.forms[-1]
        matches = re.findall(pattern, form) 
        new_form = re.sub(pattern, repl, form)
        if new_form != form:
            self.subs[len(self.forms)] = matches, repl

        #Cancel the substitution if it matches one of the exceptions, if the exception was not previously present
        if exception:
            for exc in exception:
                if not re.search(exc, form):
                    if re.search(exc, new_form):
                        return 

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
            description = f'/{matches}/ > /{repl}/'

        self.add_form(new_form, description, resolve_illegal_seqs=resolve_illegal_seqs, apply_rules=apply_rules)
    
    def sub_syl(self, pattern, repl, syl_type, use_context=False, description='', exception=None, apply_rules=True, **kwargs):
        """Performs substitution only in open/closed syllables
        syl_type :: str, {'OPEN', 'CLOSED', 'STRESSED', 'UNSTRESSED'}"""
        try:
            syl_type = syl_type.upper()
            assert syl_type in {'OPEN', 'CLOSED', 'STRESSED', 'UNSTRESSED', 'ALL'}
        except AssertionError:
            raise ValueError('Error: syllable type arg must be one of {"OPEN", "CLOSED", "STRESSED", "UNSTRESSED", "ALL"}')
        
        syllables = syllabify(self.forms[-1], **kwargs)
        new_form = ''
        for syl in syllables:
            if syl_type in {'OPEN', 'CLOSED'}:
                attr = syllables[syl].type
            elif syl_type in {'STRESSED', 'UNSTRESSED'}:
                attr = syllables[syl].stressed
            if syl_type == 'ALL' or attr == syl_type:
                if use_context:

                    # Find following syllables
                    nxt_syl = [syl_j for syl_j in syllables if syl_j > syl]
                    
                    # Retrieve onset and nucleus of next syllable
                    if len(nxt_syl) > 0:
                        nxt_onset = ''.join(syllables[nxt_syl[0]].onset)
                        nxt_nucleus = ''.join(syllables[nxt_syl[0]].nucleus)
                    else:
                        nxt_onset = ''
                        nxt_nucleus = ''
                    
                    # Find preceding syllables
                    prev_syl = [syl_j for syl_j in syllables if syl_j < syl]

                    # Retrieve the coda of the preceding syllable
                    if len(prev_syl) > 0:
                        prev_coda = ''.join(syllables[prev_syl[-1]].coda)
                    else:
                        prev_coda = ''
                    
                    # Define the current syllable, target of transformation
                    nucleus = ''.join(syllables[syl].syl)

                    # Define wider context
                    tr = prev_coda+nucleus+nxt_onset+nxt_nucleus

                    # Define indices of target syllable and context
                    if prev_coda != '':
                        coda_i = (0, len(prev_coda)-1)
                        syl_i = (coda_i[-1]+1, coda_i[-1]+len(nucleus))
                    else:
                        syl_i = 0, len(nucleus)-1
                    
                    # Perform the substitution only if the match to be substituted does not extend beyond the indices of the syllable
                    if re.search(pattern, tr):
                        match_i = re.search(pattern, tr).span()
                        if min(match_i) < min(syl_i) or max(match_i)-1 > max(syl_i):
                            pass
                        else:
                            tr = re.sub(pattern, repl, tr)
                    
                    # Remove the context
                    if prev_coda != '':
                        tr = re.sub(f'^{prev_coda}', '', tr)
                    if nxt_onset+nxt_nucleus != '':
                        tr = re.sub(f'{nxt_onset+nxt_nucleus}$', '', tr)
                    new_form += tr

                else:
                    new_form += re.sub(pattern, repl, ''.join(syllables[syl].syl))
            else:
                new_form += ''.join(syllables[syl].syl)
        
        #Cancel the substitution if it matches one of the exceptions
        if exception:
            for exc in exception:
                if re.search(exc, new_form):
                    return 

        self.add_form(new_form, description, apply_rules=apply_rules)
    
    def sub_nsyl(self, pattern, repl, n_syl, op, description='', exception=None, apply_rules=True, **kwargs):
        """Performs substitution only in words with specified length in syllables"""
        try:
            op_dict = {"<":lt, ">":gt, ">=":ge, "<=":le, "=":eq, "==":eq, "!=":ne}
            assert op in op_dict
            op = op_dict[op]
        except AssertionError:
            raise ValueError('Error: operation must be one of {"<", ">", ">=", "<=", "=", "==", "!="}')
        syllables = syllabify(self.forms[-1], **kwargs)
        Nsyl = len(syllables)
        if op(Nsyl, n_syl):
            new_form = re.sub(pattern, repl, self.forms[-1])

            #Cancel the substitution if it matches one of the exceptions
            if exception:
                for exc in exception:
                    if re.search(exc, new_form):
                        return 

            self.add_form(new_form, description, apply_rules=apply_rules)
    
    def multisub(self, patterns, repls, n_syl=None, syl_type=None, apply_rules=True, **kwargs):
        #n = self.n_transforms
        if len(patterns) != len(repls):
            raise AssertionError(f'Number of patterns must match number of replacements:\nPatterns: {patterns}\nRepls: {repls}')
        for pattern, repl in zip(patterns, repls):
            if n_syl != None:
                self.sub_nsyl(pattern, repl, n_syl=n_syl, apply_rules=apply_rules, **kwargs)
            elif syl_type != None:
                self.sub_syl(pattern, repl, syl_type=syl_type, apply_rules=apply_rules, **kwargs)
            else:
                self.sub(pattern, repl, apply_rules=apply_rules, **kwargs)
        # for i in range(len(patterns)-1):
        #     n += 1
        #     del self.transforms[n]
        # total = self.n_transforms
        # for i in range(n, total):
        #     self.transforms[n-1] = self.transforms[n]
        #     self.n_transforms -= 1
    
    def if_inhistory(self, hist_patterns, stage=None, func=None, patterns=None, repls=None, match=True, description=None, **kwargs):
        # specify a change that should only apply if some condition is met by an earlier form of the word
        if stage:
            if stage not in self.stages:
                raise KeyError(f'Error: word has no stage "{stage}"')
            earlier_forms = set(self.stages[stage])
        else:
            earlier_forms = set(self.forms[:-1])
        
        inhistory = False
        for pattern in hist_patterns:
            for form in earlier_forms:
                if re.search(pattern, form):
                    inhistory = True
                    break

        if (inhistory and match) or (not inhistory and not match):
            if func:
                self.transform(func, description=description, **kwargs)
            elif patterns:
                assert repls
                self.multisub(patterns=patterns, repls=repls, description=description, **kwargs)
        
    
    def set_rule(self, func=None, patterns=None, repls=None, description=None, immediate=True, id=None, priority=None, **kwargs):
        self.rule_counter += 1
        if id is None:
            id = self.rule_counter
        if description is None:
            description = f'Rule {self.rule_counter}'
        if priority is None:
            priority = self.rule_counter
        if func:
            if immediate:
                self.transform(func, description=description, **kwargs)
            self.rules[id] = ('TRANSFORM', priority, func, description, kwargs)
        elif patterns:
            try:
                assert repls
                pattern_repl = {pattern:repl for pattern, repl in zip(patterns, repls)}
                if immediate:
                        self.multisub(patterns=patterns, repls=repls, description=description, **kwargs)    
                self.rules[id] = ('PATTERN', priority, pattern_repl, description, kwargs)
            except AssertionError:
                raise AssertionError(f'Error in rule "{description}": must provide a replacement pattern!')
        else:
            raise ValueError('Error in rule "{description}": must provide either a transformation or a pattern with replacements!')

    def modify_rule(
        self, 
        id, new_id=None,
        priority=None, 
        func=None, 
        add_patterns=None, add_repls=None, rm_patterns=None, 
        add_exceptions=None, rm_exceptions=None, 
        description=None,
        immediate=True,
        **kwargs):
        if id in self.rules:
            self.rules[id] = list(self.rules[id])
            if priority:
                self.rules[id][1] = priority
            if add_exceptions:
                if 'exception' in self.rules[id][-1]:
                    self.rules[id][-1]['exception'].extend(add_exceptions)
                else:
                    self.rules[id][-1]['exception'] = add_exceptions
            if rm_exceptions:
                for exc in rm_exceptions:
                    try:
                        self.rules[id][-1]['exception'].remove(exc)
                    except ValueError: # don't do anything if the exception to remove wasn't already there
                        pass
            if description:
                self.rules[id][3] = description
            if func:
                self.rules[id][2] = func
                for arg, val in kwargs.items():
                    self.rules[id][-1][arg] = val
            else:
                if add_patterns:
                    assert add_repls is not None
                    for pattern, repl in zip(add_patterns, add_repls):
                        self.rules[id][2][pattern] = repl
                if rm_patterns:
                    for pattern in rm_patterns:
                        try:
                            del self.rules[id][2][pattern]
                        except KeyError: # don't do anything if the pattern to remove wasn't already there
                            pass
                for arg, val in kwargs.items():
                    self.rules[id][-1][arg] = val
        else:
            raise KeyError(f'Error: no rule with ID "{id}" found!')
        
        if new_id:
            self.rules[new_id] = self.rules[id]
            del self.rules[id]
        
        if immediate:
            self.apply_rules()


    def end_rule(self, id):
        try:
            del self.rules[id]
        except KeyError:
            raise KeyError(f'Error: no rule with ID "{id}" found!')

    def apply_rules(self):
        # Sort rules by priority
        rules = sorted(list(self.rules.values()), key=lambda x:x[1])
        for rule in rules:
            rule_type = rule[0]
            if rule_type == 'TRANSFORM':
                func, description, kwargs = rule[2:]
                self.transform(func, apply_rules=False, description=description, **kwargs)
            else: # rule_type = 'PATTERN'
                pattern_repl, description, kwargs = rule[2:]
                self.multisub(
                    patterns=pattern_repl.keys(),
                    repls=pattern_repl.values(),
                    description=description,
                    apply_rules=False,
                    **kwargs
                )

    def add_illegal_sequence(self, pattern, repl, description, immediate=True):
        if immediate:
            # self.multisub(patterns=patterns, repls=repls, description=description)
            self.sub(pattern, repl, description=description)
        
        # Compile patterns and replacements
        #for pattern, repl in zip(patterns, repls):
        pattern = re.compile(pattern)
        #repl = re.compile(repl)
        self.illegal_sequences[(pattern, repl)] = description

    def resolve_illegal_sequences(self):
        for pattern, repl in self.illegal_sequences.keys():
            description = self.illegal_sequences[(pattern, repl)]
            form = self.forms[-1]
            new_form = pattern.sub(repl, form)
            self.add_form(new_form, description=description, resolve_illegal_seqs=False, apply_rules=False)
    
    def add_irregularity(self, etymons, patterns, repls, description=None, **kwargs):
        """Add an irregular sound change that applies to only specific words"""
        if self.etymon in etymons:
            if description:
                description = f'Irregularity (/{self.etymon}/): ' + description
            else:
                pattern_str = ','.join(patterns)
                repl_str = ','.join(repls)
                description = f'Irregularity (/{self.etymon}/): /{pattern_str}/ > /{repl_str}/'
            self.multisub(patterns=patterns, repls=repls, description=description, **kwargs)

    def trace_changes(self):
        if len(self.forms) < 2:
            return f'No changes to {self.etymon}'
        
        changes = [f'{self.etymon}\t\tEtymon']
        stage_counter = 1
        n_changes = 0
        for i in range(1, len(self.forms)):
            old, new = self.forms[i-1], self.forms[i]
            if old != new:
                n_changes += 1
                old_desc, new_desc = changes[-1].split('\t')[1], self.transforms[i][0]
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
        return changes
    
    def used_transforms(self):
        """Returns a list of sound change/transformation descriptions that affect the outcome of the word form"""
        used = []
        for i in range(1, len(self.transforms)):
            description, old, new = self.transforms[i]
            if old != new:
                used.append((description))
        return set(used)
    
    def unused_transforms(self):
        """Returns a list of sound change/transformation descriptions that do not affect the outcome of the word form"""
        used = self.used_transforms()
        unused = []
        for i in self.transforms:
            description, old, new = self.transforms[i]
            if description not in used:
                unused.append(description)
        return set(unused)

def load_reconstruction_file(input_file, parent, sep='\t'):
    contents = []
    with open(input_file, 'r') as f:
        lines = f.readlines()
        contents.extend([strip_ch(l.strip(), ['\ufeff']) for l in lines])

    header = contents[0]
    try:
        concept_i = header.index('CONCEPT')
    except ValueError:
        raise ValueError(f'Error: <CONCEPT> column not found in {input_file}')
    columns = header.split(sep)
    pos = 'POS' in [c.upper().strip() for c in columns]
    if pos:
        pos_i = 0
        for c in columns:
            if re.match('\s*[Pp][Oo][Ss]\s*', c):
                pos_i += columns.index(c)
                break
    try:
        parent_i = columns.index(parent)
    except ValueError:
        raise ValueError(f'Error: parent "{parent}" not found in {input_file}')

    languages = [header.split(sep)[i] for i in range(len(header.split(sep))) if i not in [parent_i, concept_i, pos_i]]
    
    test_data = defaultdict(lambda:defaultdict(lambda:[]))
    for line in contents[1:]:
        line = line.split(sep)
        concept = line[concept_i]
        if pos:
            pos_tag = line[pos_i].strip()
        else:
            pos_tag = ''
            pos_i = None
        reflexes = [line[i] for i in range(len(line)) if i not in [parent_i, concept_i, pos_i]]
        try:
            etymonOrth, etymonPhon = line[parent_i].split(' / ')
        except ValueError:
            etymonOrth, etymonPhon = None, line[parent_i]
        if etymonPhon != '':
            for lang, reflex in zip(languages, reflexes):
                if reflex != '':
                    if reflex[0] != '*':
                        phonForms = reflex.split(' / ')[-1].split('~')
                        phonForms = map(normalize_ipa_ch, phonForms)
                        orthForms = reflex.split(' / ')[0].split('~')
                        test_data[(concept, etymonOrth, etymonPhon, pos_tag)][lang].extend(zip(orthForms, phonForms))
    return test_data

class LangStage:
    def __init__(self, name, transform, prevStage=None):
        self.name = name
        self.transform = transform
        self.prevStage = prevStage
        self.is_etymon = is_instance(prevStage, str)
        self.prevStages = self.getPrevStages()
        self.prevTransforms = [stage.transform for stage in self.prevStages]
        #self.derivSeqs = {stage.name:stage.getPrevStages() for stage in self.prevStages}
        self.startSeqs = self.getStartSeqs()
    
    def getPrevStages(self):
        """Returns an ordered list of tuples (name, stage) of previous stages from oldest to most recent"""
        prev = []
        stage = self
        while stage.prevStage != None:
            prev.insert(0, (stage.prevStage.name, stage.prevStage))
            stage = stage.prevStage

        return prev
    
    def getStartSeqs(self):
        startSeqs = defaultdict(lambda:[])
        for i in range(len(self.prevStages)):
            name_i, startStage_i = self.prevStages[i]

            for j in range(i, len(self.prevStages)):
                name_j, startStage_j = self.prevStages[j]
                startSeqs[name_i].append(startStage_j.transform)

            # if len(self.prevStages) == 1:
            #     startSeqs[startStage.name].append(self.prevStages[i].transform)

        return startSeqs


    def deriveInput(self, inputForm, start=None):
        """Initializes Word object and applies preceding stages to a input form from earlier stages 
        in order to sync input to proper starting form for current stage"""

        if start not in self.startSeqs:
            startStageStr = '", "'.join(list(self.startSeqs.keys()))
            print(self.name, self.prevStages[0].name, self.prevTransforms)
            raise AssertionError(f'start stage "{start}" is invalid for stage "{self.name}". Must be one of: "{startStageStr}"')

        toApply = self.startSeqs[start]
        form = inputForm
        if type(form) == str:
            form = Word(form)
        for transform in toApply:
            form = transform(form)

        return form
    
    def apply(self, inputForm, start=None, **kwargs):
        if self.prevStage != None:
            if start == None:
                start = self.prevStage.name
            form = self.deriveInput(inputForm, start)
        else:
            form = Word(inputForm)
        return self.transform(form, **kwargs)


def test_forms(langs, func, test_data, trace_incorrect=True, trace_correct=True, warn_unused=False, log=None, verbose=False, **kwargs):
    ref_langs = set(l for entry in test_data for l in test_data[entry])
    for lang in langs:
        if lang not in ref_langs:
            print(f'No references found for {lang}! Skipping.')
            continue
        correct = []
        incorrect = []
        changes = []
        all_reflexes = []
        consonants = set()
        vowels = set()
        for entry in test_data:
            concept, etymonOrth, etymonPhon, pos_tag = entry
            if lang in test_data[entry]:         
                if pos_tag != '':
                    reflex = func(etymonPhon, pos=pos_tag, **kwargs)
                else:
                    reflex = func(etymonPhon, **kwargs)
                hyp = reflex.form
                refs = test_data[entry][lang]
                phonRefs = [pair[-1] for pair in refs]
                phones = set(phone for ref in phonRefs for phone in segment_ipa(ref))
                for phone in phones:
                    if _is_vowel(phone):
                        vowels.add(phone)
                    else:
                        consonants.add(phone)
                if hyp in phonRefs:
                    correct.append((concept, etymonOrth, etymonPhon, reflex, refs))
                    changes.append(reflex.getNchanges())
                else:
                    incorrect.append((concept, etymonOrth, etymonPhon, reflex, refs))
                all_reflexes.append(reflex)
        n_correct = len(correct)
        total = n_correct + len(incorrect)
        accuracy = (n_correct / total)*100
        try:
            avg_changes = sum(changes) / len(changes)
        except  ZeroDivisionError:
            avg_changes = 0
        s = f'{lang}: {round(accuracy, 1)}% [{n_correct}/{total}] (average {round(avg_changes, 1)} changes)'
        print(s)
        s += f'\n\n{lang} phones: {len(consonants)} consonants, {len(vowels)} vowels'
        s += f'\nConsonants: {", ".join(sorted(list(consonants)))}'
        s += f'\nVowels: {", ".join(sorted(list(vowels)))}'
        if trace_incorrect:
            for concept, etymonOrth, etymonPhon, reflex, refs in incorrect:
                hyp = reflex.form
                orthRefs = [pair[0] for pair in refs]
                phonRefs = [pair[-1] for pair in refs]
                l1 = f'"{concept}": /{etymonPhon}/ <{etymonOrth}>' 
                l2 = f'\t>{lang}: */{hyp}/ - /{"~".join(phonRefs)}/ <{"~".join(orthRefs)}>'
                if verbose:
                    print(l1)
                    print(l2)
                changes = reflex.trace_changes()
                if verbose:
                    print(f'{changes}\n')
                s += '\n\n' + l1 + '\n' + l2 + '\n' + changes

        if trace_correct:
            for concept, etymonOrth, etymonPhon, reflex, refs in correct:
                hyp = reflex.form
                orthRefs = [pair[0] for pair in refs]
                phonRefs = [pair[-1] for pair in refs]
                ref_i = phonRefs.index(hyp)
                orthRef = orthRefs[ref_i]
                l1 = f'"{concept}": /{etymonPhon}/ <{etymonOrth}>'
                l2 = f'\t>{lang}: /{hyp}/ <{orthRef}> ({reflex.n_changes} changes)'
                if verbose:
                    print(l1)
                    print(l2)
                s += '\n\n' + l1 + '\n' + l2
                if trace_correct:
                    changes = reflex.trace_changes()
                    s += '\n' + changes
                if verbose:
                    print('\n')
        
        #Print warning about rules/transformations that are unused and do not affect the development of any reflex
        if warn_unused:
            used_count = defaultdict(lambda:0)
            for reflex in all_reflexes:
                used_i = reflex.used_transforms()
                for rule in used_i:
                    used_count[rule] += 1
            for i in reflex.transforms:
                rule = reflex.transforms[i][0]
                if used_count[rule] == 0:
                    print(f'Warning: transform "{rule}" is not used by any word form.')
                    

        if log != None:
            with open(log, 'w') as f:
                f.write(s)
