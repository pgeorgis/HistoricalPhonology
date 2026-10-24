import copy
import logging
import re
from collections import defaultdict
from operator import eq, ge, gt, le, lt, ne
from typing import Callable, Iterable

from histphon.constants import GENDER_TAGS, MORPH_LABEL, PART_OF_SPEECH_LABEL, TAG_SEP_CH
from histphon.loanwords import BorrowingEvent
from histphon.utils import format_as_variable
from phonUtils.phonUtils.syllables import syllabify

logger = logging.getLogger(__name__)


class Region:
    def __init__(self, name, macroregions=None):
        self.name = name
        self.regions = []
        self.macroregions = macroregions if macroregions else []
        self.compile_regions()

    def compile_regions(self):
        for region in self.macroregions:
            self.regions.extend(region.regions)
        self.regions.append(self)
        self.regions.append(self.name)

class Lect:
    def __init__(
        self,
        name=None,
        ancestor=None,
        innovations=[],
        regions=[],
        dialects=[],
        **kwargs,
        ):
        self.name = name

        # Specify another lect as an ancestor and it will inherit all sound changes
        # that occurred until and inclusive of that ancestor
        self.ancestor = ancestor
        self.stages = []
        self.compile_stages()

        # Phylogenetic functions can accept an optional "regions" argument to allow regional variations to sound changes
        # Any regions a Lect is initialized with will be passed to all ancestral stages to generate a region-specific recipe
        self.regions = set(regions)
        self.compile_regions()

        # Store information about dialects
        self.macrolect = None
        self.dialects = set(dialects)

        # Innovations: list of additional sound change transformations (functions) to apply,
        # specific to this lect, after inheriting ancestors' sound changes
        self.innovations = innovations
        self.kwargs = kwargs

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
        self.regions.update(set(all_regions))

    def compile_recipe(self):
        # Inherit all sound changes from ancestors with any regional variations
        components = []
        for stage in self.stages:
            for transform in stage.innovations:
                if isinstance(transform, tuple):
                    transform, kwargs = transform
                    kwargs['regions'] = kwargs.get('regions', set())
                    kwargs['regions'].update(self.regions)
                else:
                    kwargs = {'regions': stage.regions.union(self.regions)}
                components.append((stage, transform, kwargs))

        # Chain component functions into a single "recipe" of sound changes for the lect
        def recipe(form, components, start_from=None, **kwargs):
            starting_point_found = False
            all_stages = [stage.name for stage, _, _ in components]
            if start_from is not None and start_from not in all_stages:
                # First check if start_from is a macrolect of an ancestral dialect
                # e.g. "Old English" when the more precise ancestor is "Anglian Old English"
                macrolect_stages = {stage.macrolect.name: stage for stage, _, _ in components if stage.macrolect}
                if start_from in macrolect_stages:
                    # Replace start_from with macrolect name if this is found instead
                    start_from = macrolect_stages[start_from].name
                else:
                    # If starting point lect is not listed as one of the stages
                    # assume all stages are to be used and default to no explicit starting point
                    start_from = None
            
            # Initialize simulated form to undergo omitted earlier stages
            simulated_etymon = form.etymon
            simulated_form: Reflex = copy.deepcopy(form)
            simulated_form.form = simulated_etymon
            simulated_form.starting_form = simulated_etymon
            simulated_form.forms = [simulated_etymon]

            def inherit_ancestor_properties(form: Reflex, simulated_form: Reflex, stage_transform: Callable):
                """Inherit properties from earlier stages such as morphological changes or active phonological rules or constraints, without applying sound changes from those stages."""
                simulated_form: Reflex = stage_transform(simulated_form, **args, **kwargs)
                form.illegal_sequences = simulated_form.illegal_sequences
                form.rules = simulated_form.rules
                form.rule_counter = simulated_form.rule_counter
                # Inherit any custom properties of the reflex
                # Also inherit any intermittent changes to morphological properties or part of speech
                inheritable_properties: set = simulated_form.inheritable_properties
                inheritable_properties.add("pos")
                inheritable_properties.add("morph")
                for property in inheritable_properties:
                    value = getattr(simulated_form, property)
                    form.set_property(property, value)
                form.inheritable_properties = simulated_form.inheritable_properties
                return form, simulated_form

            stage_transforms_inherited = set()
            for stage, transform, args in components:
                if start_from is not None and not starting_point_found:
                    form, simulated_form = inherit_ancestor_properties(form, simulated_form, transform)
                    stage_transforms_inherited.add((stage.name, transform))
                elif start_from is None or (starting_point_found and stage.name != start_from):
                    form = transform(form, **args, **kwargs)
                if start_from is not None and stage.name == start_from:
                    starting_point_found = True
                    if (stage.name, transform) not in stage_transforms_inherited:
                        form, simulated_form = inherit_ancestor_properties(form, simulated_form, transform)
                        stage_transforms_inherited.add((stage.name, transform))
            return form

        func = lambda form, **kwargs: recipe(form, components, **kwargs)
        return func

    def reflex(self, form, start_from=None, pos='', morph='', properties: dict = None, **kwargs):
        if isinstance(form, str):
            reflex_kwargs = self.kwargs.copy()
            reflex_kwargs.update(kwargs)
            form = Reflex(
                form,
                pos=pos,
                morph=morph,
                properties=properties,
                regions=self.regions,
                **reflex_kwargs
            )
        return self.recipe(form, start_from=start_from, **kwargs)


