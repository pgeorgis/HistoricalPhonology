import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from phonUtils.phonTransforms import finalDevoicing, shiftStress
from histphon.constants import consonants
from histphon.reconstruction import Lect
from transforms.CommonSlavic import CommonSlavic, TransformYers, slavic_devoice_dict

def toSouthSlavic(word, **kwargs):
    word.set_stage('South Slavic')

    # Try to access accent attribute of word, if not there then set to ""
    try:
        word.accent = word.accent
    except AttributeError:
        word.accent = ""
    #word.accent = getattr(word, 'accent', "") # TODO required for Old Church Slavonic starting point
    word.devoice_dict = getattr(word, 'devoice_dict', slavic_devoice_dict) # TODO required for Old Church Slavonic starting point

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
    word.set_rule(
        patterns=[r'([rl])([̂̌])(?!̩)', rf'([{consonants}]r)([̂̌]*[{consonants}])'],
        repls=[r'\1̩\2', r'\1̩\2'],
        description='Syllabification of /r, l/'
    )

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

    return word

def toSoutheastSlavic(word, **kwargs):
    word.set_stage('Southeast Slavic')

    # Try to access accent attribute of word, if not there then set to ""
    try:
        word.accent = word.accent
    except AttributeError:
        word.accent = ""
    #word.accent = getattr(word, 'accent', "") # TODO required for Old Church Slavonic starting point
    word.devoice_dict = getattr(word, 'devoice_dict', slavic_devoice_dict) # TODO required for Old Church Slavonic starting point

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
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing'
    )

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    # /ɤ/ between plain consonants, /e/ between palatal(ized)
    word.add_illegal_sequence(r'([ptkbdɡ])([ptkbdɡfvszmnrl]ʲ?)$', r'\1ɤ\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([fvszʃʒx])([mn]ʲ)$', r'\1e\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([fvszʃʒx])([mn])$', r'\1ɤ\2', description='Fleeting vowel epenthesis to break up consonant clusters')

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([i])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    # Mid vowels open: /ɛ, e, o/ > /æ, ɛ, ɔ/
    word.multisub(
        patterns=['ɛ', 'e', 'o'],
        repls=['æ', 'ɛ', 'ɔ'],
        description='Mid vowels open: /ɛ, e, o/ > /æ, ɛ, ɔ/'
    )
    
    # Palatalization lost except on /tʲ, dʲ, nʲ, lʲ, rʲ/
    if 'palatalization' in word.rules:
        # would not be in rules if Old Church Slavonic is starting point; rule added during Common Slavic 
        word.end_rule('palatalization')
    word.sub('(?<![tdnlr])ʲ', '', description='Palatalization lost except on /tʲ, dʲ, nʲ, lʲ, rʲ/')

    return word

