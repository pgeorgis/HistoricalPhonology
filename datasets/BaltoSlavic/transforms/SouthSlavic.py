import re

from transforms.EarlySlavic import (ACUTE_ACCENT, CIRCUMFLEX_ACCENT,
                                    NEOACUTE_ACCENT, NEOCIRCUMFLEX_ACCENT,
                                    SHORT_ACCENT, CommonSlavic, HavliksLaw,
                                    SlavicFinalObstruentDevoicing,
                                    TransformYers,
                                    setRegressiveVoicingAssimilation, yerLoss)
from transforms.regions import (Bulgaria, Croatia, Macedonia, NorthwestCroatia,
                                Serbia, Slovenia)

from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, DEFINITE_TAG,
                                OBSTRUENTS, PLOSIVES, SONORANTS, VERB_TAG,
                                VOICED_CONSONANTS, VOWELS, PREPOSITION_TAG)
from histphon.reconstruction import Dialect, Lect, Reflex
from phonUtils.phonUtils.phonTransforms import shiftAccent, shiftStress


def toSouthSlavic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('South Slavic')

    # Liquid metathesis: /oRC/ > /RoC/ in circumflex/short (falling) syllables
    if word.accent in (CIRCUMFLEX_ACCENT, SHORT_ACCENT):
        word.sub(rf'^(ô)(ː?)([rl])([^{VOWELS}̃])', r'\3ɑ̂\2\4', description='Liquid metathesis in circumflex syllables: /ôRC/ > /Rɑ̂C/')

   # Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/
    word.multisub(
        patterns=[
            rf'([^{VOWELS}̃])([eɛaɑ])([̀́̂̌]?)ː?([rl]ʲ)([^{VOWELS}̃])',
            rf'([^{VOWELS}̃])([eɛaɑ])([̀́̂̌]?)ː?([rl])([^ʲ{VOWELS}̃])',
            rf'([^{VOWELS}̃])([o])([̀́̂̌]?)ː?([rl]ʲ)([^{VOWELS}̃])',
            rf'([^{VOWELS}̃])([o])([̀́̂̌]?)ː?([rl])([^ʲ{VOWELS}̃])',
            ],
        repls=[
            r'\1\4\2\3ː\5',
            r'\1\4\2\3ː\5',
            r'\1\4ɑ\3ː\5',
            r'\1\4ɑ\3ː\5'
            ],
        description='Liquid metathesis and vowel lengthening in medial syllables: /CVRC/ > /VRVːC/'
    )

    # /kʲ, ɡʲ/ > /ʦ, ʣ/
    word.sub('kʲ', 'ʦ')
    word.sub('ɡʲ', 'ʣ')

    # Syllabification of /r, l/
    word.set_rule(
        patterns=[
            r'([rl])([̂̌])(?!̩)',
            rf'([{CONSONANTS}]r)([̂̌]*[^̩ˈ̀́̂̌ʲj{VOWELS}])',
            rf'([{CONSONANTS}])([lɫr])(ʲ)?(ː?)(?!j)(?=[{CONSONANTS}])',
        ],
        repls=[r'\1̩\2', r'\1̩\2', r'\1\2̩\4'],
        description='Syllabification of /r, l/'
    )

    # Pretonic short /e/ is deleted after palatals
    # Except where this would produce an illegal sequence (stricter than in West Slavic)
    word.sub('([ʧɲʎcɟ]ʲ?)e(?=[^ː̃].*[̀́̂̌ː])', r'\1', exception=['[ʧɲʎcɟ]ʲ?[pbtdkɡcɟ]ʲ?', '([^aeɛioɔuỹ̀́̂̌ː̆ʲ]ʲ?){3,}'], description='Pretonic /e/ is deleted after palatal consonants')


    # Simplification of consonant clusters
    # /tl, dl/ > /l/
    # /ʒʤ/ > /ʒd/
    word.multisub(
        patterns=['[td]l', 'ʒʤ'],
        repls=['l', 'ʒd'],
        description='Simplification of consonant clusters')

    # Initial <jь> > /i/
    word.sub(rf'^jĭ', 'i', description='Initial <jь> > /i/')

    # (irregularity) Dissimilation <ťȗďь> to <tȗďь> [FOREIGN]
    # occurs in all South Slavic except (modern) Bulgarian
    if not word.in_region(Bulgaria) or word.in_region(Macedonia):
        word.add_irregularity(
            etyma=['tɑu̯tɑː', 'cuːɟĭ̌jĭ'],
            patterns=['c'],
            repls=['t'],
            description='/c/ dissimilates to /t/ when palatal follows in next syllable'
        )

    return word

