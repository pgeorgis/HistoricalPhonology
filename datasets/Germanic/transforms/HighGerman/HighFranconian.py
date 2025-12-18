from datasets.Germanic.transforms.CommonGermanic import (
    GermanicAspiration, MonosyllabicLengtheningBeforeLenisConsonant)
from datasets.Germanic.transforms.HighGerman.HighGerman import (
    EarlyNewHighGerman, GermanRVocalization, toNewHighGerman)
from datasets.Germanic.transforms.regions import (CentralGermany,
                                                  EastCentralGermany,
                                                  UpperGermany)
from histphon.constants import (CONSONANTS, FEMININE_TAG, LIQUIDS, NASALS,
                                NOUN_TAG, OBSTRUENTS, PLOSIVES, VOWELS)
from histphon.reconstruction import Lect


def toHighFranconian(word, pos='', **kwargs):
    word.set_stage("High Franconian")

    # Vowels lengthened in monosyllabic words ending in a lenis consonant
    word = MonosyllabicLengtheningBeforeLenisConsonant(
        word,
        lenis='bdɡvzlrʀ',
    )

    # /ɛː/ > /ɛː/
    word.sub('ɛː(?![rʀ])', 'eː')
    # /æː/ > /ɛː/
    word.sub('æː', 'ɛː')

    # Loss of gemination
    word.sub(rf'([{CONSONANTS}][̥̊]*)\1', r'\1', description='Loss of gemination')

    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # /lp͡f/ simplifies to /lf/
    word.sub('lp͡f', 'lf', description='/lp͡f/ simplifies to /lf/')

    # Short vowels lower/laxen
    word.set_rule(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'y(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'ø(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ', 'œ'],
        id='Germanic short vowel laxening',
        description='Short high and mid vowels laxen and/or lower'
    )

    # /au̯/ > /aʊ̯/
    word.sub('au̯', 'aʊ̯')

    # /x/ > /ç/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'(x|ɣ̊)(?!ˈ?[aɑoɔuʊ])'],
        repls=['ç'], 
        exception=[r'[aɑɒoɔuʊ](ə̯)?[ː̯]*ç'],
        description='/x/ > /ç/ except adjacent to back vowels')
    word.set_rule(
        patterns=[r'ç(?=ˈ?[aɑoɔuʊ])', r'([aɑoɔuʊ][ː̯ə]*)ç'],
        repls=['x', r'\1x'],
        description='/ç/ > /x/ adjacent to back vowels')

    # /ʋ/ > /v/
    word.sub('ʋ', 'v')

    return word
    