def toBulgarian(word, **kwargs):
    word.set_stage('Bulgarian')

    # Strong yers /ĭ, ŭ/ > /ɤ~e/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='ɤ', strong_front='ɤ', type='ALL', description='Strong yers /ĭ, ŭ/ > /ɤ/')

    # /ʣ/ > /z/
    word.sub('ʣ', 'z')

    # Loss of palatalization
    word.multisub(
        patterns=['ʲ(?!ˈæ|j)', 'ʲj'],
        repls=['', 'ʲ'],
        description='Loss of palatalization except before stressed yat <ě> or /j/'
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

    # /C(ʲ)æ/ > /Cʲa/ in stressed syllables, unless followed by a front vowel in next syllable
    word.sub(r'ʲ?ˈæː?(?=([^aeɛioɔuˈ]ʲ?)+($|[^eɛiʲ]))', r'ʲˈa', description='/C(ʲ)æ/ > /Cʲa/ in stressed syllables, unless followed by a front vowel in next syllable: ě > a')

    # Remaining /æ/ merged with /ɛ/
    word.sub('æ', 'ɛ', description='Remaining /æ/ merged with /ɛ/')
    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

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

    return word

def toMacedonian(word, **kwargs):
    word.set_stage('Macedonian')

    # Syllabification of /r, l/ between consonants, or after a consonant word finally
    word.set_rule(patterns=[r'([^aæeɛiɨɪoɔɤũː̀́̂̌̆])([lɫr])(ʲ)?(?=$|[^ˈaæeɛiɨɪoɔɤũːʲ̩̝])'], repls=[r'\1\2̩'], description='Syllabification of /r, l/')

    # Strong yers /ĭ, ŭ/ > /ɔ/
    # type='ALL' because weak yers were already lost
    #word.transform(TransformYers, strong_back='ɔ', strong_front='ɔ', type='ALL', description='Strong yers /ĭ, ŭ/ > /o/')
    word.multisub(
        patterns=['rˈ[iu]̆', '[iu]̆(?!r)', '[iu]̆'],
        repls=['r', 'ɔ', ''],
        description='Strong yers /ĭ, ŭ/ > /ɔ/ or deleted'
    )

    # /ɤ/ merged with /a/
    word.multisub(
        patterns=[r'([aeɛiɨɪoɔɤu])([^aeɛiɨɪoɔɤu]*)ɤ'],
        repls=[r'\1\2\1'],
        description='/ɤ/ harmonizes to preceding vowel'
    )
    word.sub('ɤ', 'a', description='/ɤ/ merged with /a/ elsewhere')
    # /æ/ merged with /ɛ/
    word.sub('æ', 'ɛ', description='/æ/ merged with /ɛ/')
    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

    # Loss of palatalization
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

    return word

def toSouthwestSlavic(word, **kwargs):
    word.set_stage('Southwest Slavic')

    # /ɨ/ > /i/
    word.sub('ɨ', 'i', description='/ɨ/ > /i/')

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
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ʤ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing'
    )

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

def toShtokavianChakavian(word, **kwargs):
    word.set_stage('Štokavian-Čakavian')

    # Denasalization: /ẽ, õ/ > /eː, uː/
    word.sub(r'ẽ([̀́̂̌])?ː?', r'e\1ː', description='Denasalization: /ẽ/ > /eː/')
    word.sub(r'õ([̀́̂̌])?ː?', r'u\1ː', description='Denasalization: /õ/ > /uː/')

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    word.set_rule(
        patterns=[r'([ptkbdɡ])([ptkbdɡfvszmnrlɲʎ]ʲ?)$', r'([fvszʃʒx])([mnlrɲʎ]ʲ?)$'],
        repls=[r'\1a\2', r'\1a\2'],
        description='Fleeting vowel epenthesis to break up consonant clusters'
    )

    # /ə/ > /a, ∅/
    word.sub('ə(?![̂̌]*r)', 'a', description='Strong yer reflex /ə/ > /a/')
    word.sub(r'ə([̂̌]*)r', r'r\1', description='Strong yer reflex /ə/ deleted before /r/')

    if word.accent == 'NEOACUTE':
        word.sub_nsyl('([̂̌])ː', r'\1', n_syl=1, op='>', description='Neoacute accent shortened in polysyllabic words')

    # /lC/ > /wC/ in syllable coda
    word.sub_syl(f'l(?=[{consonants}])', 'w', description='/lC/ > /wC/ in syllable coda')

    # /Vw/ > /uː/
    word.set_rule(patterns=[rf'[aəiou]([̂̌])ː?w(?=[{consonants}])'], repls=[r'u\1ː'], immediate=True, description='/VwC/ > /uːC/')

    # Falling tones added to unaccented monosyllabic words
    word.sub_nsyl(r'(?<![̀́̂̌])([aeɛiou̩]̃?)(?!.*[̀́̂̌])', r'\1̂', n_syl=1, op='=', description='Falling tones added to unaccented monosyllabic words')

    return word