def toSoutheastSlavic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Southeast Slavic')

    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː, ɯː/
    # Pitch accent shifts to preceding vowel
    word.multisub(
        patterns=[
            rf'([{VOWELS}][̆̃]?[̂̌]?)(ː?)([^ː̂̌{VOWELS}]*)ĭ([̂̌])*j([iu]̆)',
            rf'([{VOWELS}][̆̃]?[̂̌]?)(ː?)([^ː̂̌{VOWELS}]*)ŭ([̂̌])*j([iu]̆)',
        ],
        repls=[
            r'\1\4\2\3ɪj',
            r'\1\4\2\3ɯj',
        ],
        description='Contraction of diphthongs with strong yers /ĭjĭ, ŭjĭ/ > /ɪj, ɯj/'
    )

    # Loss of weak yers /ĭ, ŭ/
    # Pitch accent from lost yer moves to next possible syllable nucleus
    word.transform(yerLoss, type='WEAK', description='Loss of weak yers /ĭ, ŭ/ > ∅')

    # Pitch accent shifts to second syllable in circumflex/short accented words ending in /e, o/ (neuter words?)
    if word.accent in (CIRCUMFLEX_ACCENT, SHORT_ACCENT) and re.search('[eo]$', word.form): # long falling pitch
        word.sub_nsyl(r'̂([^aeɛəioɔu]*)([aeɛioɔu])(ː?)([^aeɛəioɔu]*)(?!.*[aeɛəioɔu])', r'\1\2̂\4', n_syl=2, op='>=',
            description='Falling pitch accents shift to second syllable in words ending in /e, o/: /V̂V/ > /VV̂/')

    # Pitch accent becomes stress accent
    word.sub(r'(.̩?)([̃̆])?([̀́̂̌])', r'ˈ\1\2', description='Pitch accent becomes stress accent')

    # Unaccented words acquire stress on penultimate syllable
    if not re.search(r"[̂̌́̀ˈ]", word.form):
        word.transform(shiftStress, n_syl=-2, description='Unaccented words acquire stress on penultimate syllable')

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # Proto-Slavic yat attracts stress, except away from stressed /a/
    word.sub(r'ɛ(.*)ˈ(?!ɑ)', r'ˈɛ\1', description='Stress is attracted to reflex of Proto-Slavic yat <ě>')


    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(rf'([i])(([̀́̂̌])?[^ˈ{VOWELS}̃̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    # Mid vowels open: /ɛ, e, o/ > /æ, ɛ, ɔ/
    word.multisub(
        patterns=['ɛ', 'e', 'o'],
        repls=['æ', 'ɛ', 'ɔ'],
        description='Mid vowels open: /ɛ, e, o/ > /æ, ɛ, ɔ/'
    )

    # Stressed /ɑ/ > /æ/ after palatalized consonants
    word.sub(r'ʲˈɑ', r'ʲˈæ', description='Stressed /ɑ/ > /æ/ after palatalized consonants')
    
    # Palatalization lost except on /tʲ, dʲ, nʲ, lʲ, rʲ/
    word.multisub(
        patterns=[
            'ʲj',
            r'(?<=[tdnlr])ʲ(?!ˈ[ɑɔouʊɯ])',
            r'(?<![tdnlr])ʲ',
            r'([^ɑɔouʊɯ̃]̃?)c$',
        ],
        repls=['ʲ', '', '', r'\1t'],
        description='Palatalization lost except on /tʲ, dʲ, nʲ, lʲ, rʲ/ before back vowels'
    )
    
    word.set_stage("Old Church Slavonic / Old Bulgarian")

    # Yer + liquid becomes syllabic liquid
    word.sub(r'[iu]̆([lɫr])', r'\1̩', description='Yer + liquid becomes syllabic liquid') 
    # Syllabification of /r, l/ between consonants, or after a consonant word finally
    word.set_rule(patterns=[rf'([^{VOWELS}̃ː̀́̂̌̆])([lɫr])(ʲ)?(?=$|[^ˈ{VOWELS}̃ːʲ̩̝])'], repls=[r'\1\2̩'], description='Syllabification of /r, l/')
    
    # Reamining strong yers /ĭ, ŭ/ > /ɪ, ʊ/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='ʊ', strong_front='ɪ', type='ALL', description='Strong yers /ĭ, ŭ/ > /ɪ, ʊ/')

    # Liquid metathesis of strong yers: CYLC > CLYC
    word.sub(rf'([{OBSTRUENTS}]ʲ?)(ˈ?([ɪʊ]|[iu]̆))([rlɫ]ʲ?)([^{VOWELS}̃])', r'\1\4\2\5', description='Liquid metathesis of strong yers: CYLC > CLYC')

    # /ʃʧ/ > /ʃt/
    word.sub('ʃʧ', 'ʃt', description='/ʃʧ/ > /ʃt/')

    if word.in_region(Bulgaria) and not word.in_region(Macedonia):
        # /c/ > /ʧ/ > /ʃt/
        word.sub('c', 'ʃt', description='/c/ > /ʧ/ > /ʃt/')
        # /ɟ/ > /ʒd/
        word.sub('ɟ', 'ʒd')

    return word


def toMiddleBulgarian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Middle Bulgarian')

    # Set regressive voicing assimilation constraint
    word = setRegressiveVoicingAssimilation(word)

    # Vowel denasalization
    word.sub(r'([eɛ])̃', r'\1', description='Vowel denasalization: /ɛ̃/ > /ɛ/')
    word.sub('[oɔ]̃', 'ɤ', description='Vowel denasalization: /ɔ̃/ > /ɤ/')

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    word.multisub(
        patterns=[
            r'([ptkbdɡ])([ptkbdɡfvszmnɲrl]ʲ?)$',
            r'([fvszʃʒx])([mnɲ]ʲ)$',
            r'([fvszʃʒx])([mnɲkɡ])$',
            r'([m])([kɡ]l)',
        ],
        repls=[
            r'\1ə\2',
            r'\1ə\2',
            r'\1ə\2',
            r'\1ə\2'
        ],
        description='Fleeting vowel epenthesis to break up consonant clusters'
    )
    # /ə/ > /ɛ/ between coronal and nasal
    # elsewhere /ə/ > /ɤ/
    word.sub(r'([tdsz])ə([nm])', r'\1ɛ\2', description='/ə/ > /ɛ/ between coronal and nasal')
    word.sub('ə', 'ɤ')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # Initial /je~jɛ/ > /e~ɛ/
    word.sub(r'^j(ˈ?)([eɛ])', r'\1\2', description='Initial /je~jɛ/ > /e~ɛ/')

    # Addition of /j/ before word-initial /a/
    word.sub('^(ˈ?)a', r'j\1a', description='Addition of /j/ before word-initial /a/')

    # /Cʎ/ > /Cʲj/
    word.sub(rf'(?<=[{CONSONANTS}])(lʲ|ʎ)', 'ʲj', description='/Cʎ/ > /Cʲj/')

    # Cluster reduction
    word.multisub(
        patterns=['ʧ[ɫl]'],
        repls=['ʧ'],
        description='Cluster reduction'
    )
    # /ʧt/ > /ʃt/
    word.sub('ʧt', 'ʃt')

    # Final devoicing
    word.set_rule(
        func=SlavicFinalObstruentDevoicing,
        phones=['b', 'd', 'ɟ', 'ɡ', 'ʤ', 'v', 'z', 'ʒ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing'
    )

    # /ɯ/ > /ɨ/ > /i/
    word.sub('[ɯɨ]', 'i', description='/ɯ/ > /ɨ/ > /i/')
    # Loss of infinitive
    if word.is_pos(VERB_TAG):
        word.sub('ti$', '', description='Loss of verbal infinitive')
    # Definite /-ɯ/ adjectives fuse with postpositional definite article
    if word.is_pos(ADJECTIVE_TAG):
        word.sub(r'([iɯɪ])j$', r'ijɤt', description='Definite adjectives fuse with postpositional definite article <-ът>') 

    return word


def toBulgarian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Modern Bulgarian')

    # Strong yer reflexes /ɪ, ʊ/ > /ɛ, ɤ/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['ɛ', 'ɤ'],
        description='Strong yer reflexes /ɪ, ʊ/ > /ɛ, ɤ/'
    )
    # /ʣ/ > /z/
    word.sub('ʣ', 'z')

    # Loss of word-final palatalization
    word.multisub(
        patterns=['ʲ$', 'ɲ$', 'ʎ$'],
        repls=['', 'n', 'l'],
        description='Loss of word-final palatalization'
    )

    # Loss of palatalization
    word.multisub(
        patterns=['ʲ(?!ˈæ|j)', 'ʲj'],
        repls=['', 'ʲ'],
        description='Loss of palatalization except before stressed yat <ě> or /j/'
    )

    # /C(ʲ)æ/ > /Cʲa/ in stressed syllables, unless followed by a front vowel in next syllable
    word.sub(r'ʲ?ˈæː?(?=([^aeɛioɔuˈ]ʲ?)+($|[^eɛiʲ]))', r'ʲˈa', description='/C(ʲ)æ/ > /Cʲa/ in stressed syllables, unless followed by a front vowel in next syllable: ě > a')

    # Remaining /æ/ merged with /ɛ/
    word.sub('æ', 'ɛ', description='Remaining /æ/ merged with /ɛ/')

    # /ɲ, ʎ/ merged with /n(ʲ), l(ʲ)/
    word.multisub(
        patterns=['ɲ', 'ʎ'],
        repls=['nʲ', 'lʲ'],
        description='/ɲ, ʎ/ merged with /nʲ, lʲ/'
    )

    # /k, ɡ/ > /c, ɟ/ before /i/
    word.multisub(
        patterns=['kʲ?(?=ˈ?i)', 'ɡʲ?(?=ˈ?i)'],
        repls=['c', 'ɟ'],
        description='/k, ɡ/ > /c, ɟ/ before /i/'
    )

    # Loss of remaining palatalization except before back vowels
    word.sub('ʲ(?!ˈ?[aoɔu])', '', description='Loss of remaining palatalization except before back vowels')

    # /l/ darkening
    word.set_rule(
        patterns=['l(?!ˈ?[ʲɛei])', 'lʲ?$', 'ɫʲ', 'ɫ(?=ˈ?[ʲɛei])'],
        repls=['ɫ', 'ɫ', 'lʲ', 'l'],
        description='/l/ is dark when not palatalized or preceding front vowels, light otherwise'
    )

    # /ɤ/ inserted before syllabic liquids
    word.sub(r'([rlɫ])̩', r'ɤ\1', description='/ɤ/ inserted before syllabic liquids')
    # Vowel epenthesis between liquid and final voiced consonant
    word.multisub(
        patterns=[rf'([lɫ])([{VOICED_CONSONANTS}][ʲ̥̊]*)$', rf'([r])([nm][ʲ̥̊]*)$'],
        repls=[r'\1ɛ\2', r'\1ɛ\2'],
        description='Vowel epenthesis between liquid and final voiced consonant'
    )

    # Liquid metathesis of /ɤ/ before consonant clusters: CVLCC > CLVCC
    word.sub(
        rf'([{OBSTRUENTS}]ʲ?)(ˈ?ɤ)([rlɫ]ʲ?)([{CONSONANTS}][̥̊ʲ]*[{CONSONANTS}])',
        r'\1\3\2\4',
        description='Liquid metathesis of /ɤ/: CVLC > CLVC'
    )

    # Unstressed vowel reduction
    word.set_rule(
        patterns=['(?<!ˈ)[aɤ]', '(?<!ˈ)[oɔ]'], # '(?<!ˈ)ɛ'
        repls=['ɐ', 'o'], # 'ɤ'
        description='Unstressed vowel reduction: /a~ɤ, ɔ~o/ > /ɐ, o/'
    )    
    

    return word


def toMacedonian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Macedonian')

    # Definite suffix /-ɤt/ > /-ɔt/
    if word.is_morph(DEFINITE_TAG):
        word.sub('j?ɤt$', 'ɔt', description='Definite suffix /-ɤt/ > /-ɔt/')

    # /ɤ/ harmonizes to preceding vowel'
    word.multisub(
        patterns=[r'([aeɛiɨɪoɔɤu])([^aeɛiɨɪoɔɤu]*)ɤ', r'(r̩[^aeɛiɨɪoɔɤu]*)ɤ'],
        repls=[r'\1\2\1', r'\1ɔ'],
        description='/ɤ/ harmonizes to preceding vowel'
    )

    # /ɛ, ɤ/ inserted before final syllabic /r/
    # Depends on whether preceding vowel is front or back
    word.multisub(
        patterns=['([æiɛe].*)r̩$', 'r̩$'],
        repls=[r'\1ɛr', 'ɤr'],
        description='/ɛ, ɤ/ inserted before final syllabic /r/'
    )
    word.sub('r̩$', 'ɛr', description='/ɛ, ɤ/ inserted before final syllabic /r/')

    # /ɔ/ inserted before syllabic /l/
    word.sub(r'([lɫ])̩', r'ɔ\1', description='/ɔ/ inserted before syllabic /l/')

    # /l/ lost before two consonants
    word.sub(rf'l(?=[{CONSONANTS}][ʲ̥̊]*[{CONSONANTS}])', '', description='/l/ lost before two consonants')

    # Strong yer reflex /ʊ/ deleted between plosives
    word.sub(
        rf'([{PLOSIVES}][̥̊ʲ]*)ʊ([{PLOSIVES}])',
        r'\1\2',
        exception=[r'[td][kɡ][̥̊ʲ]*$'],
        description='Strong yer reflex /ʊ/ deleted between plosives'
    )

    # Remaining strong yer reflexes /ɪ, ʊ/ > /ɛ, ɔ/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['ɛ', 'ɔ'],
        description='Strong yer reflexes /ɪ, ʊ/ > /ɛ, ɔ/'
    )

    # /ɤ/ merged with /a/
    word.sub('ɤ', 'a', description='/ɤ/ merged with /a/')
    # /æ/ merged with /ɛ/
    word.sub('æ', 'ɛ', description='/æ/ merged with /ɛ/')

    # Loss of palatalization
    word.multisub(
        patterns=['ʲ', r'(^|[aeɛiɨɤoɔu])ʎ', 'ʎ'],
        repls=['', r'\1l', 'j'],
        description='Loss of palatalization'
    )

    # /ʧ/ > /ʦ/ before /r/ (shared with Shtokavian)
    word.set_rule(patterns=[r'ʧ(ˈ)?r'], repls=[r'ʦ\1r'], immediate=True, description='/ʧ/ > /ʦ/ before /r/')

    # /dj/ > /ɟ/
    word.sub('dj', 'ɟ')

    # /x/ lost or merged with /v/ in post-vocalic (back vowels only) position
    word.multisub(
        patterns=['(?<=[aou])x', '(?<![aeoiu])x'],
        repls=['v', ''],
        description='/x/ lost or merged with /v/')

    # Stress becomes fixed on penultimate syllable in 2-syllabic words, antepenultimate in 3-syllabic words
    word.transform(shiftStress, n_syl=-3, description='Stress fixed on antepenultimate syllable')

    # Unstressed /ɛ/ > /u/ before /m/
    word.sub('(?<!ˈ)ɛ(?=m)', 'u', description='Unstressed /ɛ/ > /u/ before /m/', uncertain=True)

    # /l/ darkening
    word.set_rule(
        patterns=['l(?!ˈ?[ʲɛei])', 'lʲ?$'],
        repls=['ɫ', 'ɫ'],
        description='/l/ darkening'
    )

    return word