def toEastFranconian(word, pos='', **kwargs):
    word.set_stage("East Franconian")

    # Stressed /ɑ/ > /ɒ/
    word.sub('ˈɑ(?!.̯)', 'ˈɒ', description='Stressed /ɑ/ > /ɒ/')

    # Loss of final schwa after vowels, fricatives, and all coronal obstruents except /n/
    word.set_rule(
        patterns=[fr'([tdszʃfvxɣ{VOWELS}][̥̊ː]*)ə$'],
        repls=[r'\1'],
        description='Loss of final schwa after vowels, fricatives and coronal obstruents'
    )

    # /ɛi̯/ > /aː/
    word.sub("ɛi̯", "aː", description="/ɛi̯/ > /aː/")

    # Middle High German /eː, oː/ > /iː, uː/
    word.multisub(
        patterns=["eː(?!r)", "oː(?!r)"],
        repls=["iː", "uː"],
        description="/eː, oː/ raise to /iː, uː/"
    )

    # Monophthongization: /uə̯, iə̯, yə̯/ > /uː, iː, yː/
    word.multisub(
        patterns=['uə̯', 'iə̯', 'yə̯'],
        repls=['uː', 'iː', 'yː'],
        description='Monophthongization: /uə̯, iə̯, yə̯/ > /uː, iː, yː/'
    )
    
    # /ʊr/ > /ɔr/
    word.sub('[ʊu]r', 'ɔr', description='/ʊr/ > /ɔr/')
    
    # Entrundung/entlabialisierung: front rounded vowels are unrounded
    word.multisub(
        patterns=['œ', r'ø(ː?)', 'ɔʏ̯', 'ʏ', r'y(ː?)'],
        repls=['ɛ', r'e\1', 'aɪ̯', 'ɪ', r'i\1'],
        description='Entrundung/entlabialisierung: front rounded vowels are unrounded'
    )

    # /ei̯/ > /ai̯/
    word.sub("ei̯", "aɪ̯", description="/ei̯/ > /aɪ̯/")
    
    # Binnendeutsche Konsonantenschwächung: all obstruents become (voiceless) lenes
    word.multisub(
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'k(?![ˈʰ{VOWELS}])', 'k(?!ʰ)', 'ɡ̊?',
                  's|z(?!̥)',
                  rf'([{VOWELS}][ː̯̃]*)f(?=ˈ?[{VOWELS}])',
                  rf'([{VOWELS}][ː̯̃]*)x(?=ˈ?[{VOWELS}])',
                  ],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊', 'z̥', r'\1v̥', r'\1ɣ̊'],
        description="Binnendeutsche Konsonantenschwächung: obstruents become (voiceless) lenes"
    )
    
    # Intervocalic /b̥/ > /β/
    word.sub(rf'([{VOWELS}][ː̯̃]*[lr]?)b̥?(?=ˈ?[{VOWELS}])', r'\1β', description='Intervocalic /b̥/ > /β/')
    # Postvocalic /ɡ̊/ > /ɣ/
    word.sub(fr'([{VOWELS}]ː?[rl]?)ɡ(̊)?(?![̥̊]*[ɡdbsz])', r'\1ɣ\2', description='Postvocalic /ɡ/ > /ɣ/')
    # Final /ç/ is dropped after /i/
    word.sub('(?<=[ɪi])ç$', '', description='Final /ç/ is dropped after /i, ɪ/')

    # (copied from Bavarian)
    # /ə/ dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(OBSTRUENTS) - set(NASALS))
    word.sub(fr'([{oral_obstruents}][̥̊]?)ə([{PLOSIVES}{NASALS}l])', r'\1\2̩',
             description='/ə/ dropped between an oral obstruent and a sonorant')

    # Loss of postvocalic final /n/
    word.multisub(
        patterns=[rf'([{VOWELS}][ː̯]*)n$', r'([̯əː])ː', 'ʊː', 'ɪː'],
        repls=[r'\1ː', r'\1', 'uː', 'iː'],
        description='Loss of postvocalic final /n/ with compensatory lengthening'
    )

    # Postvocalic (but not intervocalic) /r/ is vocalized to /ɐ~a/
    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')
    
    # Short front (mid-) high vowels /ɪ, ʏ/ + /ɐ/ > /ɘ/
    word.sub("[ɪʏ]ɐ", "ɘ", description="Short front (mid-) high vowels /ɪ, ʏ/ + /ɐ/ > /ɘ/")

    # /ŋɡ̊/ > /ŋ/
    word.sub('ŋɡ̊', 'ŋ', description='/ŋɡ̊/ > /ŋ/')
    # /ŋn/ > /ŋn̩/
    word.sub('ŋn$', 'ŋn̩', description='/ŋn/ > /ŋn̩/')
    # Final /ɡ̊n, çn/ > /ɡ̊ŋ, çŋ/ > /ŋ/
    word.sub('[ɡxɣç][̥̊]?n̩?$', 'ŋ', description='Final /ɡ̊n, xn, çn/ > /ɡ̊ŋ, xŋ, çŋ/ > /ŋ/') 
    # Final /b̥n/ > /b̥m/ > /m/
    word.sub('(b̥|β)n̩?$', 'm', description='Final /b̥n~βn/ > /b̥m/ > /m/') 
    word.sub(fr'([{OBSTRUENTS}][̥̊]?)([{NASALS}{LIQUIDS}])$', r'\1\2̩', description='Final sonorant after obstruent becomes syllabic')
    # /nf/ > /mf/
    word.sub('nf', 'mf')
    # /βd̥/ > /d̥/
    word.sub('βd̥', 'd̥')

    # Remaining final schwa merged with /a/ or syllabic /n/
    word.sub('([bpmβvnŋ]̥?)ə$', r'\1a', description='Remaining final schwa merged with /a/ after labials and nasals')
    # /ə/ > /n̩/ elsewhere
    word.multisub(
        patterns=['(?<!̩)ə$', '(?<=̩)ə'],
        repls=['n̩', ''],
        description='Remaining final schwa merged with syllabic /n/ or dropped'
    )
    word.sub('ə$', 'n̩', description='Remaining final schwa merged with syllabic /n/')

    # Intervocalic /d/ > /ɾ/
    word.sub(rf'([{VOWELS}][ː̯̃]*)d̥?(?=ˈ?[{VOWELS}])', r'\1ɾ', description='Intervocalic /d/ > /ɾ/')
    
    
    return word

