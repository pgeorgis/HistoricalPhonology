import re

from datasets.BaltoSlavic.transforms.CommonSlavic import (CommonSlavic,
                                     RegressivePalatalizationAssimilation,
                                     setRegressiveVoicingAssimilation,
                                     TransformYers)
from datasets.BaltoSlavic.transforms.regions import LechiticSorbian, NorthSlavic

from histphon.constants import ADJECTIVE_TAG, NOUN_TAG, VERB_TAG
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import finalDevoicing, shiftStress
from phonUtils.phonUtils.syllables import countMorae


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

def toWestSlavic(word, regions=[], **kwargs):
    word.set_stage('West Slavic')

    # /ɯ/ > /ɨ/ (unsure when)
    word.sub('ɯ', 'ɨ')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # Addition of /j/ before word-initial /a/
    word.sub('^(ˈ?)a', r'j\1a', description='Addition of /j/ before word-initial /a/')

    # Set regressive voicing assimilation constraint
    word = setRegressiveVoicingAssimilation(word)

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
    if word.in_region(LechiticSorbian): # PL + Sorbian
        patterns.extend([r'([^aeɛioɔuỹ])ʲ?([oɔ][̀́̂̌]?ː?)([rl]ʲ)([^aeɛioɔuỹ])', r'([^aeɛioɔuỹ])ʲ?([oɔ][̀́̂̌]?ː?)([rl])([^ʲaeɛioɔuỹ])'])
        repls.extend([r'\1\3\2\4', r'\1\3\2\4'])
        description='Liquid metathesis in medial syllables: /CVRC/ > /VRVC/'
    elif word.in_region(NorthSlavic): # CZ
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
        exception=[
            '[pbtdkɡ]ʲ[rv]ʲ',
            '[pbm]ʲ[^aæɑɐeɛəiɨɪoɔuʊʉjˈ]',
            '[ɦxwŋʂʐ]ʲ',
            '[td]ʲ[kɡ]',
            'ʲvʲ',
            r'([pbtdkɡ])ʲ([rl])',
        ], #'rʲ[tdʦʣ]'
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

    # if word.etymon == 'sôlĭ' and word.in_region(Lechitic):
    #     word.transform(WestSlavicWeakYers)
    word.transform(TransformYers, type='WEAK', remove_accent=True, description='Loss of weak yers /ĭ, ŭ/ > ∅')


    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː/
    word.sub('[iu]̆j', 'ɨː', description='Contraction of diphthongs with strong yers /ĭj, ŭj/ > /ɨː/')

    # Loss of final /i/ on verbal infinitives
    if VERB_TAG in word.pos:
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
    if len(pos) == 0:
        print(f"Warning: No part of speech tag found for /{form}/. Skipping Czech vowel length rule.")
        return form
    else:
        if len(pos) > 1:
            print(f"Warning: >1 part of speech tag found for /{form}/ ({', '.join(pos)}). Using '{pos[0]}'")
        pos = pos[0]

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
                (ADJECTIVE_TAG, 'iː') # <-ý> : ADJ; MASC, NOM, SG
            ]
            long_root_short_themes = [
                (NOUN_TAG, 'o'), # <-o> : NOUN; NEU, NOM, SG
                (NOUN_TAG, 'a') # <-a> : NOUN; FEM, NOM, SG + MASC/NEU, GEN, SG
            ]
            short_root_themes = [
                (NOUN_TAG, 'a') # <-a> : NOUN; FEM, NOM, SG + MASC/NEU, GEN, SG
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

    # /lʲ/ > /ʎ/ word finally and before /æ/ (why?)
    word.sub('lʲ(?=$|æ)', 'ʎ', description='/lʲ/ > /ʎ/ word finally and before /æ/', uncertain=True)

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
    
    # Stress fixed on first syllable
    word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')

    # Vowel denasalization
    word.sub('[eɛ]̃', 'ɛ', description='Vowel denasalization: /ẽ/ > /æ/')
    word.sub('õː?', 'u', description='Vowel denasalization: /õ/ > /u/')

    # Short /o/ > /ɔ/
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')

    # Final obstruent devoicing
    word.set_rule(func=finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ɦ', 'ʣ', 'ʤ', 'ʥ'], devoice_dict=word.devoice_dict, id='final devoicing', description='Final obstruent devoicing')

    # Chain shift:
    # Non-palatalized /l/ > /ɫ/ > /w/
    # Palatalized /lʲ, ʎ/ > /l/
    word.sub('l(?!ʲ)', 'w', description='Non-palatalized /l/ > /ɫ/ > /w/')
    word.sub('lʲ|ʎ', 'l', description='Palatalized /lʲ/ > /l/')

    # /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/
    word.multisub(
        patterns=['tʲj?', 'dʲj?', 'sʲj?', 'zʲj?', 'nʲj?'],
        repls=['ʨ', 'ʥ', 'ɕ', 'ʑ', 'ɲ'],
        description='Palatal assibilation: /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/'
    )

    # Loss of palatalization except before /i, e, j/
    word.sub('ʲ(?!ˈ?[ieɛj])', '', description='Loss of palatalization except before front vowels')

    # Loss of vowel length distinctions
    word.sub('ː', '', description='Loss of vowel length distinctions')

    return word

def toUpperSorbian(word, **kwargs):
    word.set_stage('Upper Sorbian')

    # /ɨ/ > /ɪ/
    word.sub('ɨ', 'ɪ')

    # /ɛ/ > /e/ after palatalized consonants
    word.sub(rf'(?<=[ʲʨʥɕʑɲ])(ˈ)?ɛ', r'\1e', description='/ɛ/ > /e/ after palatalized consonants')

    # /ɡ/ > /ɦ/
    word.sub('ɡʲ?', 'ɦ', description='/ɡ/ > /ɦ/')

    # /r/ > /ʀ/
    word.sub('r', 'ʀ')

    # /v, vʲ/ > /β, ɥ/
    word.multisub(
        patterns=['v', '[vβw]ʲ'],
        repls=['w', 'ɥ'],
        description='/v, vʲ/ > /w, ɥ/'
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

    # /ʦʲ/ > /ʦ/
    word.sub('ʦʲ', 'ʦ', description='/ʦʲ/ hardens to /ʦ/', uncertain=True)

    # Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o, ě > a
    word.sub(r'ɛː?([tdszʦrln])(?!ʲ)', r'a\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: ě > a')
    word.sub(r'e([tdszʦrln])(?!ʲ)', r'o\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o')

    # Loss of vowel length on oral vowels
    word.sub('(?<!̃)ː', '', description='Loss of vowel length on oral vowels')

    # /o/ lengthens to /oː/ before word-final voiced consonants, apart from nasals
    word.sub(r'o(̃)?(?=[bdɡvzʒʐɣɦlɫʎr]+$)', r'o\1ː', description='/o/ lengthens to /oː/ before word-final voiced consonants')

    word.sub('l(?!ʲ)', 'ɫ', description='/l/ > /ɫ/')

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
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ', 'ʐ', 'ɦ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing',
    )

    # Voicing assimilation
    word.sub(r'([ptkf]ʲ?)ʐ', r'\1ʂ', description='Voicing assimilation')
    word.sub(r'([ptkfsʃx]ʲ?)v(ʲ?)', r'\1f\2', description='Voicing assimilation')

    word.set_stage('Modern Polish')

    # /ɫ/ > /w/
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

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # /tʲ, rʲ, nʲ/ > /ʦ, ʐ, ɲ/
    word.multisub(
        patterns=['rʲj?(?=$|ˈ?[aeɛiɨoɔu])', 'tʲj?', 'nʲj?'],
        repls=['ʐ', 'ʦ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, rʲ, nʲ/ > /ʦ, ʐ, ɲ/'
    )
    
    # Loss of palatalization /lʲ, zʲ/ > /l, z/
    word.multisub(
        patterns=['lʲ', 'zʲ'],
        repls=['l', 'z'],
        description='Loss of palatalization /lʲ, zʲ/ > /l, z/'
    )

    # Final obstruent devoicing
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ', 'ʐ', 'ɦ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing',
    )

    # /ɫ/ > /w/
    word.sub('ɫ', 'w', description='/ɫ/ > /w/')

    # /e, o/ > /ɛ, ɔ/
    word.sub('e', 'ɛ', description='/e/ > /ɛ/')
    word.sub('o(?!̃)', 'ɔ', description='/o/ > /ɔ/')

    return word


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
