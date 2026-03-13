import re

from transforms.EarlySlavic import (ACUTE_ACCENT, CIRCUMFLEX_ACCENT,
                                    NEOACUTE_ACCENT, SHORT_ACCENT,
                                    CommonSlavic,
                                    SlavicFinalObstruentDevoicing,
                                    TransformYers,
                                    setRegressiveVoicingAssimilation, yerLoss)
from transforms.ProtoBaltoSlavic import RegressivePalatalizationAssimilation
from transforms.regions import (NorthSlavic, Pannonia, Poland, Pomerania,
                                Sorbia, WestSlavic)

from histphon.constants import (ADJECTIVE_TAG, AFFRICATES, CONSONANTS,
                                NOUN_TAG, OBSTRUENTS, PLOSIVES, VERB_TAG,
                                VOICED_CONSONANTS, VOICELESS_CONSONANTS,
                                VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import shiftStress
from phonUtils.phonUtils.syllables import countMorae


def SlovakRhythmicRule(form: str) -> str:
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

def toWestSlavic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('West Slavic')

    # /ɯ/ > /ɨ/ (unsure when)
    word.sub('ɯ', 'ɨ')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # Addition of /j/ before word-initial /a/
    word.sub('^(ˈ?)a', r'j\1a', description='Addition of /j/ before word-initial /a/')

    # Set regressive voicing assimilation constraint
    word = setRegressiveVoicingAssimilation(
        word,
        exception=[fr'[{PLOSIVES}f]ʲ[{PLOSIVES}{AFFRICATES}]']
    )

    # West Slavic palatalization before front vowels
    word.set_rule(
        patterns=[rf'([^{VOWELS}̃ˈʲːjʃʒcɟʧʤʨʥʦʣʎɲʂʐ])(?=ˈ?[ieɛæ])'],
        repls=[r'\1ʲ'],
        id='West Slavic palatalization',
        description='West Slavic palatalization before front vowels'
    )

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([iɨ])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    # Fleeting vowel epenthesis to resolve illegal sequences  #^([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)+([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)+([^aæeɛiɨɪoɔũː̀́̂̌ʲ]ʲ?)+$
    word.set_rule(
        patterns=[
            rf'([^{VOWELS}jwsɕʲː̀́̂̌̆])(ʲ?ː?)([mnɲ]ʲ?)(?=$)',
            rf'^(([^{VOWELS}̃ː̀́̂̌ʲ]ʲ?)?([^{VOWELS}̃ː̀́̂̌ʲrlɫ]ʲ?)+)([^{VOWELS}̃ː̀́̂̌ʲrlɫ]ʲ?)+$',
            rf'^(([^{VOWELS}̃ː̀́̂̌ʲ]ʲ?))([^{VOWELS}̃ː̀́̂̌ʲrlɫ]ʲ?)+$',
            rf'^([ʧ]ʲ?)(([^ˈ{VOWELS}̃ː̀́̂̌ʲr̩]ʲ?){2,})',
            rf'^([ʧ]ʲ?)(ˈ?[rlɫ])̩([̂̌]?)([{CONSONANTS}])',
            r'(kʲ?)(tʲ?)$',
            rf'([{PLOSIVES}])ʲ?([{PLOSIVES}{AFFRICATES}])ʲ?([rlɫ])',
        ],
        repls=[r'\1\2ɛ\3', r'\1ɛ\4', r'\1ɛ\3', r'\1ɛ\2', r'\1ɛ\3\2\4', r'\1ɛ\2', r'\1\2ɛ\3'],
        immediate=False,
        priority=0,
        id='fleeting vowel epenthesis',
        description='Fleeting vowel epenthesis to resolve illegal clusters'
    )

    # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
    if word.accent in (CIRCUMFLEX_ACCENT, SHORT_ACCENT):
        word.sub(r'^(ô)(ː?)([rl])([^aeɛioɔuỹ])', r'\3â\2\4', description='Liquid metathesis in circumflex syllables: /ôRC/ > /RâC/')

    # Pretonic short /e/ is deleted after palatals
    word.sub('([ʧɲʎcɟ]ʲ?)e(?=[^ː̃].*[̀́̂̌ː])', r'\1', description='Pretonic /e/ is deleted after palatal consonants')

    # Palatal assibilation
    word.sub('c', 'ʦʲ')
    word.sub('ɟ', 'ʣʲ')

    # Proto-Slavic <*ę> /ẽ/ > /æ̃/
    word.sub(r'e([̂̌])?̃', r'æ\1̃', description='Proto-Slavic <*ę> /ẽ/ > /æ̃/')

    return word

def toProtoCzechSlovak(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Proto-Czech-Slovak')

    # Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/
    # In Lechitic /o/ remains unchanged but in Czech/Slovak it becomes /a/
    # Czech additionally lengthens to /aː/ in acute syllables (not in Slovak)
    # Slovak additionally lengthens to /aː/ in neoacute syllables (not in Czech)
    if word.in_region(NorthSlavic): # CZ
        lengthening_accent = ACUTE_ACCENT
        lengthening_accent_label = "acute"
    else: # SK
        lengthening_accent = NEOACUTE_ACCENT
        lengthening_accent_label = "neo-acute"
    patterns=[
        rf'([^{VOWELS}̃])ʲ?([eɛa])([̀́̂̌]?)ː?([rl]ʲ)([^{VOWELS}̃])',
        rf'([^{VOWELS}̃])ʲ?([eɛa])([̀́̂̌]?)ː?([rl])([^ʲ{VOWELS}̃])'
    ]
    repls = [
        r'\1\4\2\3ː\5',
        r'\1\4\2\3ː\5'
    ]
    if word.accent == lengthening_accent:
        patterns.extend([
            rf'([^{VOWELS}̃])ʲ?([o])([̀́̂̌]?)ː?([rl]ʲ)([^{VOWELS}̃])',
            rf'([^{VOWELS}̃])ʲ?([o])([̀́̂̌]?)ː?([rl])([^ʲ{VOWELS}̃])'
        ])
        repls.extend([
            r'\1\4a\3ː\5',
            r'\1\4a\3ː\5'
        ])
        description=f'Liquid metathesis and vowel lengthening in medial {lengthening_accent_label}-accented syllables: /CVRC/ > /VRVːC/'
    else:
        patterns.extend([
            rf'([^{VOWELS}̃])ʲ?([o])([̀́̂̌]?)(ː)?([rl]ʲ)([^{VOWELS}̃])',
            rf'([^{VOWELS}̃])ʲ?([o])([̀́̂̌]?)(ː)?([rl])([^ʲ{VOWELS}̃])'
        ])
        repls.extend([
            r'\1\5a\3\4\6',
            r'\1\5a\3\4\6'
        ])
        description='Liquid metathesis in medial syllables: /CVRC/ > /VRVC/'
    word.multisub(patterns=patterns, repls=repls, description=description)

    # End of automatic palatalization before front vowels
    word.end_rule('West Slavic palatalization')

    # Yer + liquid > syllabic liquid
    word.sub(r'ʲ?[iu]̆([̂̌])([rlɫ])', r'\2̩\1', description='Yer + liquid > syllabic liquid')

    # Syllabification of /r, l/ between consonants, or after a consonant word finally
    word.set_rule(
        patterns=[r'([^aeɛiɨɪoɔũː̀́̂̌̆])([lɫr])(ʲ)?(?=$|[^ˈaeɛiɨɪoɔũːʲ̩̝])'],
        repls=[r'\1\2̩'],
        description='Syllabification of /r, l/'
    )

    # /ɡ/ > /ɣ/ > /ɦ/
    word.sub('ɡʲ?', 'ɣ', description='/ɡ/ > /ɣ/')
    word.sub('ɣ', 'ɦ', description='/ɣ/ > /ɦ/')
    
    # /sʧ, ʃʧ/ > /stʲ, ʃtʲ/
    # e.g. CZ <štěstí>, SK <šťastie>
    # uncertain whether it occurs together or separately in each
    if not word.in_region(Pannonia):
        word.sub(r'([sʃ]ʲ?)ʧʲ?', r'\1tʲ', description='/sʧ, ʃʧ/ > /stʲ, ʃtʲ/')

    # /sr/ > /str/
    word.sub(fr'sr(?=ʲ?ˈ?[{VOWELS}])', 'str', description='/sr/ > /str/')

    # Vowel denasalization # TODO, might occur separately in Czech and Slovak
    word.sub(r'æ([̂̌])?̃', r'æ\1', description='Vowel denasalization: /æ̃/ > /æ/')
    word.sub(f'o([̂̌])?̃ː?', r'u\1', description='Vowel denasalization: /õ/ > /u/')

    # All pitch accents shift to first syllable
    word.multisub(
        patterns=[
            rf"(^[^{VOWELS}]*[{VOWELS}])(.+)([̂̌])",
            r"([̂̌])̆"
        ],
        repls=[
            r"\1\3\2",
            r'̆\1', # fix diacritic ordering
        ],
        description='All pitch accents shift to first syllable'
    )


    return word


# def CzechVowelLength(form, n_syl, pos):
#     if len(pos) == 0:
#         print(f"Warning: No part of speech tag found for /{form}/. Skipping Czech vowel length rule.")
#         return form
#     else:
#         if len(pos) > 1:
#             print(f"Warning: >1 part of speech tag found for /{form}/ ({', '.join(pos)}). Using '{pos[0]}'")
#         pos = pos[0]

#     # oversimplification because it seems to be morphosyntactically conditioned, but may work
#     # at least nouns appear to require nominative singular with 1-2 syllables to be 2 morae
#     # if one syllable: vowel must be long
#     # if 2 syllables, both vowels must be short

#     new_form = form[:]
#     if n_syl == 1:
#         # Monosyllabic nouns should be bi- or trimoraic so the vowel must be long
#         # Unless the syllable is superheavy, i.e. the coda contains >1 consonant
#         nMorae = countMorae(form, codaMora=True)
#         # Lengthen non-final vowels in roots with fewer than 3 morae
#         if nMorae < 3:
#             new_form = re.sub(r'([oai])(?!ː|$)', r'\1ː', new_form)
#         # If the syllable is superheavy, also shorten any long vowels except /oː/
#         elif nMorae > 3:
#             new_form = re.sub('(?<!o)ː', '', new_form)


#     else:
#         # Split form into root and theme
#         match = re.search('(.*)([aeɛiɪoɔu]ː?[^aeɛiɪoɔuː]*)', form)
#         if match:
#             root, theme = match.groups()

#             long_themes = [
#                 (ADJECTIVE_TAG, 'iː') # <-ý> : ADJ; MASC, NOM, SG
#             ]
#             long_root_short_themes = [
#                 (NOUN_TAG, 'o'), # <-o> : NOUN; NEU, NOM, SG
#                 (NOUN_TAG, 'a') # <-a> : NOUN; FEM, NOM, SG + MASC/NEU, GEN, SG
#             ]
#             short_root_themes = [
#                 (NOUN_TAG, 'a') # <-a> : NOUN; FEM, NOM, SG + MASC/NEU, GEN, SG
#             ]
#             short_themes = [
#             ]

#             if n_syl == 2:
#                 # Disyllabic words with monosyllabic roots should be trimoraic
#                 # If the theme is one which is allowed to be long, shorten the root
#                 if (pos, theme) in long_themes:
#                     root = re.sub('(?<![ɛu])ː', '', root)
#                     root = re.sub('uː', 'ou̯', root)
#                 # If the theme is one which allows long root, lengthen (non-initial) /o/ in root
#                 elif (pos, theme) in long_root_short_themes:
#                     root = re.sub(r'(^[^ˈ]+.*)([o])', r'\1\2ː', root)

#                 # Else shorten the theme
#                 else:
#                     if (pos, theme) in short_themes:
#                         pass
#                     theme = re.sub('ː', '', theme)

#                 new_form = root + theme

#             else:
#                 #print(f'Warning: not yet implemented Czech vowel length rules for words with >2 syllables: {form}')
#                 # no relevant words found yet
#                 pass

#     return new_form


def toCzech(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Old Czech')

    # Syllabic /l̩/ > /lu/
    word.sub(rf'l̩([̂̌])(?![k]|n[{VOWELS}]|$)', r'lu\1', description='Syllabic /l̩/ > /lu/')

    # Czech vowel length conditioned by accentual paradigm and number of syllables
    word.count_syllables()
    # Old acute accent:
    # 1-2 syllables: long
    # >2 syllables: short
    if word.accent == ACUTE_ACCENT:
        if word.n_syl < 3:
            word.sub(
                '(?<!̩)̌(?!ː)',
                '̌ː',
                exception=['̆[̂̌]?ː', 'ː̆'],
                description='Old acute accent lengthened in mono- and disyllabic words'
            )
        else:
            word.sub('ː', '', description='Old acute accent shortened in words with >2 syllables')

    # Long neo-acute accent: All long
    # Trisyllabic words with long neo-acute: second syllable is also long
    if word.accent == NEOACUTE_ACCENT:
        if word.n_syl < 3:
            pass
            #word.sub(fr'(^[^{VOWELS}]*[{VOWELS}]̌?)ː?', r'\1ː', description='Vowels lengthened in neo-acute accented mono- and disyllabic words')
        else:
            word.sub(
                rf'(^[^{VOWELS}]*[{VOWELS}]̌ː[^{VOWELS}]+)([{VOWELS}])(?!ː)',
                r'\1\2ː',
                exception=['̆[̂̌]?ː', 'ː̆'],
                description='Second syllable of neo-acute accented trisyllabic words lengthened'
            )
            
    # Circumflex and short accented vowels shortened
    if word.accent in (CIRCUMFLEX_ACCENT, SHORT_ACCENT):
        word.sub(r'([̂̌])ː(?!$)', r'\1', description='Circumflex and short accented vowels shortened')

    # Loss of final /i/ on verbal infinitives with compensatory lengthening of preceding vowel
    if VERB_TAG in word.pos:
        word.sub(rf'([{VOWELS}])([̃̂̌]*)ː?([^{VOWELS}]*)(a?[tʦ]ʲ?)i$', r'\1\2ː\3\4', description='Loss of final /i/ on verbal infinitives with compensatory lengthening of preceding vowel')

    # Contraction of diphthongs with yers
    # /ĭj, ŭj/ > /ɨː/
    word.sub(r'[iu]̆([̂̌])*j[iu]̆', r'ɨ\1ː', description='Contraction of diphthongs with yers: /ĭj, ŭj/ > /ɨː/')
    # /ĭje/ > /eː/
    word.sub('ĭje', 'eː', description='Contraction of diphthongs with yers: /ĭje/ > /eː/')

    # Loss of weak yers /ĭ, ŭ/
    word.transform(yerLoss, type='WEAK', description='Loss of weak yers /ĭ, ŭ/ > ∅')

    # Strong yers /ĭ, ŭ/ > deleted
    # type='ALL' because weak yers were already lost
    word.transform(
        yerLoss,
        type='ALL',
        description='Strong yers /ĭ, ŭ/ deleted'
    )

    # Post-accentual length is lost
    word.sub(r'([̂̌].{2,})ː(?!$)', r'\1', description='Post-accentual length is lost')

    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

    # Pitch accent becomes stress accent
    word.sub(rf"((([{VOWELS}]̃?([{VOWELS}]̯)?)|.̩)ː?)[̂̌]", r"ˈ\1", description='Pitch accent becomes stress accent')
    # Stress fixed on first syllable
    word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')

    # Morphosyntactically determined vowel length (WIP)
    #word.count_syllables()
    #word.transform(CzechVowelLength, n_syl=word.n_syl, pos=word.pos, description='Czech vowel length conditioned by syllable structure and morphology')

    # /rʲ/ > /r̝/
    word.sub('rʲ', 'r̝', description='/rʲ/ > /r̝/')

    # Palatalization lost before non-palatalized consonants
    word.sub(rf'ʲ(?![cɟɲʎj]|.ʲ|$|ˈ?[{VOWELS}])', r'', description='Palatalization lost before non-palatalized consonants')
    # Palatalization lost after non-palatalized consonants
    word.sub(rf'([^cɟɲʎʃʒjʲ{VOWELS}̃ː].)ʲ(?!ˈ?[iæɛ])', r'\1', description='Palatalization lost after non-palatalized consonants')

    # /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/
    word.multisub(
        patterns=[
            'tʲ(?=ˈ?[æɛi]|$)',
            'dʲ(?=ˈ?[æɛi]|$)',
            'nʲ(?=ˈ?[æɛi]|$)'
        ],
        repls=['c', 'ɟ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/ before reflexes of <ě>, <ę>, <i>'
    )

    # /o/ lengthens to /oː/ before word-final voiced consonants, apart from nasals
    word.sub(rf'o(?=([{VOICED_CONSONANTS}]ʲ?)+$)', r'oː', description='/o/ lengthens to /oː/ before word-final voiced consonants')

    # /uː/ diphthongizes to /ou̯/
    word.sub('uː', 'ou̯', description='/uː/ diphthongizes to /ou̯/')
    # /oː/ diphthongizes to /ʊ̯o/
    word.sub('oː', 'ʊ̯o', description='/oː/ diphthongizes to /ʊ̯o/')

    # Final obstruent devoicing
    word.devoice_dict['r̝'] = 'r̝̊'
    word.set_rule(
        func=SlavicFinalObstruentDevoicing,
        phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ɦ', 'ʤ', 'r̝'],
        devoice_dict=word.devoice_dict,
        id='final obstruent devoicing',
        description='Final obstruent devoicing',
    )

    # Labial Cʲ > Cj~C
    word.multisub(
        patterns=['(?<=[pbfvm])ʲ(?=(ˈ?i)|$)', '(?<=[pbfvm])ʲ'],
        repls=['', 'j'],
        description='Labial Cʲ > Cj~C'
    )

    # /p/ > /f/ before /ʧ/
    word.sub('p(?=[ʧ])', 'f', description='/p/ > /f/ before /ʧ/')

    # Syllabification of /m/
    word.set_rule(
        patterns=[r'([^aeɛiɨɪoɔũː̀́̂̌])([m])(?=$|[^ˈaeɛiɨɪoɔũʲ̩̝ː])'],
        repls=[r'\1\2̩'],
        description='Syllabification of /m/'
    )

    # /ʣ/ merged with /z/
    word.sub('ʣ', 'z', description='/ʣ/ merged with /z/')

    # Voicing assimilation
    word.sub('(?<=[ptkfsʃx])r̝', 'r̝̊', description='Voicing assimilation')

    # Loss of palatalization elsewhere
    word.multisub(
        patterns=['ʲ', rf'([{CONSONANTS}])c'],
        repls=['', r'\1t'],
        exception=['ʃt'],
        description='Loss of palatalization elsewhere'
    )
    # /mʎ/ > /mɲ/
    word.sub('mʎ', 'mj', description='/mʎ/ > /mj/')
    # /ʎ/ merged with /l/
    word.sub('ʎ', 'l', description='/ʎ/ merged with /l/')
    # /mj/ > /mɲ/ before non-high(-mid) vowels
    # else /mj/ > /m/
    word.sub('mj(?!ˈ?[ie])', 'mɲ', description='/mj/ > /mɲ/ before non-high(-mid) vowels')
    word.sub('mj(?!ˈ)', 'm', description='/mj/ > /m/')
    # Final /a/ > /ɛ/ after palatal consonants
    word.sub('(?<=[ʎʃʒɲʦʲ])a$', 'ɛ', description='Final /a/ > /ɛ/ after palatal consonants')

    word.set_stage('Modern Czech')
    
    # /ʧs/ > /ʦ/
    word.sub('ʧs', 'ʦ')

    # Final /je/ > /iː/
    word.sub('je$', 'iː', description='Final /je/ > /iː/', uncertain=True)
    # /ɛː/ > /iː, ɛ/
    word.sub(r'jˈɛː', r'ˈiː', description='Reflex of yat /jɛː/ > /iː/ in stressed syllables')
    word.sub_syl(r'([ɲʎcɟ])ˈɛː?', r'\1ˈiː', syl_type='CLOSED', description='Reflex of yat /Jɛ/ > /iː/ in closed syllables')
    word.sub(r'jɛː', r'jɛ', description='Reflex of yat /(j)ɛː/ > /ɛ/ in unstressed syllables')
    word.sub('ɛː', 'ɛ', description='Reflex of yat /ɛː/ > /ɛ/')
    # /ʊ̯o/ > /uː/
    word.sub('ʊ̯o', 'uː', description='Monophthongization: /ʊ̯o/ > /uː/')

    # Short /i/ > /ɪ/
    word.sub('i(?!ː)', 'ɪ', description='Short /i/ > /ɪ/')

    # Fleeting vowel epenthesis to resolve illegal sequences
    word.add_illegal_sequence(
        pattern=r'([ʧʦ]|[^aeɛiɨoɔusʲːˈ̩]{2,})(ˈ)?([^aeɛiɨoɔusʲː])(̩)?([mnɲ])',
        repl=r'\1\2ɛ\3\5',
        immediate=False,
        description='Fleeting vowel epenthesis: CN# > CɛN#'
    )

    # Depalatalization of word-final obstruents
    # Nouns seem unaffected (presumably because the palatalization is retained in inflected forms?)
    if not word.is_pos(NOUN_TAG):
        word.sub('c$', 't', description='Depalatalization of word-final obstruents: /c/ > /t/')
        word.sub('ɟ$', 'd', description='Depalatalization of word-final obstruents: /ɟ/ > /d/')

    # /e, æ/ > /ɛ/
    word.sub('e|æ', 'ɛ', description='/e, æ/ > /ɛ/')

    return word

def toSlovak(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Slovak')

    # Final obstruent devoicing
    word.set_rule(func=SlavicFinalObstruentDevoicing, phones=['b', 'd', 'ɡ', 'z', 'ʒ', 'ɦ', 'ʤ'], devoice_dict=word.devoice_dict, id='final devoicing', description='Final obstruent devoicing')

    # Long pitch accents are shortened, except for neo-acute, where original length distinction is maintained
    if word.accent == NEOACUTE_ACCENT:
        #word.sub(rf'([{VOWELS}])̌(?!ː)', r'\1̌ː', description='Neo-acute accented vowels lengthened')
        pass  # length distinctions retained
    else:
        word.sub(r'([̂̌])ː(?!$)', r'\1', description='All long pitch accents except neo-acute are shortened')

    # Contraction of diphthongs with yers
    # /ĭj, ŭj/ > /ɨː/
    word.sub(r'[iu]̆([̂̌])*j[iu]̆', r'ɨ\1ː', description='Contraction of diphthongs with yers: /ĭj, ŭj/ > /ɨː/')

    # Loss of weak yers /ĭ, ŭ/
    word.transform(yerLoss, type='WEAK', description='Loss of weak yers /ĭ, ŭ/ > ∅')

    # Strong yers /ĭ, ŭ/ > deleted
    # type='ALL' because weak yers were already lost
    word.transform(
        yerLoss,
        type='ALL',
        description='Strong yers /ĭ, ŭ/ deleted'
    )

    # /ʧs/ > /ʧ/
    word.sub('ʧs', 'ʧ')

    # Palatalization lost before non-palatalized consonants
    word.sub(rf'ʲ(?![cɟɲʎ]|.ʲ|$|ˈ?[{VOWELS}])', r'', description='Palatalization lost before non-palatalized consonants')

    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

    # Post-accentual length is lost
    word.sub(r'([̂̌].{2,})ː(?!$)', r'\1', description='Post-accentual length is lost')

    # Loss of final /i/ on verbal infinitives with compensatory lengthening of preceding vowel
    # /i, ɨ, a/ do not lengthen
    vowels_to_lengthen = VOWELS.replace('ɨ', '').replace('i', '').replace('a', '')
    if VERB_TAG in word.pos:
        word.sub(rf'([{vowels_to_lengthen}])([̃̂̌]*)ː?([^{VOWELS}]*)(a?[tʦ]ʲ?)i$', r'\1\2ː\3\4', description='Loss of final /i/ on verbal infinitives with compensatory lengthening of preceding vowel')
        word.sub(r'([tʦ]ʲ?)i$', r'\1', description='Loss of final /i/ on verbal infinitives without compensatory lengthening')

    # Pitch accent becomes stress accent
    word.sub(rf"((([{VOWELS}]̃?([{VOWELS}]̯)?)|.̩)ː?)[̂̌]", r"ˈ\1", description='Pitch accent becomes stress accent')
    # Stress fixed on first syllable
    if not word.in_region(Pannonia):
        word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')

        # /o/ lengthens to /oː/ before word-final voiced consonants, apart from nasals
        word.sub(rf'o(?=([{VOICED_CONSONANTS}][̥̊]?)+$)', r'oː', description='/o/ lengthens to /oː/ before word-final voiced consonants')

        # /oː/ diphthongizes to /ʊ̯o/
        word.sub(r'(ˈ)?oː', r'ʊ̯\1o', description='/oː/ diphthongizes to /ʊ̯o/')

        # Lenition of certain stops/affricates before another stop
        # /p/ > /f~v/
        # /ʧ/ > /ʃ/
        # /k/ > /x/ ?
        word.multisub(
            patterns=['p(?=[tkcɟʧdɡ])', 'b(?=[tkcɟʧdɡ])', 'ʧ(?=[pbtkcɟdɡ])', '[kɡ](?=[pbtkcɟʧdɡ])'],
            repls=['f', 'v', 'ʃ', 'x'],
            description='Lenition of certain stops/affricates before another stop'
        )

    # /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/
    word.multisub(
        patterns=['tʲ', 'dʲ', 'nʲ'],
        repls=['c', 'ɟ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, dʲ, nʲ/ > /c, ɟ, ɲ/'
    )

    # Make fleeting vowel epenthesis to resolve illegal sequences stricter
    word.modify_rule(
        id='fleeting vowel epenthesis',
        add_patterns=[r's(ʲ?)([mnɲ]ʲ?)(?=$)', r'([st])([kr])̩?$'],
        add_repls=[r's\1e\2', r'\1o\2'],
        immediate=True)

    # /ɛː/ > /ɪ̯ɛ, ɛ/
    word.multisub(
        patterns=[r'([cɟɲ])(ˈ?)ɛː', r'([cɟɲ])(ˈ?)ɛ', r'ˈɛː', r'ɛ'],
        repls=[r'\1ɪ̯\2ɛ', r'\1\2ɛ', r'ɪ̯ˈɛ', r'ɛ'],
        n_syl=1, op='>',
        description='Reflex of yat /jɛ(ː)/ > /ɛ/~/ɪ̯ɛ/'
    )

    # Rhythmic rule: shorten syllable when the preceding syllable is also long
    word.set_rule(func=SlovakRhythmicRule, description='Rhythmic rule: shortening of the second of two consecutive long syllables')

    # /lʲ/ > /ʎ/ word finally and before /æ, ɛ, e/
    word.sub('lʲ(?=$|ˈ?[æɛeiɪ])', 'ʎ', description='/lʲ/ > /ʎ/ word finally and before front vowels')

    # Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')

    # /l/ > /ɫ/
    word.sub('l', 'ɫ', description='/l/ darkening')
    
    # /n/ > /ŋ/ before velars
    word.sub('n(?=[kɡx])', 'ŋ', description='/n/ > /ŋ/ before velars')

    # /v/ > /ʋ/
    # /v/ is realized as a voiced fricative [v] only in onset position before voiced obstruents
    # else [ʋ]
    word.sub(r'v(?!(ˈ?r̩?)?[bdɟɡzʒɦmnɲ])', 'ʋ', description='/v/ > /ʋ/')


    # Long stressed /æː/ > /ɪ̯a/
    word.sub('ˈæː', 'ɪ̯ˈa', description='Long stressed /æː/ > /ɪ̯a/')

    # /æ/ merged with /a/ except after labials
    word.sub(r'(?<![ˈmpbvʋ])(ˈ)?æ', r'\1a', description='/æ/ merged with /a/ except after labials')

    # /e, o/ > /ɛ, ɔ/
    word.sub('e', 'ɛ', description='/e/ > /ɛ/')
    word.sub('o', 'ɔ', description='/o/ > /ɔ/')

    return word


def toPannonianRusyn(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Pannonian Rusyn")
    
    # Loss of vowel length distinctions
    word.sub('ː', '', description='Loss of vowel length distinctions')
    
    # Loanwords from Old Ruthenian / Carpathian Rusyn
    from datasets.BaltoSlavic.transforms.EastSlavic import CarpathianRusyn
    word = word.loan_from(
        etyma=[
            'ézʲerɑ', # LAKE
            'wilkɑ́s', # WOLF
            'ʒĭ̌ltŭjĭ', # YELLOW
        ],
        source=CarpathianRusyn,
        patterns=['v', '[ɪɤ]j$'],
        repls=['ʋ', 'i'],
        description='Borrowed from Carpathian Rusyn'
    )

    # Stress fixed on penultimate syllable
    word.transform(shiftStress, n_syl=-2, description='Stress fixed on penultimate syllable')

    # /c, ɟ/ merged with /ʦ, ʣ/
    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['ʦ', 'ʣ'],
        description='/c, ɟ/ merged with /ʦ, ʣ/'
    )

    # /ʧ/ > /ʃ/ before plosives
    word.sub(r'ʧ(?=[pbtkcɟdɡ])', 'ʃ', description='/ʧ/ > /ʃ/ before plosives')
    
    # Syllabic /ɫ̩/ > /ɫu/
    word.sub(r'(ˈ)?ɫ̩', r'ɫ\1u', description='Syllabic /ɫ̩/ > /ɫu/')
    # Syllabic /r̩/ > /rɛ~ɛr/
    word.multisub(
        patterns=[r'([kɡx])(ˈ)?r̩', r'(ˈ)?r̩'],
        repls=[r'\1r\2ɛ', r'\1ɛr'],
        description='Syllabic /r̩/ > /rɛ~ɛr/'
    )
    word.sub(r'(ˈ)?r̩', r'r\1ɛ', description='Syllabic /r̩/ > /rɛ/')
    
    # /ɪ̯ɛ/ > /i/
    word.sub(r'ɪ̯(ˈ)?ɛ', r'\1i', description='/ɪ̯ɛ/ > /i/')
    
    # /ʋ/ > /w/ in syllable coda
    word.sub_syl('ʋ$', 'w', description='/ʋ/ > /w/ in syllable coda')
    
    # /æ/ merged with /ɛ/
    word.sub('æ', 'ɛ', description='/æ/ merged with /ɛ/')
    
    return word


def toProtoLechiticSorbian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Proto-Lechitic-Sorbian")

    # Liquid metathesis in medial syllables: /CVRC/ > /VRVC/
    liquid_metathesis_patterns = [
        rf'([^{VOWELS}̃])ʲ?([oɔ][̀́̂̌]?ː?)([rl]ʲ)([^{VOWELS}̃])',
        rf'([^{VOWELS}̃])ʲ?([oɔ][̀́̂̌]?ː?)([rl])([^ʲ{VOWELS}̃])',
    ]
    liquid_metathesis_repls = [
        r'\1\3\2\4',
        r'\1\3\2\4',
    ]
    if word.in_region(Pomerania):
        # # Kashubian and other Pomeranian varieties: *CalC and *CelC > ClŭC
        # word.sub(rf'([^{VOWELS}̃])ʲ?([eɛa])([̀́̂̌]?)ː?lʲ?([^ʲ{VOWELS}̃])', r'\1lŭ\3\4',
        #          description='Pomeranian liquid metathesis: CalC, CelC > ClŭC')
        # # and CarC, Corc > CŭrC
        # word.sub(rf'([^{VOWELS}̃])ʲ?a([̀́̂̌]?)ː?rʲ?([^ʲ{VOWELS}̃])', r'\1ŭ\2r\3', description='Pomeranian: CarC > CŭrC')
        pass
    liquid_metathesis_patterns.extend([
        rf'([^{VOWELS}̃])ʲ?([eɛa])([̀́̂̌]?)ː?([rl]ʲ)([^{VOWELS}̃])',
        rf'([^{VOWELS}̃])ʲ?([eɛa])([̀́̂̌]?)ː?([rl])([^ʲ{VOWELS}̃])',
    ])
    liquid_metathesis_repls.extend([
        r'\1\4\2ː\3\5',
        r'\1\4\2ː\3\5',
    ])
    word.multisub(
        patterns=liquid_metathesis_patterns,
        repls=liquid_metathesis_repls,
        description='Liquid metathesis in medial syllables: /CVRC/ > /VRVC/'
    )

    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation,
        immediate=False,
        exception=[
            r'[pbtdkɡ]ʲ[rvw]ʲ',
            r'[pbm]ʲ[^aæɑɐeɛəiɨɪoɔuʊʉjˈ]',
            r'[ɦxwŋʂʐ]ʲ',
            r'[td]ʲ[kɡ]',
            r'ʲvʲ' if word.in_region(Sorbia) else '',
            r'([pbtdkɡ])ʲ([rʀl])',
            r'[ʂʐ]ʲ',
        ], #'rʲ[tdʦʣ]'
        id='regressive palatalization assimilation',
        description='Regressive palatalization assimilation'
    )

    # End of automatic palatalization before front vowels
    word.end_rule('West Slavic palatalization')

    # Loss of final /i/ on verbal infinitives with compensatory lengthening of preceding vowel
    # /i, ɨ, a/ do not lengthen (same as Slovak, unlike Czech)
    vowels_to_lengthen = VOWELS.replace('ɨ', '').replace('i', '').replace('a', '')
    if VERB_TAG in word.pos:
        word.sub(rf'([{vowels_to_lengthen}])([̃̂̌]*)ː?([^{VOWELS}]*)(a?[tʦ]ʲ?)i$', r'\1\2ː\3\4', description='Loss of final /i/ on verbal infinitives with compensatory lengthening of preceding vowel')
        word.sub(r'([tʦ]ʲ?)i$', r'\1', description='Loss of final /i/ on verbal infinitives without compensatory lengthening')

    return word


def toSorbian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Sorbian')

    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /ɨː/
    word.multisub(
        patterns=[r'ĭ([̂̌])*j([iu]̆)?$', r'ŭ([̂̌])*j([iu]̆)?$'],
        repls=[r'i\1ː', r'ɨ\1ː'],
        description='Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː, ɨː/'
    )

    # Initial <jь> > /∅/ before a consonant
    word.sub(rf'^jĭ[̂̌]?(?=[{CONSONANTS}])', r'', description='Initial <jь> > /∅/ before a consonant')

    # Loss of weak yers /ĭ, ŭ/
    word.transform(
        yerLoss,
        type='WEAK',
        description='Loss of weak yers /ĭ, ŭ/ > ∅'
    )
    word.end_rule(id='regressive voicing assimilation')

    # /ʧs/ > /ʦ/
    word.sub('ʧs', 'ʦ')

    # Pitch accent becomes stress accent
    word.sub(r'(.)([̃̆])?[́̀̂̌](̃)?', r'ˈ\1\2\3', description='Pitch accent becomes stress accent')
    
    # Stress fixed on first syllable
    word.transform(shiftStress, n_syl=0, description='Stress fixed on first syllable')

    # /v/ > /w/
    word.sub('v', 'w')

    # /w/ epenthesis word initially before stressed /o, u/
    word.sub('^(?=ˈ[ouy])', 'w', description='/w/ epenthesis word initially before stressed /o, u/')

    # Vowel denasalization
    word.sub('æ̃', 'ɛ', description='Vowel denasalization: /æ̃/ > /ɛ/')
    word.sub('õː?', 'u', description='Vowel denasalization: /õ/ > /u/')
    
    # Long /ɛː/ > /i̯e/
    word.sub('ɛː', 'i̯e', description='Long /ɛː/ > /i̯e/')

    # Strong yers /ĭ, ŭ/ > /e, ∅/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='', strong_front='e', type='ALL', description='Strong yers /ĭ, ŭ/ > /e, ∅/')

    # /e/ > /ɛ/
    word.sub(r'(?<!i̯)e', 'ɛ', description='/e/ > /ɛ/')
    # /i̯e/ > /e/
    word.sub('i̯e', 'e')

    # Syllabic /l̩/ > /ɔw, wu/
    word.multisub(
        patterns=["ˈl̩", "l̩"],
        repls=["ˈɔw", "wu"],
        description='Syllabic /l̩/ > /ɔw, wu/'
    )

    # Short /o/ > /ɔ/
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')

    # /ʦ, ʣ/ harden
    word.multisub(
        patterns=['ʦʲ', 'ʣʲ', r'([ʦʣ]ˈ?)i'],
        repls=['ʦ', 'ʣ', r'\1ɨ'],
        description='/ʦ, ʣ/ harden'
    )

    # /ʣ/ merged with /z/
    word.sub('ʣ', 'z', description='/ʣ/ merged with /z/')

    # Final obstruent devoicing
    word.set_rule(func=SlavicFinalObstruentDevoicing, phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ɦ', 'ʣ', 'ʤ', 'ʥ'], devoice_dict=word.devoice_dict, id='final devoicing', description='Final obstruent devoicing')

    # Non-palatalized /l/ > /ɫ/ > /w/
    word.sub('l(?!ʲ)', 'w', description='Non-palatalized /l/ > /ɫ/ > /w/')

    # /sʲ, zʲ/ merged with /s, z/
    word.modify_rule(id='regressive palatalization assimilation', add_exceptions=['[sz]ʲ'])
    word.multisub(
        patterns=['sʲj?', 'zʲj?',],
        repls=['s', 'z'],
        description='/sʲ, zʲ/ merged with /s, z/'
    )

    # /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/
    word.multisub(
        patterns=['tʲj?', 'dʲj?', 'nʲj?'],
        repls=['ʨ', 'ʥ', 'ɲ'],
        description='Palatal assibilation: /tʲ, dʲ, nʲ/ > /ʨ, ʥ, ɲ/'
    )

    # Loss of palatalization except before /i, e, j/
    word.sub('ʲ(?!ˈ?[iɪeɛæj])', '', description='Loss of palatalization except before front vowels')

    # /rʲ/ > /r̝̊/ after voiceless obstruents
    word.multisub(
        patterns=[
            r'(?<=[ptkf])rʲ',
            #r'(?<=[bdɡɦ])rʲ'
        ],
        repls=[
            'r̝̊',
            #'r̝'
        ],
        description='/rʲ/ > /r̝̊/ after voiceless obstruents'
    )

    # Velars /k, ɡ/ become palatalized before /i~ɨ/, causes /ɨ/ > /i/
    word.sub(r'([kɡ])(ˈ)?[iɨ]', r'\1ʲ\2i', description='Velars become palatalized before /i~ɨ/, causes /ɨ/ > /i/')

    # Loss of vowel length distinctions
    word.sub('ː', '', description='Loss of vowel length distinctions')
    
    # /e, o/ merge with /ɛ, ɔ/ in unstressed syllables
    word.multisub(
        patterns=['(?<!ˈ)e', '(?<!ˈ)o'],
        repls=['ɛ', 'ɔ'],
        description='/e, o/ merge with /ɛ, ɔ/ in unstressed syllables'
    )
    return word

def toUpperSorbian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Upper Sorbian')

    # /ɨ/ > /ɪ/
    word.sub('ɨ', 'ɪ')

    # Palatalized /lʲ, ʎ/ > /l/
    word.sub('lʲ|ʎ', 'l', description='Palatalized /lʲ/ > /l/')
    
    # /r̝̊/ > /ʃ/
    word.sub('r̝̊', 'ʃ')

    # /ʃʧ/ > /ʃʨ/
    word.sub('ʃʧ', 'ʃʨ')

    # /ɡ/ > /ɦ/
    # devoiced [ɡ̊] > /x/
    word.multisub(
        patterns=['ɡ̊ʲ?', 'ɡʲ?'],
        repls=['x', 'ɦ'],
        description='/ɡ/ > /ɦ/'
    )

    # /ɲ/ depalatalizes to /jn/ in word-final position
    word.sub('ɲ$', 'jn', description='/ɲ/ depalatalizes to /jn/ in word-final position')

    # /r/ > /ʀ/
    word.sub('r', 'ʀ')

    return word

def toLowerSorbian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Lower Sorbian')

    # Ablaut of vowels before hard (non-palatalized) alveolar consonants: e > o
    #word.sub(r'e(ː?[tdszʦrln])(?!ʲ)', r'a\1', description='Ablaut of vowels before hard (non-palatalized) alveolar consonants: ě > a')
    word.sub(r'ˈɛ(ː?[tdszʦrln])(?!ʲ)', r'ˈa\1', description='Ablaut of stressed vowels before hard (non-palatalized) alveolar consonants: e > a')

    # Palatalized /lʲ, ʎ/ > /l/
    word.sub('lʲ|ʎ', 'l', description='Palatalized /lʲ/ > /l/')
    
    # /r̝/ > /ɕ/
    word.sub('r̝̊', 'ɕ')

    # /o/ merged with /ɔ/
    word.sub('o', 'ɔ', description='/o/ merged with /ɔ/')

    # Loss of initial /w/ before rounded vowels
    word.sub(r'^w(?=ˈ?[oɔu])', '', description='Loss of initial /w/ before rounded vowels')
    # /w/ lost in onset before another consonant
    word.sub_syl(f'^w(?=[{CONSONANTS}])', '', description='/w/ lost in onset before another consonant')

    # /ʨ, ʥ/ merged with /ɕ, ʑ/
    word.multisub(
        patterns=['ʨ', 'ʥ'],
        repls=['ɕ', 'ʑ'],
        exception=['ɕɕ', 'ʑʑ'],
        description='/ʨ, ʥ/ merged with /ɕ, ʑ/'
    )
    
    # /ʃʧ/ > /ɕʨ/
    word.sub('ʃʧ', 'ɕʨ')
    
    # /ʧ/ > /ʦ/
    word.sub('ʧ', 'ʦ')

    # /ʧ, ʃ, ʒ/ > /ʈ͡ʂ, ʂ, ʐ/
    word.multisub(
        patterns=['ʧ', 'ʃ', 'ʒ'],
        repls=['ʈ͡ʂ', 'ʂ', 'ʐ'],
        description='/ʧ, ʃ, ʒ/ > /ʈ͡ʂ, ʂ, ʐ/'
    )
    
    # /i/ > /ɨ/ after hard consonants
    word.sub(r'((ʈ͡ʂ|[ʂʐʦ])ˈ?)i', r'\1ɨ', description='/i/ > /ɨ/ after hard consonants')
    # /e/ > /ɛ/ after hard consonants
    word.sub(r'((ʈ͡ʂ|[ʂʐʦ])ˈ?)e', r'\1ɛ', description='/e/ > /ɛ/ after hard consonants')

    return word


@loanword_source
def toLechitic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Proto-Lechitic')

    # Vowel length distinctions lost except in neo-acute accented words
    # Post-accentual lengths retained only in neo-acute accented words
    if word.accent != NEOACUTE_ACCENT and not word.is_pos(VERB_TAG):
        word.sub(r'ː', r'', description='Vowel length distinctions lost except in neo-acute accented words')
        #word.sub(r'([̂̌].{2,})ː', r'\1', description='Post-accentual length distinctions are lost except in neo-acute accented words')
    else:
        # Pre-accentual lengths retained only in pretonic syllable in disyllabic words
        word.sub(fr'ː([^{VOWELS}̩]*([{VOWELS}]|[rɫl]̩)[^{VOWELS}̩]*){2,}([̂̌])', r'\1\2', description='Pre-accentual lengths shortened except in pretonic syllable')

    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /ɨː/
    word.multisub(
        patterns=[r'ĭ([̂̌])*j([iu]̆)?$', r'ŭ([̂̌])*j([iu]̆)?$'],
        repls=[r'i\1ː', r'ɨ\1ː'],
        description='Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː, ɨː/'
    )

    # Fleeting vowel also inserted betweeen plosive + obstruent + /r/
    word.modify_rule(
        id='fleeting vowel epenthesis',
        add_patterns=[rf"([{PLOSIVES}][{OBSTRUENTS}])r̩?"],
        add_repls=[r'\1ɛr'],
        immediate=True,
    )

    # Labial and velar plosives become palatalized before /i/
    # Lechitic only (unlike BE/RU): also labial plosives, and not /x/
    # Affects adjectives with <-y> /ɨ/ due to influence of adverb form in <-ie>
    word.modify_rule(id='regressive palatalization assimilation', add_exceptions=[r'[ʃʒ]ʲ'])
    word.set_rule(
        patterns=[r'([kɡpb])(ˈ)?([ie])', rf'(i[̆̂̌]*)([kɡpb])(?![ʲ{CONSONANTS}])', r'([kɡpb]ʲˈ?)ɨ'],
        repls=[r'\1ʲ\2\3', r'\1\2ʲ', r'\1i'],
        id='velar and labial palatalization',
        description='Velar and labial plosives become palatalized adjacent to front vowels'
    )
    if word.is_pos(ADJECTIVE_TAG):
        word.sub(r'(?<=[kɡpb])(ˈ)?ɨ(ː)?$', r'ʲ\1i\2',
                 description='Labial and velar consonants palatalize before adjectival <-y> suffix due to influence of adverb form in <-ie> with palatalized consonant'
        )

    # Yers in sonorant diphthongs > /ə, ɐ/
    word.multisub(
        patterns=[r'ʲ?ĭ([̂̌]?[rl])', r'ŭ([̂̌]?[rl])'],
        repls=[r'ə\1', r'ɐ\1'],
        description='Yers in sonorant diphthongs > /ə, ɐ/'
    )

    # Initial <jь> > /i/
    word.sub(rf'^jĭ', r'i', description='Initial <jь> > /i/')

    # Pitch accent becomes stress accent
    word.sub(
        rf"(^[^{VOWELS}])*([{VOWELS}rl][̩̆̃]?)[̂̌]",
        r"\1ˈ\2",
        description='Pitch accent becomes stress accent'
    )
    # Unaccented words acquire penultimate stress
    if "ˈ" not in word.form:
        word.transform(shiftStress, n_syl=-2, description='Unaccented words acquire stress on penultimate syllable')

    # Final obstruent devoicing
    word.set_rule(
        func=SlavicFinalObstruentDevoicing,
        phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ', 'ʐ', 'ɦ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing',
    )

    # Non-palatalized /l/ darkens
    word.sub('l(?!ʲ)', 'ɫ', description='Non-palatalized /l/ darkens')
    # /ʎ/ merged with /lʲ/
    word.sub('mʎ', 'mʲ', description='/mʎ/ > /mʲ/')
    word.sub('ʎ', 'lʲ', description='/ʎ/ merged with /lʲ/')

    # /v/ epenthesis before initial /õ/
    word.sub(r'^(ˈ?)õ', r'v\1õ', description='/v/ epenthesis before initial /õ/')

    # Borrowings into Ruthenian
    word.loan_into(
        etyma=[
            "kvɛːtŭ̂kɑ",  # FLOWER
        ],
        target_lects=['Ruthenian']
    )

    # Ablaut of vowels before hard (non-palatalized) coronal consonants: /e, ě, æ̃, ə/ > /o, a, ɑ̃, ɐ/
    # triggered by /l/ only when followed by /ɨ, o/
    # NB: occurs before strong yers shift
    ablaut_context = rf"(ː?([tdszʦrnɫ](?!ʲ)))"
    word.multisub(
        patterns=[
            rf'ɛ{ablaut_context}',
            rf'æ̃{ablaut_context}',
            rf'e{ablaut_context}',
            rf'ə{ablaut_context}',
        ],
        repls=[r'a\1', r'ɑ̃\1', r'o\1', r'ɐ\1'],
        exception=['ɐɫŭ$'], # ablaut of yer from sonorant diphthon seemingly doesn't undergo ablaut before /ɫ/ followed by yer
        description='Ablaut of vowels before hard coronal consonants: /e, ě, æ̃, ə/ > /o, a, ɑ̃, ɐ/'
    )

    # Loss of weak yers /ĭ, ŭ/
    # Compensatory lengthening before voiced consonants
    word.transform(
        yerLoss,
        type='WEAK',
        compensatory_lengthening=True,
        compensatory_lengthening_exceptions=[
            rf'ː([rl]ʲ?)?[{VOICELESS_CONSONANTS}]', # no compensatory lengthening before voiceless consonants
            '[ɐə]ː', # no compensatory lengthening of /ə, ɐ/ from sonorant diphthongs with yers
            rf'ː.*[{VOWELS}](?!̆)', # no compensatory lengthening of pre-final syllables
            r'[iu]̆ː', # preceding yers do not lengthen
        ],
        description='Loss of weak yers /ĭ, ŭ/ > ∅'
    )
    word.end_rule(id='regressive voicing assimilation')

    # Strong yers /ĭ, ŭ/ > /e/
    # Though both result in /e/, front yer palatalizes preceding consonant while back yer does not
    word.transform(TransformYers, strong_back='e', strong_front='e', description='Strong yers /ĭ, ŭ/ > /e/')

    # Schwa from yer-sonorant diphthongs vocalizes (and metathesizes, depending on context) 
    word.sub(r'([pbvfm]ˈ?)ə[ɫl]ʲ?', r'\1oɫ', description='Pəɫ > Poɫ')
    word.sub(r'([pbvfm]ˈ?)ɐ[ɫl]ʲ?', r'\1ɛɫ', description='Pɐɫ > Pɛɫ')
    word.sub(r'([tdʦʣszʃʒ])(ˈ?)ə[ɫl]ʲ?', r'\1ɫ\2uː', description='Təɫ > Tɫuː')
    word.sub(r'([tdʦʣsz])(ˈ?)ɐ[ɫl]ʲ?', r'\1ɫ\2oː', description='Tɐɫ > Tɫoː')
    word.sub(r'([ʃʒ])(ˈ?)ɐ[ɫl]ʲ?', r'\1\2oːɫ', description='/ʃɐɫ, ʒɐɫ/ > /ʃoːɫ, ʒoːɫ/')
    word.sub(r'([kɡx]ˈ?)ə[ɫl]ʲ?', r'\1eɫ', description='Kəɫ > Keɫ')
    # /ɐ/ > /a/
    # lengthened if stressed
    word.multisub(
        patterns=['ˈɐ', 'ɐ'],
        repls=['ˈaː', 'a'],
        description='/ɐ/ > /a, aː/'
    )
    # /ə/ > /e/ (with palatalization of non-coronals)
    word.multisub(
        patterns=[r'([^tdʦʣsznˈʲ])(ˈ?)ə', 'ə'],
        repls=[r'\1ʲ\2e', 'e'],
        description='/ə/ > /e/'
    )
    word.end_rule(id='velar and labial palatalization')

    # /sʧ/ > /ʃʧ/
    word.sub('sʧ', 'ʃʧ')

    # /rʲ/ > /r/ before consonants
    word.modify_rule(id='regressive palatalization assimilation', add_exceptions=[f'rʲ(?=[{CONSONANTS}])'])
    word.sub_syl(f'rʲ(?=[{CONSONANTS}])', 'r', syl_type='CLOSED', description='/rʲ/ > /r/ in closed syllables before consonants')
    # /rʲ/ > /r̝ʲ/ elsewhere
    word.sub('r̩?ʲ', 'r̝ʲ', description='/rʲ/ > /r̝ʲ/')

    # Voicing assimilation
    word.modify_rule(id='regressive palatalization assimilation', add_exceptions=[f'[kt]ʲfʲ'])
    word.set_rule(
        patterns=[
            r'([ptkf]ʲ?)ʐ(?!̊)',
            r'([ptkfsʃx]ʲ?)v(ʲ?)'
        ], 
        repls=[
            r'\1ʐ̊',
            r'\1f\2',
        ],
        description='Voicing assimilation'
    )

    return word

def toOldPolish(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Old Polish')

    # Palatalization strengthening of coronals: /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/
    word.multisub(
        patterns=['tʲj?', 'dʲj?', 'sʲj?', 'zʲj?', 'nʲj?'],
        repls=['ʨ', 'ʥ', 'ɕ', 'ʑ', 'ɲ'],
        exception=[
            r'sʲ?ʐ',
        ],
        description='Palatalization strengthening of coronals: /tʲ, dʲ, sʲ, zʲ, nʲ/ > /ʨ, ʥ, ɕ, ʑ, ɲ/'
    )

    # Long vowels shortened before tautosyllabic nasals
    word.sub_syl('ː(?=[mnɲŋ])', '', syl_type='CLOSED', description='Long vowels shortened before tautosyllabic nasals')

    # /e, o/ > /ɛ, ɔ/
    word.sub('(?!i̯)e(?!̃)', 'ɛ', description='/e/ > /ɛ/')
    word.sub('o(?!̃)', 'ɔ', description='/o/ > /ɔ/')

    # /i̯e/ monophthongized to "slanted" /e/ <é>
    word.sub(r'i̯(ˈ)?e', r'\1e', description='/i̯e/ monophthongized to "slanted" /e/ <é>')

    # /õ/ lowers to /ɑ̃ː/
    word.sub('õ', 'ɑ̃', description='/õ/ lowers to /ɑ̃/')
    # /æ̃ː/ (> long *ę) shortens
    #word.sub('æ̃ː', 'æ̃', description='/æ̃ː/ (> long *ę) shortens')

    return word


def toMiddlePolish(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Late Old Polish')

    # Long high vowels shortened
    word.sub(r'([iɨu])ː', r'\1', description='Long high vowels shortened')

    # Nasal vowels /ɑ̃/ and /æ̃/ merge in quality to /ã/
    word.sub('[ɑæ]̃', 'ã', description='Nasal vowels /ɑ̃/ and /æ̃/ merge in quality to /ã/')

    # Certain long vowels raise before being shortened
    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː', description='Long /ɔː/ > /oː/')
    # /aː/ > /ɑ/ or /ɒ/, originally written á or å, but eventually merged back to short /a/ by the 18th century
    word.sub('aː', 'ɒ', description='Long /aː/ shortens and rounds to /ɒ/')
    # /ɛː/ > /e/ > /i/ or /ɨ/, written as é in the 19th century, but eventually it merged with short /ɛ/
    word.sub('ɛː', 'e', description='Long /ɛː/ shortens and closes to /e/')

    word.set_stage("Middle Polish")

    # /ʦ, ʣ/ harden
    word.multisub(
        patterns=['ʦʲ', 'ʣʲ', r'([ʦʣ]ˈ?)i'],
        repls=['ʦ', 'ʣ', r'\1ɨ'],
        description='/ʦ, ʣ/ harden'
    )

    # /lʲ/ > /l/
    word.sub('lʲ', 'l', description='/lʲ/ merged with /l/')

    # Stress fixed on penultimate syllable
    word.transform(shiftStress, n_syl=-2, description='Stress fixed on penultimate syllable')

    # /ʧs/ > /ʦ/
    word.sub('ʧs', 'ʦ')

    # /ɫ/ > /w/
    word.sub('ɫ̩?', 'w', description='/ɫ/ > /w/')

    # /r̝ʲ/ > /ʒ/
    word.sub('(?<![szʃʒɕʑ])r̝ʲ', 'ʒ', description='/r̝ʲ/ > /ʒ/')
    # /r̝ʲ/ > /r/ following sibilants
    word.sub('r̝ʲ', 'r', description='/r̝ʲ/ > /r/ following sibilants')
    # /xʒ/ > /ɡʒ/
    word.sub('xʒ', 'ɡʒ')

    # Make fleeting vowel epenthesis stricter
    word.modify_rule(
        id='fleeting vowel epenthesis',
        add_patterns=[r'([sɕ])(ʲ?)([mnɲ]ʲ?)(?=$)'],
        add_repls=[r'\1\2ɛ\3'],
        immediate=True)

    # Labial Cʲ > Cj
    word.multisub(
        patterns=['ʑvʲ', '(?<=[pbfvm])ʲ(?!$|ˈ?i)', '(?<=[pbfvm])ʲ'],
        repls=['zvʲ', 'j', ''],
        description='Labial Cʲ > Cj~C'
    )
    # /ʧ, ʃ, ʒ/ harden to /ʈ͡ʂ, ʂ, ʐ/
    word.multisub(
        patterns=['ʧʲ?', 'ʃʲ?', 'ʒʲ?', r'([ʂʐ]̊?ˈ?)i'],
        repls=['ʈ͡ʂ', 'ʂ', 'ʐ', r'\1ɨ'],
        description='/ʧ, ʃ, ʒ/ harden to /ʈ͡ʂ, ʂ, ʐ/'
    )
    word.add_illegal_sequence('ɕʈ͡ʂ', 'ʂʈ͡ʂ', description='Regressive palatalization assimilation')

    # Loss of palatalization elsewhere # except after velar stops
    word.multisub(
        patterns=['ʲ(?=ˈ?i|[^ˈaɑɐeɛəiɪoɔuʊ]|$)', 'rʲ', 'ʲ'],
        repls=['', 'r', 'j'],
        description='Loss of palatalization elsewhere'
    )

    # Nasal vowel added (since Middle Polish) due to the preceding /m-/
    word.add_irregularity(
        etyma=['meɟǐ'],
        patterns=['ɛ'],
        repls=['ɛ̃'],
        description='Nasal vowel added due to the preceding /m-/'
    )
    # /j/ added in nominative due to analogy with oblique stem which had <oćc-> > <ojc>
    word.add_irregularity(
        etyma=['ɑtikus'],
        patterns=['^ˈɔ'],
        repls=['ˈɔj'],
        description='/j/ added in nominative due to analogy with oblique stem'
    )

    return word

def toModernPolish(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Modern Polish')

    # /oː/ > /uː/
    word.sub('oː', 'uː')

    # Long /ãː/ > /ɔ̃ː/
    word.sub('ãː', 'ɔ̃ː', description='Long /ãː/ > /ɔ̃ː/')
    # Short /ã/ > /ɛ̃/
    word.sub('ã(?!ː)', 'ɛ̃', description='Short /ã/ > /ɛ̃/')

    # /ɒ/ merged with /a/
    word.sub('ɒ', 'a', description='/ɒ/ merged with /a/')
    # /e/ merged with /ɛ/
    word.sub('e', 'ɛ', description='/e/ merged with /ɛ/')

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length distinctions')

    # Ṽ(C) > /VNC, Vw̃(C)/
    word.sub('̃(?=[pbfv])', 'm', description='ṼC > VNC')
    word.sub('̃(?=[tdʈʦʣ])', 'n', description='ṼC > VNC')
    word.sub('̃(?=[ɕʑ]?[ʨʥ])', 'ɲ', description='ṼC > VNC')
    word.sub('̃(?=[kɡx])', 'ŋ', description='ṼC > VNC')
    word.sub('̃', 'w̃', description='Nasal diphthongization: Ṽ > Vw̃')

    return word


def toSilesian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Silesian')

    # /ɒ/ > /ɔ/
    # NB: some dialects have /ɔu̯/ or /au̯/ instead
    word.sub('ɒ', 'ɔ', description='/ɒ/ > /ɔ/')
    # /e/ merged with /ɛ/
    word.sub('e', 'ɛ', description='/e/ merged with /ɛ/')
    
    # Long /ãː/ > /õː/
    word.sub('ãː', 'õː', description='Long /ãː/ > /õː/')
    # Short /ã/ > /ɛ̃/, except word-finally
    word.sub('ã(?!$)', 'ɛ̃', description='Non-final short /ã/ > /ɛ̃/')
    
    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length distinctions')

    # /ɨ/ > /ɪ/
    word.sub('ɨ', 'ɪ')

    # ṼC > VNC
    word.multisub(
        patterns=[
            '̃(?=[pbfv])',
            '̃(?=[tdʈʦʣszʂʐ])',
            '̃(?=[ɕʑ]?[ʨʥ])',
            '̃(?=[kɡx])',
        ],
        repls=['m', 'n', 'ɲ', 'ŋ'],
        description='ṼC > VNC'
    )

    # Stressed /ɛ/ > /ɪ/ in closed syllables after palatal consonants
    word.sub_syl(
        rf'([jɕʑʨʥɲ]ˈ?)ɛ(?=̃?[{CONSONANTS}])',
        r'\1ɪ',
        syl_type='CLOSED',
        description='/ɛ/ > /ɪ/ in closed syllables after palatal consonants'
    )

    # Epenthetic /w/ added before word-initial /ɔ/
    word.sub(r'^(ˈ?)ɔ', r'w\1ɔ', description='Epenthetic /w/ added before word-initial /ɔ/')

    return word


def toKashubian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Kashubian')

    # Pomeranian vowel retraction
    # Taken from Derksen (1988), quoting and comparing with Kortlandt's (1978) description of Slovincian
    # Stress was retracted under the following conditions:
    # (1) Stressed final syllable retracts to preceding long vowel
    word.sub(rf"([{VOWELS}]ː)([^{VOWELS}]*)ˈ([{VOWELS}][^{VOWELS}]*)$", r"ˈ\1\2\3", description='Stressed final syllable retracts to preceding long vowel')
    # (2) Stressed final syllable retracts to preceding vowel in words with >2 syllables
    word.count_syllables()
    if word.n_syl > 2 and word.matches(rf"ˈ([{VOWELS}][^{VOWELS}]*)$"):
        word.transform(shiftStress, n_syl=-2, description='Stressed final syllable retracts to preceding vowel in words with >2 syllables')
    # (3) Retraction from penultimate syllable in words with fixed accent paradigm
    if word.n_syl > 2 and word.accent == ACUTE_ACCENT:
        word.sub(rf"([{VOWELS}])([^{VOWELS}]*)ˈ([{VOWELS}][^{VOWELS}]*[{VOWELS}])$", r'ˈ\1\2\3', description='Retraction from penultimate syllable in words with fixed accent paradigm')
    # (4) Retraction of stress from short vowels in final open syllables
    word.sub(rf"([{VOWELS}])([^{VOWELS}]*)ˈ([{VOWELS}])$", r"ˈ\1\2\3", description='Retraction of stress from short vowels in final open syllables')

    # /aː/ > /ɞ/
    # (possibly missing intermediate steps)
    word.sub('aː', 'ɞ', description='Long /aː/ shortens and rounds to /ɞ/')

    # /r̝ʲ/ > /r̝/
    word.sub('r̝ʲ', 'r̝')

    # /sr/ > /str/
    word.sub(fr's(ʲ?)r(?=̝?ʲ?ˈ?[{VOWELS}])', r's\1tr', description='/sr/ > /str/')

    # /ʧs/ > /ʦ/
    word.sub('ʧs', 'ʦ')

    # Labial Cʲ > Cj
    word.multisub(
        patterns=['(?<=[pbfvm])ʲ(?!$|ˈ?i)', '(?<=[pbfvm])ʲ'],
        repls=['j', ''],
        description='Labial Cʲ > Cj~C'
    )
    # Short high vowels /i, ɨ, u/ > /ə/
    word.sub('[iɨu](?!ː)', 'ə', description='Short high vowels /i, ɨ, u/ > /ə/')
    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

    # Nasal vowels /ɑ̃/ and /æ̃/ merge in quality to /ã/
    word.sub('[ɑæ]̃', 'ã', description='Nasal vowels /ɑ̃/ and /æ̃/ merge in quality to /ã/')

    # /tʲ, nʲ/ > /ʦ, ɲ/
    word.multisub(
        patterns=['tʲj?', 'dʲj?', 'nʲj?'],
        repls=['ʦ', 'ʣ', 'ɲ'],
        description='Palatalization strengthening: /tʲ, dʲ, nʲ/ > /ʦ, ʣ, ɲ/'
    )
    # /kʲ, ɡʲ/ > /ʧ, ʤ/
    word.multisub(
        patterns=['kʲ', 'ɡʲ'],
        repls=['ʧ', 'ʤ'],
        description='/kʲ, ɡʲ/ > /ʧ, ʤ/'
    )

    # Short /e, o/ > /ɛ, ɔ/
    word.sub(r'e', r'ɛ', description='/e/ > /ɛ/')
    word.sub(r'o(?![ː̃])', 'ɔ', description='Short /o/ > /ɔ/')
    
    # /ɔ/ diphthongizes to /u̯ɛ/ in open syllables
    # Blocked by preceding coronals and /j/
    word.sub_syl(
        r'(?<![ˈʲlɫr̝tdʦʣsznj])(ʲ?ˈ?)ɔ',
        r'u̯\1ɛ',
        syl_type='OPEN',
        description='/ɔ/ diphthongizes to /u̯ɛ/ in open syllables'
    )

    # /ɛː/ shortens and closes to /e/
    word.sub('ɛː', 'e', description='/ɛː/ shortens and closes to /e/')

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # Loss of remaining palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    # /ɫ/ > /w/
    word.sub('ɫ̩?', 'w', description='/ɫ/ > /w/')

    # Final obstruent devoicing
    word.set_rule(
        func=SlavicFinalObstruentDevoicing,
        phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ', 'ʐ', 'ɦ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing',
    )

    return word


ProtoWestSlavic = Lect(
    name = "Proto-West Slavic",
    ancestor = CommonSlavic,
    innovations = [toWestSlavic],
    regions = [WestSlavic]
)

Czech = Lect(
    name = "Czech",
    ancestor = ProtoWestSlavic,
    innovations = [toProtoCzechSlovak, toCzech],
    regions = [NorthSlavic]
)

Slovak = Lect(
    name = "Slovak",
    ancestor = ProtoWestSlavic,
    innovations = [toProtoCzechSlovak, toSlovak]
)

PannonianRusyn = Lect(
    name = "Pannonian Rusyn",
    ancestor = ProtoWestSlavic,
    innovations = [toProtoCzechSlovak, toSlovak, toPannonianRusyn],
    regions = [Pannonia]
)

ProtoLechiticSorbian = Lect(
    name = "Proto-Lechitic-Sorbian",
    ancestor = ProtoWestSlavic,
    innovations = [toProtoLechiticSorbian]
)

ProtoSorbian = Lect(
    name = "Proto-Sorbian",
    ancestor = ProtoLechiticSorbian,
    innovations = [toSorbian],
    regions = [Sorbia]
)

UpperSorbian = Lect(
    name = "Upper Sorbian",
    ancestor = ProtoSorbian,
    innovations = [toUpperSorbian]
)

LowerSorbian = Lect(
    name = "Lower Sorbian",
    ancestor = ProtoSorbian,
    innovations = [toLowerSorbian]
)

ProtoLechitic = Lect(
    name = "Proto-Lechitic",
    ancestor = ProtoLechiticSorbian,
    innovations = [toLechitic]
)

OldPolish = Lect(
    name = "Old Polish",
    ancestor = ProtoLechitic,
    innovations = [toOldPolish],
    regions = [Poland]
)

MiddlePolish = Lect(
    name = "Middle Polish",
    ancestor = OldPolish,
    innovations = [toMiddlePolish],
)

Polish = Lect(
    name = "Polish",
    ancestor = MiddlePolish,
    innovations = [toModernPolish],
)

Silesian = Lect(
    name = "Silesian",
    ancestor = MiddlePolish,
    innovations = [toSilesian],
)

Kashubian = Lect(
    name = "Kashubian",
    ancestor = ProtoLechitic,
    innovations = [toKashubian],
    regions = [Pomerania]
)