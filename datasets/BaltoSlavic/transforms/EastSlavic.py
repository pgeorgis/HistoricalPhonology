import re

from datasets.BaltoSlavic.transforms.CommonSlavic import (CommonSlavic,
                                     setRegressiveVoicingAssimilation,
                                     SlavicProgressiveVoicingAssimilation,
                                     RegressivePalatalizationAssimilation,
                                     TransformYers)
from datasets.BaltoSlavic.transforms.regions import NortheastSlavic, NorthSlavic

from histphon.constants import CONSONANTS, VOWELS, VERB_TAG
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import finalDevoicing, shiftStress


def toEastSlavic(word, regions=[], **kwargs):
    word.set_stage('East Slavic')

    # Addition of /j/ before word-initial /ɑ/ (unsure when)
    word.sub('^(ˈ?)ɑ', r'j\1ɑ', description='Addition of /j/ before word-initial /ɑ/')

    # Set regressive voicing assimilation constraint
    word = setRegressiveVoicingAssimilation(word)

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
        word.sub(rf'([{VOWELS}])ː(?!.*ˈ)', r'ˈ\1ː',
                 description='Long vowels acquire stress in unaccented words',
                 uncertain=True)

    word.sub('ː', '', description='Loss of vowel length')

    # /ɯ/ > /ɨ/ (unsure when)
    word.sub('ɯ', 'ɨ')

    # Simplification of some word-final clusters
    word.set_rule(
        patterns=[r'[pbtdkɡ]ʲ?(mʲ?)$', r'([sz]ʲ?)(mʲ?)$'],
        repls=[r'\1', r'\1e\2'],
        priority=0,
        description='Simplification or resolution of certain word-final clusters')

    # Fleeting vowel epenthesis to resolve illegal sequences
    word.set_rule(
        patterns=[rf'(ˈ)(.*)([^ˈ{VOWELS}lɫrsʲ̆ː̀́̂̌])(ʲ?)(ˈ?)([mnɲlɫr]ʲ?)(?=$|[^ˈ{VOWELS}sʲ̆ː̀́̂̌])',
                  rf'(ˈ)?(.*)([^ˈ{VOWELS}lɫrsʲ̆ː̀́̂̌])(ʲ?)(ˈ?)([mnɲlɫr]ʲ?)(?=$|[^ˈ{VOWELS}sʲ̆ː̀́̂̌])'
                  ],
        repls=[r'\2\3\4o\6', r'\2\3\4ˈo\6'],
        immediate=True,
        priority=1,
        description='Fleeting vowel epenthesis: /CC#, CCC/ > /CˈoC#, CˈoCC/'
    )

    # Set regressive palatalization assimilation rule
    word.set_rule(
        func=RegressivePalatalizationAssimilation,
        immediate=True,
        exception=[
            '[pbkɡ][̥̊]?ʲ[rnm]ʲ',
            f'[pbm][̥̊]?ʲ[^{VOWELS}jˈ]',
            '[ɦxwŋʂʐɫ][̥̊]?ʲ',
            '[szʃʒ][̥̊]?ʲ[fv]ʲ',
            '[ʦʣ]ʲ',
            '[td][̥̊]?ʲ[kɡ]',
            'rʲ[td]',
            r'([pbtdkɡ])[̥̊]?ʲ([rl])',
            'ʃʲʧʲ',
        ],
        priority=2,
        id='regressive palatalization assimilation',
        description='Regressive palatalization assimilation'
    )

    # Pleophony: (R = /r/ or /l/)
    # CoRC > CoRoC
    # CeRC > CeReC
    word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([o])([r])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1\3\4\2\3\5', description='Pleophony: CorC > CoroC')
    word.sub(rf'([^{VOWELS}̃])ʲ?([eɛ])([r])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1\2\3ʲ\2\4', description='Pleophony: CerC > CerʲeC')
    word.sub(rf'([^{VOWELS}̃])ʲ?(ˈ)?([aeɛo])([lɫ])ʲ?([^ˈ{VOWELS}̃ʲ])', r'\1oɫ\2o\5', description='Pleophony: CalC~CelC~ColC > ColoC')

    # Palatal assibilation
    word.sub('c(?=[ieɛ])', 'ʨ', description='Palatal assibilation')

    # Loss of weak yers /ĭ, ŭ/
    word.transform(TransformYers, type='WEAK', remove_accent=True, description='Loss of weak yers /ĭ, ŭ/ > ∅')

    # Unaccented words without stress get stress accent on penultimate syllable
    if not re.search('ˈ', word.form):
        word.transform(shiftStress, n_syl=-2, description='Unaccented words acquire stress on penultimate syllable', uncertain=True)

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
    word.set_rule(patterns=['l(?!ʲ)'], repls=['ɫ'], id='/l/-darkening', description='Non-palatalized /l/ > /ɫ/')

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
    word.modify_rule(
        id='regressive palatalization assimilation',
        rm_exceptions=[
            '[szʃʒ][̥̊]?ʲ[fv]ʲ',
            '[ʦʣ]ʲ',
        ]
    )
    word.set_rule(patterns=[r'([ʦʣszʃʒ])([^aæɑɐeɛəiɨɪoɔuʊʉˈ̀́̂̌ː̃̆]ʲ|ɲʎjʃʒɕʑʨʥcɟ)'], repls=[r'\1ʲ\2'], id='Ruthenian regressive palatalization assimilation', description='Sibilants also become palatalized regressively')

    return word