def developNeoCircumflex(word: Reflex) -> Reflex:
    # Development of neo-circumflex accent (Slovenian and Kajkavian)
    # Short rising (acute and neoacute) syllables were converted to a long falling accent under certain conditions
    if word.accent not in (ACUTE_ACCENT, NEOACUTE_ACCENT):
        return word

    # Among other contexts:
    # - before long stem vowel
    if re.search(r"̌ː?.+?ː", word.form):
        word.accent = NEOCIRCUMFLEX_ACCENT
        word.sub(r"̌ː?", "̂ː", description='(Neo)acute accents become long falling "neo-circumflex" accent preceding long stem vowels')
    
        # Following long vowel was then shortened, and previous syllable received compensatory lengthening
        word.sub(r"(̂ː.+?)ː", r'\1', description='Long vowels following neo-circumflex accented syllables are shortened')
        
        return word
    
    # - before non-final weak yer in next syllable
    if re.search(rf"([{VOWELS}̩])̌ː?[^{VOWELS}]*[iu]̆(?!$)", word.form):
        # Identify the index of the first weak yer following the accented vowel
        segments, weak_yer_idx, _ = HavliksLaw(word.form)
        accented_vowel = re.search(rf"([{VOWELS}̩]̌ː?)", word.form).group(1)
        accented_vowel_idx = segments.index(accented_vowel)
        weak_yer_idx = [idx for idx in weak_yer_idx if idx > accented_vowel_idx]
        if not weak_yer_idx:
            return word
        weak_yer_idx = weak_yer_idx[0]
        # Check that there are no intervening syllables between the accented vowel and the next weak yer
        for idx in range(accented_vowel_idx + 1, weak_yer_idx):
            segment = segments[idx]
            if re.search(fr"[{VOWELS}̩]", segment):
                return word
        
        word.accent = NEOCIRCUMFLEX_ACCENT
        word.sub(r"̌ː?", "̂ː", description='(Neo)acute accents become long falling "neo-circumflex" accent preceding non-final weak yers in following syllable')
    
    return word