class Dialect(Lect):
    """Create a clone of another Lect with optionally differing regions and/or innovations."""

    def __init__(self,
                 other_lect: Lect,
                 name: str,
                 regions: list | None = None,
                 innovations: list | None = None,
                 **kwargs,
                 ):
        super().__init__(
            name=name,
            ancestor=other_lect.ancestor,
            innovations=innovations if innovations else other_lect.innovations,
            regions=regions if regions else other_lect.regions,
            **kwargs
        )
        other_lect.dialects.add(self)
        self.macrolect = other_lect


class Reflex:
    def __init__(self,
                 form: str,
                 etymon: str = None,
                 pos: str | list = [],
                 morph: str | list = [],
                 concept: str = None,
                 regions: list = None,
                 properties: dict = None,
                 **kwargs
                 ):
        self.form = form
        self.forms = [form]
        self.starting_form = form
        self.etymon = self.starting_form if etymon is None else etymon
        self.concept = concept
        self.pos = pos.split(TAG_SEP_CH) if isinstance(pos, str) else pos
        self.morph = morph.split(TAG_SEP_CH) if isinstance(morph, str) else morph
        self.is_loanword = False
        self.inheritable_properties = {"pos", "morph", "is_loanword"}
        self.compile_properties(properties)
        self.subs = {}
        self.n_changes = 0
        self.transforms = {}
        self.illegal_sequences = {}
        self.rules = {}
        self.rule_counter = 0
        self.stage = ''
        self.stages = defaultdict(lambda:[])
        self.stage_indices = {}
        self.regions = set(regions) if regions else set()
        self.kwargs = kwargs
    
    def matches(self, regex: str | re.Pattern) -> re.Match | None:
        if isinstance(regex, str):
            regex = re.compile(regex)
        return regex.search(self.form)

    def add_form(self,
                 new_form: str,
                 description: str = '',
                 resolve_illegal_seqs: bool = True,
                 apply_rules: bool = True,
                 uncertain: bool = False,
                 ):
        if uncertain:
            description += " [UNCERTAIN]"
        new_form = new_form.strip()
        if self.stage != '':
            self.stages[self.stage].append(new_form)
        if self.n_changes == 0:
            last_transform = "Etymon"
        else:
            last_transform, last_starting_form, _ = self.transforms[self.n_changes]

        if description != last_transform:
            if new_form != self.form:
                self.n_changes += 1
                self.transforms[self.n_changes] = description, self.form, new_form
        elif new_form != self.form:
            # New form but same transform
            if last_starting_form == new_form:
                # Multi-step transformation that results in same form as starting form for transformation: delete transformation
                del self.transforms[self.n_changes]
                self.n_changes -= 1
            else:
                self.transforms[self.n_changes] = description, last_starting_form, new_form

        # Add new form, resolve illegal sequences, and apply rules
        if new_form != self.form:
            self.forms.append(new_form)
            self.form = new_form
            if resolve_illegal_seqs:
                self.resolve_illegal_sequences()
            if apply_rules:
                self.apply_rules()

    def set_stage(self, stage, add_regions=None, remove_regions=None):
        self.stage = stage
        self.stage_indices[self.n_changes + 1] = stage
        if add_regions or remove_regions:
            self.update_regions(add_regions, remove_regions)
        # Apply existing rules and resolve illegal sequences upon starting new stage
        self.resolve_illegal_sequences()
        self.apply_rules()

    def count_syllables(self, **kwargs) -> int:
        self.syllables = syllabify(self.form, **kwargs)
        self.n_syl = len(self.syllables)
        return self.n_syl

    def transform(self,
                  func: Callable,
                  description: str = '',
                  apply_rules: bool = True,
                  uncertain: bool = False,
                  excepted_etyma: list = None,
                  **kwargs
                  ):
        if excepted_etyma and self.check_etymon(excepted_etyma):
            return # skip if etymon is listed as an exception
        form = self.form
        exception = kwargs.pop('exception', None)
        new_form = func(form, **kwargs)
        if check_exceptions(form, new_form, exception):
            return
        self.add_form(
            new_form,
            description,
            apply_rules=apply_rules,
            uncertain=uncertain,
        )

    def sub(self,
            pattern: str,
            repl: str,
            description: str = '',
            exception: list = None,
            resolve_illegal_seqs: bool = True,
            apply_rules: bool = True,
            excepted_etyma: list = None,
            uncertain: bool = False,
            ):
        if excepted_etyma and self.check_etymon(excepted_etyma):
            return # skip if etymon is listed as an exception
        form = self.forms[-1]
        matches = re.findall(pattern, form)
        new_form = re.sub(pattern, repl, form)
        if new_form != form:
            self.subs[len(self.forms)] = matches, repl

        #Cancel the substitution if it matches one of the exceptions, if the exception was not previously present
        if check_exceptions(form, new_form, exception):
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
            matches = ', '.join(sorted(list(set(m))))
            description = f'/{matches}/ > /{repl}/'

        self.add_form(
            new_form,
            description,
            resolve_illegal_seqs=resolve_illegal_seqs,
            apply_rules=apply_rules,
            uncertain=uncertain,
        )

    def sub_syl(self,
                pattern: str,
                repl: str,
                syl_type: str ='ALL',
                use_context: bool = False,
                description: str = '',
                exception: bool = None,
                apply_rules: bool = True,
                excepted_etyma: list = None,
                uncertain: bool = False,
                **kwargs
                ):
        """Performs substitution only in open/closed syllables
        syl_type :: str, {'OPEN', 'CLOSED', 'STRESSED', 'UNSTRESSED'}"""
        if excepted_etyma and self.check_etymon(excepted_etyma):
            return # skip if etymon is listed as an exception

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
                    result = []
                    last_end = 0
                    for m in re.finditer(pattern, tr):
                        start, end = m.span()
                        # keep text before match
                        result.append(tr[last_end:start])

                        # check bounds
                        if not (min(syl_i) <= start and end-1 <= max(syl_i)):
                            # outside bounds -> keep original
                            result.append(tr[start:end])
                        else:
                            # inside bounds -> replace
                            result.append(m.expand(repl))
                        last_end = end
                    # append remaining text
                    result.append(tr[last_end:])
                    tr = ''.join(result)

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
        if check_exceptions(self.forms[-1], new_form, exception):
            return

        self.add_form(new_form, description, apply_rules=apply_rules, uncertain=uncertain)

    def sub_nsyl(self,
                 pattern: str,
                 repl: str,
                 n_syl: int,
                 op: str,
                 description: str = '',
                 exception: list = None,
                 excepted_etyma: list = None,
                 apply_rules: bool = True,
                 uncertain: bool = False,
                 **kwargs
        ):
        """Performs substitution only in words with specified length in syllables"""
        if excepted_etyma and self.check_etymon(excepted_etyma):
            return # skip if etymon is listed as an exception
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
            if check_exceptions(self.forms[-1], new_form, exception):
                return

            self.add_form(new_form, description, apply_rules=apply_rules, uncertain=uncertain)

    def multisub(self,
                 patterns: list[str],
                 repls: list[str],
                 n_syl: int = None,
                 syl_type: str = None,
                 apply_rules: bool = True,
                 **kwargs
        ):
        if len(patterns) != len(repls):
            raise AssertionError(f'Number of patterns must match number of replacements:\nPatterns: {patterns}\nRepls: {repls}')
        for pattern, repl in zip(patterns, repls):
            if n_syl != None:
                self.sub_nsyl(pattern, repl, n_syl=n_syl, apply_rules=apply_rules, **kwargs)
            elif syl_type != None:
                self.sub_syl(pattern, repl, syl_type=syl_type, apply_rules=apply_rules, **kwargs)
            else:
                self.sub(pattern, repl, apply_rules=apply_rules, **kwargs)

    def if_inhistory(self,
                     hist_patterns: list[str],
                     stage: str = None,
                     func: Callable = None,
                     patterns: list[str] = None,
                     repls: list[str] = None,
                     match: bool = True,
                     excepted_etyma: list[str] = None,
                     description: str = None,
                     **kwargs
                     ):
        if excepted_etyma and self.check_etymon(excepted_etyma):
            return # skip if etymon is listed as an exception
        # specify a change that should only apply if some condition is met by an earlier form of the word
        if stage:
            if stage not in self.stages and not self.is_loanword:
                logger.warning(f'Reflex has no stage "{stage}"! Skipping history-based change.')
                return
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
        id,
        new_id=None,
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


    def end_rule(self, id, error_on_missing=True):
        try:
            del self.rules[id]
        except KeyError:
            if error_on_missing:
                raise KeyError(f'Error: no rule with ID "{id}" found!')
            else:
                pass

    def apply_rules(self, recursive=False):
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
        if recursive is False:
            self.apply_rules(recursive=True)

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

    def add_irregularity(self, etyma, patterns, repls, description=None, **kwargs):
        """Add an irregular sound change that applies to only specific words"""
        if self.etymon in etyma:
            if not description:
                pattern_str = ','.join(patterns)
                repl_str = ','.join(repls)
                description = f'Irregularity (/{self.etymon}/): /{pattern_str}/ > /{repl_str}/'
            self.multisub(patterns=patterns, repls=repls, description=description, **kwargs)

    def trace_changes(self):
        changes = [f'{self.starting_form}\t\tEtymon']
        changes_by_stage = {}
        stage_counter = 1
        last_stage = None
        for idx, (description, old_form, new_form) in self.transforms.items():
            if idx in self.stage_indices:
                stage = self.stage_indices[idx]
                last_stage = stage
                changes.append(f'STAGE {stage_counter}: {stage.upper()}')
                changes_by_stage[stage] = []
                stage_counter += 1
            changes.append(f'{old_form} > {new_form}\t{description}')
            changes_by_stage[last_stage].append({'old': old_form, 'new': new_form, 'description': description})
        changes.append(f'{self.form}\t\tFinal form')
        changes = '\n'.join(changes)
        return changes, changes_by_stage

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

    def update_regions(self, add_regions=None, remove_regions=None):
        if add_regions:
            self.regions.update(add_regions)
            self.regions.update(set(region.name for region in add_regions if isinstance(region, Region)))
        if remove_regions:
            self.regions = self.regions - set(remove_regions) - set(region.name for region in remove_regions if isinstance(region, Region))

    def in_region(self, *regions):
        regions_check = set(region.name if isinstance(region, Region) else region for region in regions)
        return any(region in self.regions for region in regions_check)

    def is_pos(self, *tags):
        """Checks if a reflex has any of a set of part of speech tags."""
        return any(tag in self.pos for tag in tags)
    
    def is_morph(self, *tags, all=False):
        """Checks if a reflex has any or all of a set of morphological tags."""
        if all:
            return all(tag in self.morph for tag in tags)
        return any(tag in self.morph for tag in tags)

    def change_morph(self,
                     etyma: list = None,
                     remove_tags: list = None,
                     add_tags: list = None,
                     patterns: list = None,
                     repls: list = None,
                     **kwargs
                     ):
        """Modify the morphological tags associated with a reflex."""
        if etyma and self.etymon not in etyma:
            return
        if remove_tags is not None:
            for tag in remove_tags:
                self.morph.remove(tag)
        if add_tags is not None:
            for tag in add_tags:
                self.morph.append(tag)
        if patterns is not None:
            self.multisub(patterns=patterns, repls=repls, **kwargs)
    
    def change_gender(self, old_gender: str, new_gender: str, **kwargs):
        """Change the gender tag of a reflex."""
        if old_gender not in GENDER_TAGS:
            raise ValueError(f"Tag <{old_gender}> is not a gender tag!")
        if new_gender not in GENDER_TAGS:
            raise ValueError(f"Tag <{new_gender}> is not a gender tag!")
        self.change_morph(
            remove_tags=[old_gender],
            add_tags=[new_gender],
            **kwargs
        )

    def compile_properties(self, properties: dict):
        if properties is not None:
            for property, value in properties.items():
                self.set_property(property, value, inheritable=True)

    def set_property(self, property: str, value, inheritable: bool = True):
        """Add a custom property of a reflex and optionally mark it as inheritable."""
        property = format_as_variable(property)
        setattr(self, property, value)
        if inheritable:
            self.inheritable_properties.add(property)

    def loan_into(self, etyma: list, target_lects: list):
        """Raises an BorrowingEvent exception which will abort further changes within the source language.
        NB: Requires @loanword_source to be set as innovation function decorator."""
        if self.check_loanword_criteria(etyma, target_lects):
            raise BorrowingEvent(self)

    def loan_from(self,
                  etyma: list,
                  source: Lect | Iterable | str,
                  patterns: list = None,
                  repls: list = None,
                  description: str = None,
                  **kwargs
                  ):
        """Replaces the current Reflex object with a Reflex object from the source
        lect including changes up until the borrowing event."""
        if self.check_loanword_criteria(etyma):

            # TODO add better method for including a description of the borrowing event; this won't be marked if no further changes
            if description is None:
                description = f"--> /{self.form}/ borrowed from {source.name if isinstance(source, Lect) else source}"

            if isinstance(source, Lect):
                # Add loan_target kwarg flag in order to match when referenced from loan_into()
                self_kwargs = self.kwargs.copy()
                self_kwargs["loan_target"] = self.stage

                # Derive the etymon instead via the loanword source lect
                loanword = source.reflex(
                    self.etymon,
                    pos=self.pos,
                    morph=self.morph,
                    **self_kwargs
                )

                # Inherit stage, regions, and rules/parameters from target lect
                loanword.set_stage(self.stage)
                loanword.inheritable_properties = self.inheritable_properties
                for property in self.inheritable_properties:
                    value = self.__getattribute__(property)
                    loanword.set_property(property=property, value=value, inheritable=True)
                loanword.illegal_sequences = self.illegal_sequences
                loanword.rules = self.rules
                loanword.rule_counter = self.rule_counter
                loanword.regions = self.regions
            elif isinstance(source, str):
                self.sub(self.form, source, description=description)
                loanword = self
            elif isinstance(source, Iterable):
                if len(source) != len(etyma):
                    raise ValueError("Unequal numbers of etyma and source supplied")
                etymon_loansource_pairs = dict(zip(etyma, source))
                self.sub(self.form, etymon_loansource_pairs[self.etymon], description=description)
            else:
                raise TypeError(f"Expected Lect or Iterable, found {type(source)}")

            loanword.is_loanword = True

            # Apply additional changes associated with entering the target language
            if patterns is not None and repls is not None:
                loanword.multisub(patterns, repls, description=description, **kwargs)

            return loanword

        return self
    
    def check_etymon(self, etyma: list) -> bool:
        return self.etymon in etyma

    def check_loanword_criteria(self, etyma: list, target_lects: list = None) -> bool:
        """Check if the reflex's etymon and target lect match the borrowing criteria."""
        if not self.check_etymon(etyma):
            return False
        if target_lects and self.kwargs.get("loan_target") not in target_lects:
            return False
        return True



def check_exceptions(original_form, new_form, exception):
    """Check if a new form violates/matches one of the exceptions to a substition,
    if the exception was not previously present in the original form"""
    if exception is None:
        return False
    for exc in exception:
        matches = re.findall(exc, new_form)
        if len(matches) > 0 and isinstance(matches[0], tuple):
            matches = set(match_i for match in matches for match_i in match)
        for match in matches:
            if match not in original_form:
                return True
        if len(matches) > 0 and not re.search(exc, original_form):
            return True
    return False
