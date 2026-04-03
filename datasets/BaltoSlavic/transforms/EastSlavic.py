import re

from datasets.BaltoSlavic.transforms.EarlySlavic import (CIRCUMFLEX_ACCENT, CommonSlavic,
                                    SlavicFinalObstruentDevoicing,
                                    SlavicProgressiveVoicingAssimilation,
                                    TransformYers,
                                    setRegressiveVoicingAssimilation)
from datasets.BaltoSlavic.transforms.ProtoBaltoSlavic import RegressivePalatalizationAssimilation
from datasets.BaltoSlavic.transforms.regions import (Belarus, NortheastSlavic, NorthSlavic, Russia,
                                Transcarpathia, Ukraine)
from datasets.BaltoSlavic.transforms.WestSlavic import ProtoLechitic

from histphon.constants import CONSONANTS, OBSTRUENTS, VERB_TAG, VOWELS
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import shiftStress


def toEastSlavic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Proto-East Slavic')

    # Addition of /j/ before word-initial /ɑ/ (unsure when)
    word.sub('^(ˈ?)ɑ', r'j\1ɑ', description='Addition of /j/ before word-initial /ɑ/')

    # Set regressive voicing assimilation constraint
    if word.in_region(NortheastSlavic):  # not in Ukrainian
        word = setRegressiveVoicingAssimilation(word)

    # East Slavic palatalization before front vowels
    word.set_property(
        "palatalization_exceptions",
        [
            r'([pbkɡ][̥̊]?)ʲ(?=[rnm]ʲ)',
            fr'([pbm][̥̊]?)ʲ(?=[^ˈ{VOWELS}jˈ])',
            r'([ɦxwŋʂʐɫ][̥̊]?)ʲ',
            r'([szʃʒ][̥̊]?)ʲ(?=[fv]ʲ)',
            #'[ʦʣ]ʲ',
            r'([td][̥̊]?)ʲ(?=[kɡ])',
            r'(r)ʲ(?=[td])',
            r'(([pbtdkɡ])[̥̊]?)ʲ(?=[rl])',
            r'(ʃ)ʲ(?=ʧʲ)',
        ]
    )
    word.set_rule(
        patterns=[rf'([^{VOWELS}̃ˈʲːjʃʒcɟʤʨʥʎɲʂʐ])(?=ˈ?[ieɛɵæ])'],
        repls=[r'\1ʲ'],
        exception=word.palatalization_exceptions,
        id='East Slavic palatalization',
        description='East Slavic palatalization before front vowels'
    )

    # /ɲ, ʎ/ merged with /nʲ, lʲ/
    word.multisub(
        patterns=['ɲ', 'ʎ'],
        repls=['nʲ', 'lʲ'],
        description='Proto-Slavic /ɲ, ʎ/ merged with Common Slavic /nʲ, lʲ/'
    )

    # Pitch accent becomes stress accent
    word.sub(r'(.)([̃̆])?[́̀̂̌](̃)?', r'ˈ\1\2\3', description='Pitch accent becomes stress accent')

    # Loss of vowel length, becomes stress in unaccented words
    if word.accent == 'UNACCENTED':
        word.sub(rf'(^[^ˈ]+)([{VOWELS}])ː(?!.*ˈ)', r'\1ˈ\2ː',
                 description='Long vowels acquire stress in unaccented words',
                 uncertain=True)

    word.sub('ː', '', description='Loss of vowel length')

    # Simplification of some word-final clusters
    word.set_rule(
        patterns=[r'[pbtdkɡ]ʲ?(mʲ?)$', r'([sz]ʲ?)(mʲ?)$'],
        repls=[r'\1', r'\1e\2'],
        priority=0,
        description='Simplification or resolution of certain word-final clusters')

    # Fleeting vowel epenthesis to resolve illegal sequences
    word.set_rule(
        patterns=[rf'(ˈ)?(.*)([^ˈ{VOWELS}lɫrsʲ̆ː̀́̂̌])ʲ(ˈ?)([mnɲlɫr]ʲ?)̩?(?=$|[^ˈ{VOWELS}sʲ̆ː̀́̂̌])',
                  rf'(ˈ)?(.*)([^ˈ{VOWELS}lɫrsʲ̆ː̀́̂̌])(ʲ?)(ˈ?)([mnɲlɫr]ʲ?)̩?(?=$|[^ˈ{VOWELS}sʲ̆ː̀́̂̌])'
                  ],
        repls=[r'\1\2\3ʲ\4e\5', r'\1\2\3\4o\6'],
        immediate=True,
        priority=0,
        exception=[
            r'[pbtdkɡ][eo]r$' if word.in_region(Russia) else ''
        ],
        description='Fleeting vowel epenthesis: /CC#, CCC/ > /CoC#, CoCC/'
    )
    word.add_illegal_sequence(fr'([td][̥̊]?ʲ?)([cɟʨʣʧʤ])', r'\1o\2', description='Fleeting vowel epenthesis to resolve illegal sequences')
    if not word.in_region(Ukraine, Belarus):
        word.add_illegal_sequence(fr'([lɫr]ʲ?)([nɡ][̥̊]?)$', r'\1o\2', description='Fleeting vowel epenthesis to resolve illegal sequences')

    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation,
        immediate=True,
        exception=word.palatalization_exceptions,
        priority=1,
        id='regressive palatalization assimilation',
        description='Regressive palatalization assimilation'
    )

    # Pleophony: (R = /r/ or /l/)
    # CoRC > CoRoC
    # CeRC > CeReC
    # - circumflex accented words: > CV́RVC
    if word.accent == CIRCUMFLEX_ACCENT:
        word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([o])([r])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1\2\3\4\3\5', description='Pleophony in circumflex-accented words: CorC > CóroC')
        word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([aeɛo])([lɫ])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1\2oɫo\5', description='Pleophony in circumflex-accented words: CalC~CelC~ColC > CóloC')
        word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([eɛ])([r])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1ʲ\2\3\4ʲ\3\5', description='Pleophony in circumflex accented words: CerC > CérʲeC')
    # - other accented words: > CVRV́C
    else:
        word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([o])([r])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1\3\4\2\3\5', description='Pleophony in non-circumflex accented words: CorC > CoróC')
        word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([aeɛo])([lɫ])ʲ?([^ˈ{VOWELS}̃ʲ])([^ˈ]*)((ˈ)([iu]̆))?', r'\1oɫ\2\8o\5\6\9', description='Pleophony in non-circumflex accented words: CalC~CelC~ColC > ColóC')
        word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([eɛ])([r])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1ʲ\3\4ʲ\2\3\5', description='Pleophony in non-circumflex accented words: CerC > CerʲéC')

    # Palatal assibilation
    word.sub('c', 'ʨ')
    word.sub('ɟ', 'ʒ')

    # Front yer /ĭ/ > /ŭ/ before tautosyllabic non-palatalized /l/
    word.sub_syl(
        r'ʲ?(ˈ)?ĭ([lɫ])(?!ʲ)',
        r'\1ŭ\2',
        syl_type='CLOSED',
        description='Front yer /ĭ/ > /ŭ/ before tautosyllabic non-palatalized /l/'
    )

    # Strong yers /ĭ, ŭ/ > /ɪ, ʊ/
    word.transform(TransformYers, strong_front='ɪ', strong_back='ʊ', type='STRONG', description='Strong yers /ĭ, ŭ/ > /ɪ, ʊ/')

    return word