def toSouthwestSlavic(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Southwest Slavic')
    
    # Prepositions lose pitch accent
    if word.is_pos(PREPOSITION_TAG):
        word.sub('[̂̌]', '', description='Prepositions lose pitch accent')

    # /ɯ/ > /ɨ/ > /i/
    word.sub('[ɯɨ]', 'i', description='/ɯ/ > /ɨ/ > /i/')

    # /ɑ/ > /a/ (unsure when)
    word.sub('ɑ', 'a')

    # Addition of /j/ before word-initial /a/
    word.sub('^(ˈ?)a', r'j\1a', description='Addition of /j/ before word-initial /a/')

    # Set regressive voicing assimilation constraint
    word = setRegressiveVoicingAssimilation(word)

    # Old acute accent shortened in all of Southwest Slavic
    if word.accent == ACUTE_ACCENT:
        word.sub('([̂̌])ː', r'\1', description='Old acute accent shortened')

    # Neo-circumflex in Slovenian and Kajkavian
    # Short rising (acute and neoacute) syllables were converted to a long falling accent under certain conditions
    if word.in_region(Slovenia, NorthwestCroatia):
        word = developNeoCircumflex(word)

    # Loss of weak yers /ĭ, ŭ/
    # Pitch accent from lost yer moves to next possible syllable nucleus
    word.transform(yerLoss, type='WEAK', description='Loss of weak yers /ĭ, ŭ/ > ∅')

    # Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː/
    # Pitch accent shifts to preceding syllabic unit
    # If preceding syllabic unit is a liquid or /a/, it is lengthened
    word.multisub(
        patterns=[
            rf'(([lɫr]̩|[a])[̂̌]?)ː?([^ː̂̌{VOWELS}]*)[iu]̆([̂̌])*j([iu]̆)?',
            rf'([{VOWELS}]̃?[̂̌]?)(ː?)([^ː̂̌{VOWELS}]*)[iu]̆([̂̌])*j([iu]̆)?',
        ],
        repls=[
            r'\1\4ː\3iː',
            r'\1\4\2\3iː',
        ],
        description="Contraction of diphthongs with strong yers /ĭj, ŭj/ > /iː/"
    )

    # Fleeting vowel epenthesis to break up word-final consonant clusters
    word.add_illegal_sequence(r'([ptkbdɡ])([ptkbdɡfvszmnɲrlʎ]ʲ?)$', r'\1ə\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([fvszʃʒx])([mnkɡlʎ]ʲ?)$', r'\1ə\2', description='Fleeting vowel epenthesis to break up consonant clusters')
    word.add_illegal_sequence(r'([m])([kɡ]l)', r'\1ə\2', description='Fleeting vowel epenthesis to break up consonant clusters')

    # Old short accent lengthened and merged with circumflex in non-final syllables
    if word.accent == SHORT_ACCENT and re.search(rf"[̂̌](?=.*[{VOWELS}̩])", word.form):
        word.accent = CIRCUMFLEX_ACCENT
        word.sub('(?<!ː)[̂̌](?!ː)', '̂ː', description='Old short accent lengthens and merges with long circumflex accent in non-final syllables')
    # elif word.accent == SHORT_ACCENT:
    #     word.accent = CIRCUMFLEX_ACCENT
    #     word.sub('[̂̌]', '̂', description='Old short accent merges with circumflex accent')
    # Circumflex accent lengthens in monosyllabic words
    if word.accent == CIRCUMFLEX_ACCENT:
        word.sub_nsyl('(?<!ŭ)([̂̌])(?!ː)', r'\1ː', n_syl=1, op='=', description='Circumflex accent lengthens in monosyllabic words')

    # Final /e/ raises if preceding syllable has /i/ or /ɨ/
    word.sub(r'([i])(([̀́̂̌])?[^ˈaeɛiɨoɔŭ̀́̂̌]*)e$', r'\1\2\1', description='Final /e/ raises to /i/ if preceding syllable also has /i/')

    # Strong yers /ĭ, ŭ/ > /ə/
    # type='ALL' because weak yers were already lost
    word.transform(TransformYers, strong_back='ə', strong_front='ə', type='ALL', description='Strong yers /ĭ, ŭ/ > /ə/')

    if word.accent == 'ACUTE':
        word.sub('([̂̌])ː', r'\1', description='Old acute accent shortened')

    # Medial /rʲ/ > /rj/
    word.sub(rf'(?<!^)rʲ(?![̩iəɛ]|[{CONSONANTS}]|$)', 'rj', description='Medial /rʲ/ > /rj/')
    word.sub('ʲ', '', description='Loss of palatalization')

    # /ʣ/ > /z/
    word.sub('ʣ', 'z')

    # /v/ > /ʋ/
    word.sub('v', 'ʋ')

    return word

def toSlovenian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Alpine Slavic') # c. 1200
    word.set_stage('Slovenian')

    # Unaccented words acquire stress on penultimate syllable
    if not re.search(r"[̂̌́̀ˈ]", word.form):
        word.transform(shiftAccent, n_syl=-2, accent_ch='̂', description='Unaccented words acquire falling tone on penultimate syllable')

    # Strong yers /ĭ, ŭ/ > /e, o/
    # type='ALL' because weak yers were already lost
    # word.transform(TransformYers, strong_back='e', strong_front='e', type='ALL', description='Strong yers /ĭ, ŭ/ > /e/')

    # /ɛ/ > /æ/
    word.sub('ɛ', 'æ', description='/ɛ/ from yat <ě> > /æ/')

    # /c/ > /ʧ/
    word.sub('c', 'ʧ')
    # /ɟ/ > /j/
    word.sub('ɟ', 'j')
    
    # Syllabic /r̩, l̩/ > /ər, əl/
    word.multisub(
        patterns=[r'r̩([̀́̂̌]?)', r'l̩([̀́̂̌]?)'],
        repls=[r'ə\1r', r'ə\1l'],
        description='Syllabic /r̩, l̩/ > /ər, əl/'
    )

    # Vowel denasalization: /õ, ẽ/ > /o, e/
    word.sub(r'õ([̀́̂̌])?', r'o\1', description='Vowel denasalization: /õ/ > /o/')
    word.sub(r'ẽ([̀́̂̌])?', r'e\1', description='Vowel denasalization: /ẽ/ > /e/')

    # Slovene "progressive accent shift":
    # - word-initial falling tone (short or circumflex) shifted one syllable to the right e.g. *sě̑no / prȍso > *sěnȏ / prosȏ 
    # - previously accented syllable became short, while the newly accented syllable was lengthened and received a falling intonation
    # - in monosyllables (whether due to loss of a yer or original), the rightward shift was blocked and the falling accent was lengthened without movement
    # As a result of these shifts, the distinction between short and circumflex accent was eliminated entirely in Slovene, with all falling accents being automatically long.
    if word.accent in (SHORT_ACCENT, CIRCUMFLEX_ACCENT): # falling pitch
        word.sub_nsyl(
            rf"(^[^{VOWELS}]*[{VOWELS}]̆?)̂ː?([^{VOWELS}]+[{VOWELS}])ː?",
            r"\1\2̂ː", 
            n_syl=2,
            op='=',
            exception=[r'əː?[̂̌]'],
            description='Slovene progressive accent shift: Initial falling tone (short or circumflex) shifts one syllable to the right, lengthening the next syllable and shortening the originally accented syllable'
        )
        word.sub_nsyl(r"̂ː?", "̂ː", n_syl=1, op='=', description='Monosyllabic short/circumflex-accented words are lengthened')
    word.sub(r'ə([̂̌́̀])ː', r'a\1ː', description='/əː/ > /aː/')

    # Shift from final short vowel (old acute or short neoacute) 
    # to the unstressed long vowel before it, e. g. *svě̄t́à → *svě́t́a (now svẹ̑ča)
    # Following syllable stayed short and the preceding syllable became long rising
    if word.accent in (ACUTE_ACCENT, NEOACUTE_ACCENT, SHORT_ACCENT):
        word.sub(
            rf"([{VOWELS}]̃?)(ː)?([^{VOWELS}]+)([{VOWELS}]̃?)̌([^{VOWELS}]*)$",
            r"\1̌\2\3\4\5",
            description='Old acute, short neoacute, and short accents shift from final syllable onto preceding syllable'
        )

    # Post-tonic short /e/ > /ə/ in non-final position
    # (non-mobile paradigm only)
    # TODO Needed for <mẹ̑səc> and <kámən> but not in <jélen>, but unsure if it makes sense to restrict to only neocircumflex
    if word.accent == NEOCIRCUMFLEX_ACCENT:
        word.sub('([̀́̂̌].*)e(?![̂̌̀́ː]|$)', r'\1ə', description='Post-tonic short /e/ > /ə/ in non-final position of non-mobile paradigm')

    # /l/ vocalizes to /w/ in syllable coda
    word.sub_syl(rf'([{VOWELS}].*)l(?=.*$)', r'\1w', syl_type='CLOSED', description='/l/ vocalizes to /w/ in syllable coda')
    # /a/ > /ɔ/ before /w/
    word.sub(r'a([̂̌]ː?)w', r'ɔ\1w', description='/a/ > /ɔ/ before /w/')
    # Accented /əw/ > /ɔw/
    word.sub(r'ə([̂̌])w', r'ɔ\1w', description='Accented /əw/ > /ɔw/', uncertain=True)

    # # c. 14th century: all non-final rising accents became long, thus merging with the existing long neoacute
    # if word.accent in (ACUTE_ACCENT, NEOACUTE_ACCENT):
    #     word.sub(rf'̌ː?(?=.*[{VOWELS}̩])', '̌ː', description='Non-final rising accents lengthen')

    # # 15th century: accent retracted from word-final short syllables (old acute or short)
    # # onto the unaccented /e/ or /o/ before it, except onto prefixes and clitics
    # # e.g. *ženȁ → *žèna, but not in *pogrȅb (po- + grȅb)
    # # Newly accented syllable was initially short, but most dialects have subsequently lengthened it
    # # Standard Slovene: realised as long acute (žéna).
    # if word.accent in (SHORT_ACCENT, ACUTE_ACCENT):
    #     word.sub(
    #         rf"([eoɛɔ]̃?)([^{VOWELS}]+)([{VOWELS}]̃?)̌ː?$",
    #         r"\1̌\2\3",
    #         description='Old acute and short rising accents shift from final syllable onto preceding long syllable and shorten'
    #     )

    # Short stressed /ɛ, e/ neutralized to /ɛ/, /ɔ, o/ to /ɔ/
    word.multisub(
        patterns=[r'([ɛe])([́̂̌̀])(?!ː)', r'([ɔo])([́̂̌̀])(?!ː)'],
        repls=[r'ɛ\2', r'ɔ\2'],
        description='Short stressed /ɛ, e/ neutralized to /ɛ/, /ɔ, o/ to /ɔ/'
    )

    # /æ/ reflex of yat <*ě> > /e/
    word.sub('æ', 'e', description='/æ/ reflex of yat <*ě> > /e/')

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
    

    # Loss of vowel length distinction in unaccented syllables
    word.set_rule(
        patterns=['(?<![̀́̂̌])ː'], 
        repls=[''],
        description='Loss of vowel length distinction in unaccented syllables'
    )
    # All non-final accented syllables lengthen
    word.set_rule(
        patterns=[rf"([{VOWELS}][̂̌́̀])ː?(?=.*[{VOWELS}̩])"], 
        repls=[r'\1ː'],
        exception=['ə[̂̌́̀]?ː'],
        description='All non-final accented syllables lengthen'
    )

    # All other short accented syllables take circumflex accent
    if re.search('̌(?!ː)', word.form):
        word.accent = CIRCUMFLEX_ACCENT
        word.sub('̌(?!ː)', '̂',
                 exception=[
                     rf'ə̂r(?![{VOWELS}])', # tautosyllabic /ər/ considered long and distinguishes the tones
                     r'ə̂', # only schwa can take short rising accent
                 ],
                 description='All short accented syllables take circumflex accent'
        )
    # Subsequent lengthening of accented vowels before coda /wC/
    word.sub_syl(rf'([{VOWELS}][̂̌́̀])w(?=[{CONSONANTS}])', r'\1ːw', syl_type='ALL', description='Lengthening of accented vowels before coda /wC/')

    # Rising tone realized as low pitch accent
    word.sub(r"̌", "̀", description='Rising tone realized as low pitch accent')
    # Falling tone realized as high pitch accent
    word.sub(r"̂", "́", description='Falling tone realized as high pitch accent')

    # Final obstruent devoicing
    word.set_rule(
        func=SlavicFinalObstruentDevoicing,
        phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ʤ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing'
    )

    # /nʲ~ɲ, lʲ~ʎ/ > /n(j), l(j)/
    # /lj, nj/ medially
    word.multisub(
        patterns=['(ɲ|nʲ)(?=$)', 'ɲ|nʲ', '(?<=^)ʎ|lʲ', '(ʎ|lʲ)(?=$)', 'ʎ|lʲ'],
        repls=['n', 'nj', 'l', 'l', 'lj'],
        description='/nʲ~ɲ, lʲ~ʎ/ > /n(j), l(j)/')
    
    # /rj/ > /r/ except intervocalically
    word.sub(
        'rj',
        'r',
        exception=[fr'([{VOWELS}̀́̂̌ː])r(?=[{VOWELS}])'],
        description='/rj/ > /r/ except intervocalically'
    )

    # Cluster reduction
    word.multisub(
        patterns=[r'(ʒ̊?)d̥?'],
        repls=[r'\1'],
        description='Cluster reduction'
    )

    return word

def toKajkavian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Kajkavian')

    # Vowel denasalization: /õ, ẽ/ > /ɔː, ɛː/
    word.sub(r'o([̀́̂̌])?̃', r'o\1ː', description='Vowel denasalization: /õ/ > /ɔː/')
    word.sub(r'e([̀́̂̌])?̃', r'ɛ\1ː', description='Vowel denasalization: /ẽ/ > /ɛː/')

    # /c/ > /ʧ/
    word.sub('c', 'ʧ')

    return word

def toShtokavianChakavian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Štokavian-Čakavian')

    # Non-final nasal vowels lengthen
    # Final nasal vowels shorten
    word.sub(r'([eo]̃[̂̌]?)(?=[^ː̂̌])', r'\1ː', description='Non-final nasal vowels lengthen')
    word.sub(r'([eo]̃[̂̌]?)ː$', r'\1', description='Final nasal vowels shorten')

    # Denasalization: /ẽ, õ/ > /eː, uː/
    word.sub(r'ẽ([̀́̂̌])?', r'e\1', description='Denasalization: /ẽ/ > /e/')
    word.sub(r'õ([̀́̂̌])?', r'u\1', description='Denasalization: /õ/ > /u/')

    # /ə/ > /a, ∅/
    # lengthens adjacent liquid
    # if there is a following vowel, accent shifts there
    word.sub(rf'ə([̂̌]*)(ː)?([rl])([{CONSONANTS}])+([{VOWELS}])(?![ː̃]?$)', r'\3\4\5\1\2', description='/ə/ deletes before /RC/')
    word.sub(rf'ə([̂̌]*)(ː)?([rl])(?=[{CONSONANTS}])', r'\3\2', description='/ə/ deletes before /RC/')
    word.sub(rf'rə([̂̌]*)(ː)?(?=[{SONORANTS}].|ʋ$)', r'rː', description='/ə/ deletes between /r/ and sonorant')
    word.sub('ə', 'a', description='/ə/ > /a/')

    # Unaccented words acquire stress on penultimate syllable
    if not re.search(r"[̂̌́̀ˈ]", word.form):
        word.transform(shiftAccent, n_syl=-2, accent_ch='̂', description='Unaccented words acquire falling tone on penultimate syllable')

    # Syllabic /l̩/ vocalizes to /u/
    word.sub('l̩', 'u', description='Syllabic /l̩/ vocalizes to /u/')

    # Falling accents lengthened in closed syllables before a sonorant
    word.sub_syl(
        rf"̂(?=[{SONORANTS}])",
        "̂ː",
        syl_type='CLOSED',
        exception=['ːʋ'],
        illegal_onset=['rj'],
        description='Falling accents lengthened in closed syllables before a sonorant'
    )

    # /rj/ > /r/
    word.sub('rj', 'r')

    # Cluster reduction
    word.multisub(
        patterns=['ʧl'],
        repls=['ʧ'],
        description='Cluster reduction'
    )

    return word


def toChakavian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Čakavian')
    
    # All rising accents become falling
    # Except in monosyllabic(?) (neo)acute accented words, where they lengthen
    if word.accent in {'NEOACUTE', 'ACUTE'}:
        word.sub_nsyl('̌', '̂', n_syl=1, op='>', description='(Neo)acute rising tones become falling in polysyllabic words')
        word.sub_nsyl('([̂̌])(?!ː)', r'\1ː', n_syl=1, op='=', description='(Neo)acute accent lengthens in monosyllabic words')
    elif word.accent != 'ACUTE':
        word.sub('̌', '̂', description='All rising accents become falling except in acute accented words')

    # Long syllabic /r/ shortened
    # If it bore a pitch accent this shifts to the next syllable
    word.multisub(
        patterns=[rf'r̩([̂̌]?)ː([^{VOWELS}]+)([{VOWELS}])', r'(r̩[̂̌]?)ː'],
        repls=[r'r̩\2\3\1ː', r'\1'],
        description='Long syllabic /r/ shortened and loses pitch accent to following syllable',
        uncertain=True,
    )

    # Post-accentual length is lost
    word.sub(r'([̂̌].{2,})ː', r'\1', description='Post-accentual length is lost')

    # /ʎ/ depalatalizes to /l/
    word.sub('ʎ', 'l', description='/ʎ/ depalatalizes to /l/')

    # /ɟ/ > /j/
    word.sub('ɟ', 'j')

    # Final in unaccented syllables /m/ > /n/
    word.sub('(?<![̂̌ː])m$', 'n', description='Final /m/ > /n/')

    # Ikavian: /ɛ/ > /i/
    word.sub('ɛ', 'i', description='Ikavian: /ɛ/ > /i/')

    # Cluster reduction
    word.sub(r'([bptdkɡ][̥̊]*)?([ʧtd])([bptdkɡ][̥̊]*)?', r'\2', description='Cluster reduction')

    # Final obstruent devoicing
    word.set_rule(
        func=SlavicFinalObstruentDevoicing,
        phones=['b', 'd', 'ɡ', 'v', 'z', 'ʒ', 'ʤ'],
        devoice_dict=word.devoice_dict,
        description='Final obstruent devoicing'
    )
    
    # /l/ lost in syllable coda following /o, u/
    word.sub_syl(r'([uo][̂̌]?)ː?l$', r'\1ː', syl_type="CLOSED", description="/l/ lost in syllable coda following /o, u/")

    return word

def toNeoShtokavian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Štokavian')
    # /ʧt, ʃʧ/ > /ʃt/
    word.sub('ʧt|ʃʧ', 'ʃt', description='/ʧt, ʃʧ/ > /ʃt/')

    # /c/ > /ʨ/
    word.sub('c', 'ʨ')
    # /ɟ/ > /ʥ/
    word.sub('ɟ', 'ʥ')

    # /ʧ/ > /ʦ/ before /r/ (shared with Macedonian)
    word.set_rule(patterns=['ʧr'], repls=['ʦr'], description='/ʧ/ > /ʦ/ before /r/')
    
    # /ʋ/ vocalizes to /u/ before another consonant (except /r, l/)
    word.sub(fr'ʋ(?=[{CONSONANTS}])', 'u', exception=['u[rlɫʎ]'], description='/ʋ/ vocalizes to /u/ before another consonant')
    # Free-standing /ʋ/ also vocalizes to /u/
    word.sub('^ʋ$', 'u', description='Free-standing /ʋ/ vocalizes to /u/')

    word.set_stage('Neo-Štokavian')
    # Neo-Štokavian accent retraction/shift
    # Step 1: Loss of pitch distinction, all rising accents become falling
    word.sub('̌', '̂', description='Neo-Štokavian shift: Loss of pitch distinction, all rising accents become falling')
    # Step 2: All non-initial accents are shifted backwards one syllable and become rising
    # Final long vowels that lose stress are shortened 
    word.sub(r'([aeɛiou]̃?|r̩)(.+?[aeɛiou]̃?|r̩)̂(ː$)?', r'\1̌\2', description='Neo-Štokavian shift: non-initial accents are retracted and become rising')

    # Final /w/ is fully vocalized to /o/
    word.set_rule(patterns=['w$'], repls=['o'], description='Word-final /w/ vocalized to /o/')

    # /l/ > /w/ in syllable coda 
    word.set_rule(
        patterns=[r'([aeɛəiou].*)l(?=.*$)'],
        repls=[r'\1w'],
        syl_type='CLOSED',
        exception=[r'(je|ɛ|o)[̂̌]?ː?w'],
        description='/l/ > /w/ in syllable coda'
    )

    # # /lj, nj/ sequences will be merged with /ʎ, ɲ/ if not part of a long diphthong
    # word.set_rule(
    #     patterns=['(?<!^)lj(?!e[̀́̂̌]?ː)', '(?<!^)nj(?!e[̀́̂̌]?ː)'],
    #     repls=['ʎ', 'ɲ'],
    #     description='/lj, nj/ sequences merged with /ʎ, ɲ/'
    # )
    yat_reflex = word.kwargs.get('yat_reflex', 'IJE')
    if yat_reflex.strip().upper() not in {'IJE', 'E', 'I'}:
        raise AssertionError(f'Error: value of arg yat_reflex must be one of "IJE", "E", or "I", not {yat_reflex} !')
    yat_reflex = yat_reflex.strip().upper()
    if yat_reflex == 'IJE' and word.in_region(Croatia):
        word.set_stage(f'Standard Croatian')
    elif word.in_region(Croatia):
        word.set_stage(f'Croatian ({yat_reflex.title()}kavian)')
    elif yat_reflex == 'E' and word.in_region(Serbia):
        word.set_stage(f'Standard Serbian')
    elif word.in_region(Serbia):
        word.set_stage(f'Serbian ({yat_reflex.title()}kavian)')

    # Yat <ě> reflex
    # Ijekavian: /ɛ/ > /je/
    if yat_reflex == 'IJE':
        word.multisub(
            patterns=[r'(?<![ʲʎɲj])ɛ(?=[̂̌]?ː)', r'(?<![ʲʎɲjr])ɛ', r'(?<=[ʲʎɲ])ɛ'],
            repls=['je', 'je', 'e'],
            description='Ijekavian: reflex of yat <ě> /ɛ(ː)/ > /(j)e(ː)/'
        )
    # Ekavian: /ɛ/ > /e/, Ikavian /ɛ/ > /i/
    else:
        word.sub(f'ʲ?ɛ', yat_reflex.lower(), description=f'{yat_reflex.title()}kavian:  reflex of yat <ě> /ɛ/ > /{yat_reflex.lower()}/')

    if word.in_region(Serbia):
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
    innovations = [toSouthwestSlavic, toSlovenian],
    regions = [Slovenia]
)