def toNESlavic(word): # RU + BE
    word.set_stage('Northeast Slavic')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # Final obstruent devoicing
    word.set_rule(func=finalDevoicing,
                  phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'z', 'ʒ', 'ɣ', 'ʁ'],
                  id='final obstruent devoicing',
                  devoice_dict=word.devoice_dict,
                  description='Final obstruent devoicing'
    )

    # disable automatic palatalization of /ʦ, ʃ, ʒ/
    word.modify_rule(id='palatalization', add_exceptions=['[ʦʃʒʂʐ]ʲ'])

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
    if VERB_TAG in word.pos:
        word.sub(r'([tʧ]ʲ?)i$', r'\1', description='Loss of final /i/ on verbal infinitives')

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
    word.sub(r'([pbʋm]̥?)ʲ(?=$)', r'\1', description='Palatalization lost on labials word finally')
    # Palatalization lost on /r/
    word.modify_rule(id='palatalization', add_exceptions=['rʲ'])
    word.sub('rʲ', 'r', description='Palatalization lost on /r/')

    # <ч, ш, ж> harden
    word.modify_rule(
        id='regressive palatalization assimilation',
        add_exceptions=[
            r'ʧʲ'
        ]
    )
    word.multisub(
        patterns=[r'([ʧʃʒ])ʲ?', r'([ʧʃʒ]ˈ?)ɵ'],
        repls=[r'\1', r'\1o'],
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

def toUkrainian(word, **kwargs):
    word.set_stage('Ukrainian')

    # End of automatic palatalization before front vowels except /i/
    word.end_rule('palatalization')
    word.set_rule(patterns=['([^aeɛioɔuỹˈʲjcɟʨʥɲ])(?=ˈ?[i])'], repls=[r'\1ʲ'], id='palatalization', priority=0, description='Palatalization before /i/')
    word.end_rule('regressive palatalization assimilation')
    #word.end_rule('Ruthenian regressive palatalization assimilation')
    word.set_rule(patterns=['sʲʧ'], repls=['ʃʧ'], description='Palatal assimilation: /sʲʧ/ > /ʃʧ/')

    # Voiced sounds no longer assimilate to voiceless sounds, i.e. C[+voice]C[-voice] > C[+voice]C[-voice] (stays unchanged)
    # whereas earlier it would have been C[-voice]C[-voice], as in the rest of Slavic
    # the opposite still occurs, i.e. C[-voice][+voice] > C[+voice]C[+voice]
    word.end_rule(id='regressive voicing assimilation')
    for voiced, voiceless in word.devoice_dict.items():
        if re.search(fr'{voiceless}(?=ʲ?[ptkʦʧʨfsʃɕx])', word.form):
            word.if_inhistory(
                hist_patterns=[rf'{voiced}(?=ʲ?[ptkʦʧʨfsʃɕx])'],
                patterns=[rf'{voiceless}(?=ʲ?[ptkʦʧʨfsʃɕx])'],
                repls=[f'{voiced}'],
                description='Underlyingly voiced obstruents no longer regressively assimilate in voice'
                )
    word.set_rule(
        func=SlavicProgressiveVoicingAssimilation,
        id='progressive voicing assimilation',
        description='Progressive voicing assimilation',
        to_voiceless=False,
        immediate=True,
    )

    # /i/ merged with /ɪ/, causing preceding palatalization to be lost
    word.sub(r'ʲ(ˈ)?i', r'\1ɪ', description='/i/ merged with /ɪ/')

    # Undo some palatalization assimilation
    word.sub(r'sʲ([tn])ʲ', r's\1ʲ', description='Reversal of palatalization assimilation')

    # /ʦʲ/ hardens to /ʦ/ before other consonants
    word.sub('ʦʲ(?=[^aeɛioɔuỹˈ])', 'ʦ', description='/ʦʲ/ hardens to /ʦ/ before other consonants', uncertain=True)

    # /ɛ/ (reflex of CS <ě>) > /i/
    # > /ji/ word initially
    # > /a/ after postalveolar sibilants
    # /ɛ/ (reflex of CS <ě>) > /e/
    word.sub('ɛ', 'i', description='/ɛ/ (reflex of CS <ě>) > /i/')

    # /e, o/ > /i/ in closed syllables
    word.sub_syl(r'(ˈ?)[eo]', r'\1i', syl_type='CLOSED', illegal_coda=['b'], description='/e, o/ > /i/ in closed syllables')

    # /ɨ/ > /ɪ/
    word.sub('ɨ', 'ɪ', uncertain=True)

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
    word.sub(rf'(?<=[pbʋm])ʲ(?!ˈ?i|$|[{CONSONANTS}])', 'j', description='Palatalized labials /Bʲ/ > /Bj/')
    word.sub(r'(?<=[pbʋm])ʲ(?=$)', '', description='Palatalization lost on labials word finally')

    # Loss of palatalization before /e/
    word.sub(r'(ʲ(.))?(ʲ(.))?ʲ(ˈ)?[eɛ]', r'\2\4\5ɛ', description='Loss of palatalization before /e/')

    # Palatalization lost on /r/ word finally
    word.sub('rʲ$', 'r', description='Palatalization lost on /r/')

    # /o/ > /ɔ/
    word.sub('o', 'ɔ')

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

    return word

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