def toOldEastSlavic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Old East Slavic")

    # /kʲ, ɡʲ/ > /ʦ, ʣ/, then /ʣ/ merges with /z/
    word.sub('kʲ', 'ʦ')
    word.sub('ɡʲ', 'ʣ')
    word.sub('ʣ', 'z')

    # Ukrainian / Carpathian Rusyn umlaut
    # Umlaut of /e, o/ in syllable before (final?) weak yer
    if word.in_region(Ukraine):
        # /i/ > /ɨ/
        word.sub(r'(.?)ʲ?(.?)ʲ?(ˈ)?i(?!̆)', r'\1\2\3ɨ', description='/i/ > /ɨ/')
        word.multisub(
            patterns=[
                rf'(ˈ?)[e](?!̃)(?=[^{VOWELS}]*[i]̆$)',
                rf'(ˈ?)[e](?!̃)(?=[^{VOWELS}]*[u]̆$)',
                rf'(ˈ?)[o](?!̃)(?=[^{VOWELS}]*[i]̆$)',
                rf'(ˈ?)[o](?!̃)(?=[^{VOWELS}]*[u]̆$)',
            ],
            repls=[r'\1i', r'\1ø', r'\1y', r'\1ø'],
            exception=[
                rf"[oɔ][{CONSONANTS}]ˈ?[iyø]", # seems to be blocked by preceding /o/
            ],
            description='Old Ukrainian umlaut of /e, o/ to /i, y, ø/ in syllable before weak yer'
        )

    # Diphthongs with strong yers /ɪj, ʊj/ > /ɨj/
    # Stress shifts to preceding yer + liquid sequence
    if not word.in_region(Ukraine):
        word.sub(rf'([iu]̆[rlɫ][^ˈ{VOWELS}])ˈ([ɪʊ]j([iu]̆)?)', r'ˈ\1\2', description='Stress shifts from yer diphthong to preceding yer + liquid sequence')
    # Pre-Russian dialect: stressed /ʊj/ > /oj/
    if word.in_region(Russia):
        # Stressed /ʊj/ > /oj/
        word.sub('ˈ[ɪʊ]j([ɪʊ])?', 'ˈoj', description='Stressed diphthong with strong yer /ʊj, ɪj/ > /oj/')
    word.sub(r'([ɪʊ])j([ɪʊ])?', 'ɨj', description='Contraction of diphthongs with strong yers /ɪj, ʊj/ > /ɨj/')

    # Loss of weak yers /ĭ, ŭ/
    # type='ALL' because strong yers already changed to /ɪ, ʊ/
    word.transform(
        TransformYers,
        type='ALL',
        strong_back='', strong_front='', weak_back='', weak_front='',
        remove_accent=True,
        #exception=[rf"[{CONSONANTS}]ʲ?[{CONSONANTS}]ʲ?[{CONSONANTS}]ʲ?[{CONSONANTS}]ʲ?"],
        description='Loss of weak yers /ĭ, ŭ/ > ∅'
    )
    # Loss of palatalization in certain contexts after loss of weak yers
    word.multisub(
        patterns=word.palatalization_exceptions,
        repls=[r"\1"] * len(word.palatalization_exceptions),
        description='Loss of palatalization in certain contexts'
    )

    # Strong yer reflexes /ɪ, ʊ/ > /e, o/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['e', 'o'],
        description='Strong yer reflexes /ɪ, ʊ/ > /e, o/'
    )

    # Unaccented words without stress get stress accent on penultimate syllable
    if not word.matches('ˈ'):
        word.transform(shiftStress, n_syl=-2, description='Unaccented words acquire stress on penultimate syllable', uncertain=True)

    # Vowel denasalization
    word.sub('[eɛ]̃', 'æ', description='Vowel denasalization: /ẽ/ > /æ/')
    word.sub('õ', 'u', description='Vowel denasalization: /õ/ > /u/')

    # Word-initial /ɛ/ (reflex of CS <ě>) > /jɛ/
    word.sub(r'^(ˈ?)ɛ', r'j\1ɛ', description='Word-initial /ɛ/ (reflex of CS <ě>) > /jɛ/')

    # /ɛ/ (reflex of CS <ě>) > /a/ after postalveolar sibilants
    word.sub(r'(?<=[ʃʒ])(ˈ?)ɛ', r'\1a', description='/ɛ/ (reflex of CS <ě>) > /a/ after postalveolar sibilants')

    # Non-palatalized /l/ > /ɫ/
    word.set_rule(
        patterns=['l(?!ʲ)', 'ɫʲ'],
        repls=['ɫ', 'lʲ'],
        id='/l/-darkening',
        description='Non-palatalized /l/ > /ɫ/'
    )

    # /tl, dl/ > /l/
    word.sub('[td][lɫ](?!ʲ)', 'ɫ', description='/tl, dl/ > /l/')


    # Word-initial /je/ > /o/
    word.sub(r'^j(ˈ?)[ɛe]', r'\1o', description='Word-initial /je/ > /o/')

    return word