Kajkavian = Lect(
    name = 'Kajkavian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toKajkavian],
    regions = [NorthwestCroatia]
)

Chakavian = Lect(
    name = 'Čakavian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toShtokavianChakavian, toChakavian],
    regions = [Croatia]
)

NeoShtokavian = Lect(
    name = 'Štokavian',
    ancestor = ProtoSouthSlavic,
    innovations = [toSouthwestSlavic, toShtokavianChakavian, toNeoShtokavian]
)

StandardCroatian = Dialect(
    NeoShtokavian,
    name = 'Standard Croatian',
    regions = [Croatia],
    yat_reflex = 'IJE'
)

StandardSerbian = Dialect(
    NeoShtokavian,
    name = 'Standard Serbian',
    regions = [Serbia],
    yat_reflex = 'E'
)

OldChurchSlavonic = Lect(
    name = 'Old Church Slavonic',
    ancestor = ProtoSouthSlavic,
    innovations = [toSoutheastSlavic],
    regions = [Bulgaria]
)

MiddleBulgarian = Lect(
    name = 'Middle Bulgarian',
    ancestor = OldChurchSlavonic,
    innovations = [toMiddleBulgarian]
)

Bulgarian = Lect(
    name = 'Bulgarian',
    ancestor = MiddleBulgarian,
    innovations = [toBulgarian]
)

Macedonian = Lect(
    name = 'Macedonian',
    ancestor = MiddleBulgarian,
    innovations = [toMacedonian],
    regions = [Macedonia]
)