def toChakavian(word, **kwargs):
    word.set_stage('Čakavian')
    
    # All rising accents become falling
    # Except in monosyllabic(?) (neo)acute accented words
    if word.accent in {'NEOACUTE', 'ACUTE'}:
        word.sub_nsyl('̌', '̂', n_syl=1, op='>', description='(Neo)acute rising tones become falling in polysyllabic words')
    elif word.accent != 'ACUTE':
        word.sub('̌', '̂', description='All rising accents become falling except in acute accented words')

    # Post-accentual length is lost
    word.sub(r'([̂̌].{2,})ː', r'\1', description='Post-accentual length is lost')

    # /ʎ/ depalatalizes to /l/
    word.sub('ʎ', 'l', description='/ʎ/ depalatalizes to /l/')

    # Final in unaccented syllables /m/ > /n/
    word.sub('(?<![̂̌ː])m$', 'n', description='Final /m/ > /n/')

    # Ikavian: /ɛ/ > /i/
    word.sub('ɛ', 'i', description='Ikavian: /ɛ/ > /i/')

    # Cluster reduction
    word.sub(r'([bptdkɡ][̥̊]*)?([ʧtd])([bptdkɡ][̥̊]*)?', r'\2', description='Cluster reduction')

    # Final obstruent devoicing
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ʤ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing'
    )
    
    # /l/ lost in syllable coda following /o, u/
    word.sub_syl(r'([uo][̂̌]?)ː?l$', r'\1ː', syl_type="CLOSED", description="/l/ lost in syllable coda following /o, u/")

    return word

def toShtokavian(word, regions=[], **kwargs):
    word.set_stage('Štokavian')

    # /c/ > /ʨ/
    word.sub('c', 'ʨ')

    # /ʧ/ > /ʦ/ before /r/ (shared with Macedonian)
    word.set_rule(patterns=['ʧr'], repls=['ʦr'], description='/ʧ/ > /ʦ/ before /r/')

    # Neo-Štokavian accent retraction/shift
    # Step 1: Loss of pitch distinction, all rising accents become falling
    word.sub('̌', '̂', description='Neo-Štokavian shift: Loss of pitch distinction, all rising accents become falling')
    # Step 2: All non-initial accents are shifted backwards one syllable and become rising
    word.sub(r'([aeɛiou̩])(.+)̂', r'\1̌\2', description='Neo-Štokavian shift: non-initial accents are retracted and become rising')

    # Final /w/ is fully vocalized to /o/
    word.set_rule(patterns=['w$'], repls=['o'], description='Word-final /w/ vocalized to /o/')

    # /l/ > /w/ in syllable coda, unless preceded by /ɛ/
    word.set_rule(patterns=[r'([aeɛəiou].*)l(?=.*$)'], repls=[r'\1w'], syl_type='CLOSED', exception=[r'(je|ɛ)[̂̌]?ː?w'], description='/l/ > /w/ in syllable coda')

    # # /lj, nj/ sequences will be merged with /ʎ, ɲ/ if not part of a long diphthong
    # word.set_rule(
    #     patterns=['(?<!^)lj(?!e[̀́̂̌]?ː)', '(?<!^)nj(?!e[̀́̂̌]?ː)'],
    #     repls=['ʎ', 'ɲ'],
    #     description='/lj, nj/ sequences merged with /ʎ, ɲ/'
    # )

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

    # /l/ lost in syllable coda following /o, u/
    word.sub_syl(r'([uo][̂̌]?)ː?l$', r'\1ː', syl_type="CLOSED", description="/l/ lost in syllable coda following /o, u/")

    return word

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
    innovations = [toSouthwestSlavic, toShtokavianChakavian, toChakavian]
)

Shtokavian = Lect(
    name = 'Štokavian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toShtokavianChakavian, toShtokavian]
)

StandardCroatian = Lect(
    name = 'Standard Croatian',
    ancestor = Shtokavian,
    innovations = [toCroatian] # TODO change to region
)

StandardSerbian = Lect(
    name = 'Standard Serbian',
    ancestor = Shtokavian,
    innovations = [toSerbian] # TODO change to region
)

OldChurchSlavonic = Lect(
    name = 'Old Church Slavonic',
    ancestor = ProtoSouthSlavic,
    innovations = [toSoutheastSlavic]
)

Bulgarian = Lect(
    name = 'Bulgarian',
    ancestor = OldChurchSlavonic,
    innovations = [toBulgarian]
)

Macedonian = Lect(
    name = 'Macedonian',
    ancestor = OldChurchSlavonic,
    innovations = [toMacedonian]
)