def toRussian(word: Reflex, **kwargs) -> Reflex:

    # Northeast Slavic sound changes, shared with Belarusian
    word = toNESlavic(word)

    word.set_stage('Russian')

    # /ɛ/ (reflex of CS <ě>) > /e/
    word.sub('ɛ', 'e', description='/ɛ/ (reflex of CS <ě>) > /e/')

    # /ʧ/ becomes soft /ʨ/
    word.sub('ʧʲ?', 'ʨ', description='/ʧ/ becomes soft /ʨ/')

    # /s(ʲ)ʨ/ > /ɕː/
    word.sub('([sʃʂ]ʲ?)ʨ', 'ɕː', description='/sʨ~ʃʨ/ > /ɕː/')

    # /æ/ backed to /a/ if not surrounded by palatals on both sides
    word.set_rule(
        patterns=[r'([^ʲjɕʨˈ(ɕː)])ˈæ', r'ˈæ(?![jɕʨ]|.ʲ)'],
        repls=[r'\1ˈa', 'ˈa'],
        description='/æ/ backed to /a/ if not surrounded by palatals on both sides'
    )

    # Unstressed vowel reduction
    word.multisub(
        patterns=['(?<![ˈʦ])[æiɛ]', '(?<![ˈʦj])e(?!$)', '(?<![ˈjʲ])[oɔeɛ]', '(?<![ˈ])[a]', '(?<!ˈ)u', 'ə(?=[^aɐeɛəiɪoɔuʊ]+ˈ)'],
        repls=['ɪ', 'ɪ', 'ə', 'ə', 'ʊ', 'ɐ'],
        description='Unstressed vowel reduction'
    )

    word.set_stage("Modern Russian")

    # Palatalized obstruents depalatalize and no longer soften before /vʲ/
    word.modify_rule(
        id='regressive palatalization assimilation',
        add_exceptions=[
            rf'([{OBSTRUENTS}])ʲvʲ',
        ]
    )
    word.sub(rf'([{OBSTRUENTS}])ʲvʲ', r'\1vʲ', description='Palatalized obstruents depalatalize and no longer soften before /vʲ/')

    return word