def toStandardGerman(word, pos='', **kwargs):

    word.set_stage('Standard German')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    word.multisub(
        patterns=['[eɛ](i̯|j)', 'øy̯'],
        repls=['aɪ̯', 'ɔʏ̯'],
        description='/ei̯~ɛi̯, øy̯/ > /aɪ̯, ɔʏ̯/'
    )

    # Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/
    word.sub(r'(?<=[iyu])ə̯', r'ː', description='Monophthongization of the high centering diphthongs /iə̯, yə̯, uə̯/ > /iː, yː, uː/')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /uː, ʊ/ > /oː, ɔ/ before coda nasals
    word.multisub(
        patterns=[fr'ʊ(?=[mn](?=$|m|ˈ?[{VOWELS}]))', fr'uː(?=[mn](?=$|m|ˈ?[{VOWELS}]))'],
        repls=['ɔ', 'oː'],
        syl_type='CLOSED',
        use_context=True,
        description='/uː, ʊ/ > /oː, ɔ/ before coda nasals')

    # /ŋɡ/ simplified to /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ simplified to /ŋ/')

    # Central and northern dialects: final /ɡ̊/ merged with /ç/
    word.sub('(?<=[iɪyʏeɛøœ])ɡ̊$', 'ç', description='Non-southern German: final /ɡ̊/ merged with /ç/')

    # Monosyllabic feminine nouns add /ə/ suffix (after certain consonants only?)
    if NOUN_TAG in word.pos and FEMININE_TAG in word.morph:
        word.sub_nsyl(fr'(?<=[ç])$', 'ə', n_syl=1, op='=', description='Feminine nouns add /ə/ suffix')

    # /ʀ/ > /ʁ/
    word.sub('ʀ', 'ʁ')

    # Postvocalic (but not intervocalic) /r/ is vocalized to /ɐ~a/
    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')

    # /ə/ dropped between an oral obstruent and a nasal
    oral_obstruents = ''.join(set(OBSTRUENTS) - set(NASALS))
    word.multisub(
        patterns=[fr'(?<=[{oral_obstruents}])ə(?=[{PLOSIVES}{NASALS}l])',
                  fr'(?<=[l])ə([{NASALS}])',
                  ],
        repls=['', r'\1̩'],
        exception=['ʁ[tdn]'],
        description='/ə/ dropped between an oral obstruent and any obstruent or /l/')
    word.sub(fr'(?<=[{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$', r'\1̩', description='Final sonorant after obstruent becomes syllabic')

    return word


EastFranconian = Lect(
    name = "East Franconian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toHighFranconian, toEastFranconian],
    regions = [CentralGermany, UpperGermany]
)

StandardGerman = Lect(
    name = "Standard German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toHighFranconian, toStandardGerman],
    regions = [EastCentralGermany, UpperGermany],
)