def toRuthenian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Ruthenian')

    # Final /e/ raises if preceding syllable has high vowel
    word.sub(r'([iɨɯu])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2i', description='Final /e/ raises to /i/ if preceding syllable has high vowel')

    # /ɡ/ > /ɣ/, except in cluster /zɡ/
    word.sub('(?<!z)ɡ', 'ɣ', description='Lenition: /ɡ/ > /ɣ/')

    # /v/ epenthesis word initially before stressed /o, u/
    # Ukrainian/Belarusian but not in Carpathian Rusyn
    if not word.in_region(Transcarpathia):
        word.sub('^(?=ˈ[ouy])', 'v', description='/v/ epenthesis word initially before stressed /o, u, y/')

    # /ɫ/ > /w/ in syllable coda, but not word finally
    word.sub_syl(r'([aɐeɛəiɪoɔuʊ].*)ɫ(?!$)', r'\1w', syl_type='CLOSED', use_context=True, description='/ɫ/ > /w/ in syllable coda')

    # /v/ > /w/ in syllable coda
    word.sub_syl(r'([aɐeɛəiɪoɔuʊ].*)vʲ?', r'\1w', syl_type='CLOSED', description='/v/ > /w/ in syllable coda')

    # /ʨ/ > /ʧ/
    word.sub('ʨ', 'ʧ')

    # Ruthenian: sibilants also become palatalized regressively
    word.modify_rule(
        id='regressive palatalization assimilation',
        rm_exceptions=[
            '[szʃʒ][̥̊]?ʲ[fv]ʲ',
            '[ʦʣ]ʲ',
        ]
    )
    word.set_rule(patterns=[r'([ʦʣszʃʒ])([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆]ʲ|ɲʎjʃʒɕʑʨʥcɟ)'], repls=[r'\1ʲ\2'], id='Ruthenian regressive palatalization assimilation', description='Sibilants also become palatalized regressively')

    # /sʧ/ > /ʃʧ/
    word.sub('s(ʲ?)ʧ', r'ʃ\1ʧ', description='/sʧ/ > /ʃʧ/')

    # Borrowings from Polish
    word = word.loan_from(
        etyma=[
            "kvɛːtŭ̂kɑ",  # FLOWER
            "mɑɡtis",  # POWER
        ],
        patterns=['ː', '[iu]̆'],
        repls=['', ''],
        source=ProtoLechitic,
        description='Borrowed from Early Polish'
    )

    # Divergence of Belarusian
    if word.in_region(Belarus):
        return word

    # Shared innovations of Ukrainian and (Carpathian) Rusyn

    # /ɣ/ > /ɦ/
    word.sub('ɣ', 'ɦ')

    # End of automatic palatalization before front vowels except /i/
    word.end_rule('East Slavic palatalization')
    word.end_rule('regressive palatalization assimilation')

    # /ɨ/ > /ɪ/
    # Ukrainian (but not Rusyn) also merges /ɯ/ > /ɨ/ > /ɪ/
    if not word.in_region(Transcarpathia):
        word.sub('ɯ', 'ɨ')
    word.sub('ɨ', 'ɪ')

    # /ɛ/ (reflex of CS <ě>) > /i/
    # > /ji/ word initially
    word.sub('^(ˈ)?ɛ', r'j\1i', description='/ɛ/ (reflex of CS <ě>) > /ji/ word-initially')
    word.sub('ɛ', 'i', description='/ɛ/ (reflex of CS <ě>) > /i/')

    # # Ukrainian and Carpathian Rusyn:
    # # /e, o/ > /i/ in new closed syllables where a weak year previously followed
    # # Only affects Proto-Slavic *e and *o; not strong yers which later became /e, o/
    # if word.in_region(Ukraine):
    #     word.if_inhistory(
    #         hist_patterns=[rf'(ˈ?)[eo](?=[^{VOWELS}]*[iu]̆)'],
    #         stage='Old East Slavic',
    #         patterns=[r'(ˈ?)[eo]'],
    #         repls=[r'\1i'],
    #         syl_type='CLOSED',
    #         description='/e, o/ > /i/ in new closed syllables where a weak year previously followed'
    #     )

    # Palatalized labials /Bʲ/ > /Bj/
    word.multisub(
        patterns=[
            rf'(.)?ʲ?([pbvʋwm])ʲ(?!$|[{CONSONANTS}])',
            r'(.)?ʲ?([pbvʋwm])j(?=ˈ?[eiøy])'
        ],
        repls=[r'\1\2j', r'\1\2'],
        description='Palatalized labials /Bʲ/ > /B(j)/'
    )
    word.sub(r'(?<=[pbʋm])ʲ(?=$)', '', description='Palatalization lost on labials word finally')

    # Loss of palatalization before /e/
    word.sub(r'(ʲ(.))?(ʲ(.))?ʲ(ˈ)?e', r'\2\4\5e', description='Loss of palatalization before /e/')

    # Stressed /e/ after palatals/soft consonants (<ш>, <ж> were still soft when this occurred) and before a hard consonant changes to /o/
    word.sub('(?<=[ʲʧʃʒʨɕɲʎcɟ])ˈe(?=[^ˈaæɑɐeɛəiɨɪoɔuʊʉlɫʧʃʒʨɕɲʎcɟ]([^ʲ]|$))', 'ˈo', description='Stressed /e/ > /o/ between soft and hard consonants: /CʲˈeC/ > /CʲˈoC/')

    # <ч, ш, ж> harden
    word.multisub(
        patterns=[r'([ʧʃʒ])ʲ?'],
        repls=[r'\1'],
        description='Palatal sibilants <ч, ш, ж> harden'
    )

    # Mid vowels open: /e, o/ > /ɛ, ɔ/
    word.multisub(
        patterns=['e', 'o'],
        repls=['ɛ', 'ɔ'],
        description='Mid vowels open: /e, o/ > /ɛ, ɔ/'
    )

    return word

def toNESlavic(word: Reflex) -> Reflex: # RU + BE
    word.set_stage('Northeast Slavic')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')
    # /ɯ/ > /ɨ/ (unsure when)
    word.sub('ɯ', 'ɨ')

    # Final obstruent devoicing
    word.set_rule(func=SlavicFinalObstruentDevoicing,
                  phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'z', 'ʒ', 'ɣ', 'ʁ'],
                  id='final obstruent devoicing',
                  devoice_dict=word.devoice_dict,
                  description='Final obstruent devoicing'
    )

    # disable automatic palatalization of /ʦ, ʃ, ʒ/
    word.modify_rule(id='East Slavic palatalization', add_exceptions=['[ʦʃʒʂʐ]ʲ'])

    # /ʧt/ > /ʃt/
    word.sub('ʧt', 'ʃt')

    # /ʃ, ʒ/ harden to /ʂ, ʐ/
    word.modify_rule(
        id='regressive palatalization assimilation',
        add_exceptions=[
            r'([ʃʒ])ʲ'
        ]
    )
    word.multisub(
        patterns=['ʃʲ?', 'ʒʲ?'],
        repls=['ʂ', 'ʐ'],
        description='/ʃ, ʒ/ harden to /ʂ, ʐ/'
    )

    # /i, e/ > /ɨ, ɛ/ after non-palatal consonants
    word.set_rule(
        patterns=[r'([^ɲʎʨʲɕːj])ˈi', r'([^ɲʎʨʲɕjˈ])[iɪ](?=.*ˈ)', r'([^ɲʎʨʲɕj])ˈe', r'([ʂʐ])(ˈ?)[ie]'],
        repls=[r'\1ˈɨ', r'\1ɨ', r'\1ˈɛ', r'\1\2ɨ'],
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
    word.sub(r'([kɡɣx])(ˈ)?[iɨ]', r'\1ʲ\2i', description='Velars become palatalized before /i~ɨ/, causes /ɨ/ > /i/')

    # Loss of final /i/ on verbal infinitives
    if VERB_TAG in word.pos:
        word.sub(r'([tʧʨ]ʲ?)i$', r'\1', description='Loss of final /i/ on verbal infinitives')

    # /ʦʲ/ hardens to /ʦ/
    word.modify_rule(
        id='regressive palatalization assimilation',
        add_exceptions=[
            r'ʦʲ'
        ]
    )
    # /ʦʲ/ > /ʦ/
    word.sub('ʦʲ', 'ʦ', description='/ʦʲ/ hardens to /ʦ/')

    return word

def toBelarusian(word: Reflex, **kwargs) -> Reflex:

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
    word.sub(r'([pbʋm]̥?)ʲ(?=$)', r'\1', description='Palatalization lost on labials word finally')
    # Palatalization lost on /r/
    word.modify_rule(id='East Slavic palatalization', add_exceptions=['rʲ'])
    word.multisub(
        patterns=['rʲ', r'r(ˈ)?ɵ', r'r(ˈ)?æ', r'r(ˈ)?i'],
        repls=['r', r'r\1o', r'r\1a', r'r\1ɨ'],
        description='Palatalization lost on /r/'
    )

    # <ч, ш, ж> harden
    word.modify_rule(
        id='regressive palatalization assimilation',
        add_exceptions=[
            r'ʧʲ'
        ]
    )
    word.modify_rule(
        id='East Slavic palatalization',
        add_exceptions=[
            r'ʧʲ'
        ]
    )
    word.multisub(
        patterns=[r'([ʧʃʒ])ʲ?', r'([ʧʃʒ]ˈ?)ɵ', r'([ʧʃʒ]ˈ?)æ'],
        repls=[r'\1', r'\1o', r'\1a'],
        description='Palatal sibilants <ч, ш, ж> harden'
    )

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

def toUkrainian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Ukrainian')

    word.set_rule(
        patterns=['([^aeɛioɔuỹˈʲjcɟʨʥɲ])(?=ˈ?[i])'],
        repls=[r'\1ʲ'],
        exception=[r'[ʧʃʒ]ʲ'],
        id='palatalization',
        priority=0,
        description='Palatalization before /i/'
    )

    # Voiced sounds do not assimilate to voiceless sounds (as in Russian and Belarusian), i.e. C[+voice]C[-voice] > C[+voice]C[-voice] (stays unchanged)
    # whereas it would have been C[-voice]C[-voice], as in the rest of Slavic
    # the opposite does occur, i.e. C[-voice][+voice] > C[+voice]C[+voice]
    word.set_rule(
        func=SlavicProgressiveVoicingAssimilation,
        id='progressive voicing assimilation',
        description='Progressive voicing assimilation',
        to_voiceless=False,
        immediate=True,
    )

    # Front rounded vowels /y, ø/ > /i/
    word.sub('[yø]', 'i', description='Front rounded vowels /y, ø/ > /i/')

    # /ʦʲ/ hardens to /ʦ/ before other consonants
    word.sub('ʦʲ(?=[^aeɛioɔuỹˈ])', 'ʦ', description='/ʦʲ/ hardens to /ʦ/ before other consonants', uncertain=True)

    # /v, w/ merged as /ʋ~w~ʍ/
    word.multisub(
        patterns=['v(?=ˈ?[ɔou])', 'v', 'w(?!ˈ?[ɔou])', 'ʋ(?=[ptksʃx])', 'ʋ$'],
        repls=['w', 'ʋ', 'ʋ', 'ʍ', 'w'],
        description='/v, w/ merged as /ʋ~w~ʍ/'
    )

    # Palatalization lost on /r/ word finally
    word.sub('rʲ$', 'r', description='Palatalization lost on /r/')

    # Stressed /æ/ > /ɑ/, unstressed /ɑ, æ/ > /ɐ/
    word.multisub(
        patterns=['ˈ[aæ]', '(?<!ˈ)[ɑaæ]'],
        repls=['ˈɑ', 'ɐ'],
        description='Stressed /æ/ > /ɑ/, unstressed /ɑ/ > /ɐ/'
    )

    # Unstressed /ɪ, u/ > /e, ʊ/
    # /ɪ/ > /e/ only in post-tonic position
    word.multisub(
        patterns=['(ˈ.+)ɪ', '(?<!ˈ)u'],
        repls=[r'\1e', 'ʊ'],
        description='Unstressed /ɪ, u/ > /e, ʊ/'
    )

    # Unstressed /ɪ, ɛ/ raise to /e/ when followed by stressed /i/ in next syllable
    word.sub(rf'(?<!ˈ)[ɪɛ](?=[^{VOWELS}]*ˈi)', 'e', description='Unstressed /ɪ, ɛ/ raise to /e/ when followed by stressed /i/ in next syllable')

    # Unstressed /ɔ/ raise to /o/ when followed by stressed /u/ in next syllable
    word.sub(rf'(?<!ˈ)ɔ(?=[^{VOWELS}]*ˈu)', 'o', description='Unstressed /ɔ/ raises to /o/ when followed by stressed /u/ in next syllable')

    return word


@loanword_source
def toCarpathianRusyn(word: Reflex, umlaut_reflex='y', **kwargs) -> Reflex:
    word.set_stage('Carpathian Rusyn')

    # /v/ > /ʋ/
    word.sub('v', 'ʋ')

    # /ʒʤ/ > /ʤ/
    word.sub('ʒʤ', 'ʤ')

    # /ʧt/ > /ʃt/
    word.sub('ʧt', 'ʃt')

    # Depalatalization of initial /rʲ/
    word.sub('^rʲ', 'r', description='Depalatalization of initial /rʲ/')

    # Nasal palatal assimilation: /mj/ > /mnʲ/
    word.sub('mj', 'mnʲ', description='Nasal palatal assimilation: /mj/ > /mnʲ/')

    # /ɯ/ > /ɨ/
    word.sub('ɯ', 'ɨ')

    # /ø/ merged with /y/
    word.sub('ø', 'y', description='/ø/ merged with /y/')

    # Depending on specific dialect, /y/ from umlauted /e, o/ can result in /y/ (variant used here), /u/, or /i/
    # orthographic <ӯ> (formerly <ӱ>, and often also as <у> or <і>)
    word.sub('y', umlaut_reflex, description=f'/y/ from umlauted /e, o/ > /{umlaut_reflex}/')

    # /ɑ, æ/ merged as /a/
    word.sub('[æɑ]', 'a', description='/ɑ, æ/ merged as /a/')

    # /ɪj/ > /ɤj/
    word.sub('ɪj', 'ɤj')

    return word


ProtoEastSlavic = Lect(
    name = "Proto-East Slavic",
    ancestor = CommonSlavic,
    innovations = [toEastSlavic],
    regions = [NorthSlavic]
)

OldEastSlavic = Lect(
    name = "Old East Slavic",
    ancestor = ProtoEastSlavic,
    innovations = [toOldEastSlavic]
)

Russian = Lect(
    name = "Russian",
    ancestor = OldEastSlavic,
    innovations = [toRussian],
    regions = [Russia]
)

Ruthenian = Lect(
    name = "Ruthenian",
    ancestor = OldEastSlavic,
    innovations = [toRuthenian]
)

Belarusian = Lect(
    name = "Belarusian",
    ancestor = Ruthenian,
    innovations = [toBelarusian],
    regions = [Belarus]
)

Ukrainian = Lect(
    name = "Ukrainian",
    ancestor = Ruthenian,
    innovations = [toUkrainian],
    regions = [Ukraine]
)

CarpathianRusyn = Lect(
    name = "Carpathian Rusyn",
    ancestor = Ruthenian,
    innovations = [toCarpathianRusyn],
    regions = [Transcarpathia]
)
