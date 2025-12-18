from datasets.Germanic.transforms.CommonGermanic import MonosyllabicLengtheningBeforeLenisConsonant
from datasets.Germanic.transforms.HighGerman.HighGerman import (
    EarlyNewHighGerman, GermanRVocalization, toNewHighGerman)
from datasets.Germanic.transforms.regions import Pennsylvania, SouthRhine
from histphon.constants import CONSONANTS, VOWELS
from histphon.reconstruction import Lect


def toRhineFranconian(word, pos='', **kwargs):
    word.set_stage('Rhine Franconian')
    
    # Final /ə/ lost except after nasals
    word.sub('(?<![mnŋ])ə$', '', description='Final /ə/ lost')

    # /y, ø/ unrounded and merged with /i, e/
    word.multisub(
        patterns=['y', 'ø'],
        repls=['i', 'e'],
        description='/y, ø/ unrounded and merged with /i, e/'
    )

    # /ɛi̯, ei̯/ > /ai̯/
    word.sub('[ɛe](i̯|j)j?', 'ai̯', description='/ei̯/ > /ai̯/')

    # /iə̯, uə̯/ > /iː, uː/
    word.multisub(
        patterns=['iə̯', 'uə̯'],
        repls=['iː', 'uː'],
        description='/iə̯, uə̯/ > /iː, uː/'
    )

    # Medial /nd/ reduced to /nn/
    word.sub('nd̥?(?!̥?$)', 'nn', description='Medial /nd/ reduced to /nn/') 

    # Loss of word-final /n/ after vowels
    # Stressed vowels retain nasalization
    word.multisub(
        patterns=[rf'(ˈ[{VOWELS}])([ː̯̃]*)n(?![ʃs])$', rf'(ˈ[{VOWELS}])([{VOWELS}]̯)n(?![ʃs])$', rf'([{VOWELS}][ː̯̃]*)n(?![ʃs])$'],
        repls=[r'\1̃\2', r'\1̃\2', r'\1'],
        syl_type='CLOSED',
        use_context=True,
        description='Loss of coda /n/ with nasalization of stressed vowels'
    )
    
    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # Final /ŋɡ̊/ > /ŋ/
    word.sub('ŋɡ̊?', 'ŋ', description='/ŋɡ/ > /ŋ/')
    
    # Initial /k/ acquires aspiration
    if not word.in_region(Pennsylvania):
        word.sub('^k(?![nʰ])', 'kʰ', description='Initial /k/ acquires aspiration')

    # /p͡f/ > /(f)f/
    word.multisub(
        patterns=['^p͡f', 'p͡f'],
        repls=['f', 'ff'],
        description='/p͡f/ > /(f)f/'
    )

    # Binnendeutsche Konsonantenschwächung: all plosives become lenes
    # Exception is initial or geminate /k/
    word.multisub(
        patterns=[rf'([{VOWELS}mnŋlr][ː̯]*)p(?=ˈ?[{VOWELS}mnŋlr])', 't', rf'([{VOWELS}][ː̯]*)k(?=ˈ?[{VOWELS}mnŋlr])'],
        repls=[r'\1b', 'd', r'\1ɡ'],
        description="Binnendeutsche Konsonantenschwächung: /t/ > /d/ in all positions; /p, k/ > /b, ɡ/ intervocalically"
    )
    
    # Intervocalic /b/ > /ʋ/
    word.sub(rf'([{VOWELS}ː̯̃][lr]?)b(?=[{VOWELS}ː̯̃ˈ])', r'\1ʋ', description='Intervocalic /b/ > /ʋ/')

    # /x/ > /ç/ except adjacent to back vowels or before consonants
    word.set_rule(
        patterns=[r'x(?!ˈ?[aɑoɔuʊsʃ])'],
        repls=['ç'], 
        exception=[r'[aɑɒɐoɔuʊ](ə̯|ɐ̯)?[ː̯]*ç'],
        description='/x/ > /ç/')

    # /ɑ/ lengthens before /rn, rm/
    word.sub(rf'ˈɑ(?=r[mn])', r'ˈɑː', description='/ɑ/ lengthens before /rn, rm/')

    return word


def toPfaelzisch(word, pos='', **kwargs):
    word.set_stage('Palatine German (Pfälzisch)')

    # Intervocalic /ʋ/ geminates
    word.sub(rf'([{VOWELS}̃?])ʋ(?=[{VOWELS}ː̯̃ˈ])', r'\1ʋʋ', description='Intervocalic /ʋ/ geminates')    
    # Intervocalic /d/ geminates
    word.sub(rf'([{VOWELS}̃?])d(?=[{VOWELS}ː̯̃ˈ])', r'\1dd', description='Intervocalic /d/ geminates')    

    # /ɑi̯/ > /eː/
    # NB: from Proto-Germanic /ɑi̯/ which was shifted to /ei̯/ in some other High German varieties
    word.sub('ɑi̯', 'ɛː')
    word.sub('ɑ̃i̯', 'ɛ̃ː')
    word.sub('ãi̯', 'ɑ̃i̯')

    # Original long /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː', description='/ɑː/ > /ɔː/')
    if word.in_region(Pennsylvania):
        word.sub('ɔː(?![rɐ])', 'oː', description='/ɔː/ > /oː/')
    else:
        word.sub('ɔː', 'oː', description='/ɔː/ > /oː/')

    # Stressed short vowels lengthen in open syllables
    word.sub(
        rf'(ˈ[{VOWELS}]̃?)(?=$|[^{VOWELS}ː̃][̥̊ˈ]*([{VOWELS}]|.̩))',
        r'\1ː',
        exception=[r'(ː([ʦŋ]|.͡))'],
        description='Stressed short vowels lengthen in open syllables'
    )
    # Mid and low vowels lengthened in monosyllabic words ending in a lenis consonant
    word = MonosyllabicLengtheningBeforeLenisConsonant(
        word,
        lenis='bdɡvzlr',
        vowels='ɑaɛeɔo',
        description='Mid and low vowels lengthened in monosyllabic words ending in a lenis consonant'
    )

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?![ː̯̃]|.̯)',
                  rf'y(?![ː̯̃]|.̯)',
                  rf'u(?![ː̯̃]|.̯)',
                  rf'o(?![ː̯̃]|.̯)',
                  rf'e(?![ː̯̃]|.̯)',
                  rf'ø(?![ː̯̃]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ', 'œ'],
        description='Short high and mid vowels laxen and/or lower'
    )

    # /z/ > /s/
    word.sub('z̥?', 's', description='/z/ > /s/')
    
    # /lʋ/ > /ll/
    word.sub('lʋ', 'll')
    
    # Loss of gemination
    word.sub(rf'([{CONSONANTS}][̥̊]*)\1', r'\1', description='Loss of gemination')

    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')

    # /p, k/  > /b, ɡ/ before /l, n/ in onset
    word.multisub(
        patterns=['p(?=[ln](?!̩))', 'k(?=[ln](?!̩))'],
        repls=['b', 'ɡ'],
        syl_type='ALL',
        description='/p, k/ > /b, ɡ/ before /l, n/ in onset'
    )

    if word.in_region(Pennsylvania):
        word.set_stage('Pennsylvania German')
        # Loss of aspiration (or was never aspirated)
        # Workaround for aspiration already being transcribed in OHG and MHG
        word.sub('ʰ', '', description='Loss of aspiration')

        # Loss of nasal vowels
        word.sub('̃', '', description='Loss of nasal vowels')

        # Vowels lengthen before r(C) in coda
        word.sub(rf'(ˈ[{VOWELS}])([rɐ])([{CONSONANTS}]|$)', r'\1ː\2\3', description='Vowels lengthen before r(C) in coda')

        # /aː/ merged with /ɑː/
        word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')
    
    # /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː', description='/ɑː/ > /ɔː/')

    if word.in_region(Pennsylvania):
        # Short /ɑ/ > /a/
        word.sub('ɑ', 'a')

        # Diphthongs laxen
        word.multisub(
            patterns=['ai̯', 'au̯'],
            repls=['aɪ̯', 'aʊ̯'],
            description='Diphthongs laxen'
        )

        # /ɛː/ merged with /eː/ except before /r/
        word.sub('ɛː(?![rɾɐɑ])', 'eː', description='/ɛː/ merged with /eː/ except before /r/')

        # /æː/ > /ɛː/
        word.sub('æː', 'ɛː')

        # /ɐ/ (from vocalized /r/) > /ɑ/
        word.sub('ɐ', 'ɑ', description='/ɐ/ (from vocalized /r/) > /ɑ/')
        
        # /r/ > /ɾ/
        word.sub('r', 'ɾ')

        return word

    # /æː/ > /ɛː/
    word.sub('æː', 'ɛː')

    # /aː/ merged with /ɑː/
    word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')

    # /ʋ~v/ > /β/
    word.sub('[ʋv]', 'β')

    # All lenes become voiceless
    word.multisub(
        patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])'],
        repls=['b̥', 'd̥', 'ɡ̊'],
        description='All lenes become voiceless'
    )
    # /ʦ/ > /ʣ̥/
    word.sub('ʦ', 'ʣ̥')
    # Postvocalic /ɡ/ > /ɣ/
    word.sub(rf'([{VOWELS}][ː̯]?)ɡ', r'\1ɣ', description='Postvocalic /ɡ/ > /ɣ/')
    # /ç/ > /ʃ/
    word.sub('ç', 'ʃ')
    # /ɣ̊/ > /ʃ/ after non-back vowels
    word.sub(r'([^uɔoɑaː][ː̯]*)ɣ̊', r'\1ʃ', exception=['au̯ʃ'], description='/ɣ̊/ > /ʃ/ after front vowels')

    # Binnendeutsche Konsonantenschwächung (again)
    word.multisub(
        patterns=[rf'([{VOWELS}mnŋlr][ː̯]*)p(?=ˈ?[{VOWELS}mnŋlr])', 't', rf'([{VOWELS}mnŋlr][ː̯]*)k(?=ˈ?[{VOWELS}mnŋlr])'],
        repls=[r'\1b̥', 'd̥', r'\1ɡ̊'],
        description="Binnendeutsche Konsonantenschwächung: /p, k/ > /b̥, ɡ̊/ intervocalically"
    )

    # Intervocalic /d/ > /ɾ/
    word.sub(rf'([{VOWELS}][ː̯̃]*)d̥?(?=ˈ?[{VOWELS}])', r'\1ɾ', description='Intervocalic /d/ > /ɾ/')

    return word

def toHessian(word, pos='', **kwargs):
    word.set_stage('Hessian')
    
    # /æː/ > /eː/
    word.sub('æː', 'eː')

    # # Stressed short vowels lengthen in open syllables
    # word.sub(
    #     rf'(ˈ[{vowels}]̃?)(?=$|[^{vowels}ː][̥̊ˈ]*([{vowels}]|.̩))',
    #     r'\1ː',
    #     exception=[r'(ː([ʦŋ]|.͡))'],
    #     description='Stressed short vowels lengthen in open syllables'
    # )
    # Mid and low vowels lengthened in monosyllabic words ending in a lenis consonant
    word = MonosyllabicLengtheningBeforeLenisConsonant(
        word,
        lenis='bdɡvzlr',
        vowels='ɑaɛeɔo',
        description='Mid and low vowels lengthened in monosyllabic words ending in a lenis consonant'
    )

    # /u/ > /o/ before coda nasals
    word.multisub(
        patterns=['u(?=[mñ](?=$|m|ˈ?[{VOWELS}]))', fr'uː(?=[mñ](?=$|m|ˈ?[{VOWELS}]))'],
        repls=['o', 'oː'],
        syl_type='CLOSED',
        use_context=True,
        description='/u/ > /o/ before coda nasals'
    )

    # Loss of gemination
    word.sub(rf'([{CONSONANTS}][̥̊]*)\1', r'\1', description='Loss of gemination')

    # /z/ > /s/
    word.sub('z̥?', 's', description='/z/ > /s/')

    word.transform(GermanRVocalization, description=f'Postvocalic /r/ is vocalized to /ɐ/')

    # Postvocalic /ɡ/ > /ɣ/
    word.sub(rf'([{VOWELS}][ː̯]?)ɡ', r'\1ɣ', description='Postvocalic /ɡ/ > /ɣ/')
    # /ɣ/ > /ç/ after front vowels
    word.sub(r'([^uɔoɑaː][ː̯]*)ɣ̊?', r'\1ç', exception=['au̯ç'], description='/ɣ/ > /ç/ after non-back vowels')
    # /ç/ > /ʃ/
    word.sub('ç', 'ʃ')

    # Binnendeutsche Konsonantenschwächung, part 2: obstruents become (voiceless) lenes between sonorants
    word.multisub(
        patterns=[
                  rf'([{VOWELS}mnŋlr][ː̯̃]*)s(?=ˈ?[{VOWELS}mnŋlr])',
                  rf'([{VOWELS}mnŋlr][ː̯̃]*)ʃ(?=ˈ?[{VOWELS}mnŋlr])',
                  rf'([{VOWELS}mnŋlr][ː̯̃]*)f(?=ˈ?[{VOWELS}mnŋlr])',
                  rf'([{VOWELS}mnŋlr][ː̯̃]*)x(?=ˈ?[{VOWELS}mnŋlr])',
                  rf'([{VOWELS}mnŋlr][ː̯̃]*)p(?=ˈ?[{VOWELS}mnŋlr])',
                  rf'([{VOWELS}mnŋlr][ː̯̃]*)k(?=ˈ?[{VOWELS}mnŋlr])',
                  ],
        repls=[r'\1z̥', r'\1ʒ̊', r'\1v̥', r'\1ɣ̊', r'\1b̥', r'\1ɡ̊'],
        description="Binnendeutsche Konsonantenschwächung: obstruents become (voiceless) lenes between sonorants"
    )

    word.sub(rf'([^{VOWELS}ː])ɐ', r'\1æ̆', description='Post-consonantal /ɐ/ (from earlier /Vr/) > /æ̆/')
    
    
    # Short /ɑ/ > /a/ except before nasals
    word.sub('ɑ(?![ːmnŋɐ]|i̯)', 'a', description='Short /ɑ/ > /a/ except before nasals')
    # /ɑ(ː)ɐ/ > /ɑ(ː)/
    word.sub(r'ɑ(ː?)ɐ', r'ɑ\1', description='/ɑ(ː)ɐ/ > /ɑ(ː)/')

    # /ʊ, ɔ/ > /o/
    word.sub('[ʊɔ](?!̯)', 'o', description='/ʊ, ɔ/ > /o/')
    # /o/ > /ɔ/ before /r/
    word.sub('o(?=[rʀɐ]|æ̆)', 'ɔ', description='/o/ > /ɔ/ before /r/')
    
    # /ai̯/ > /aː/ before labials
    word.sub('ai̯(?=[mbp])', 'aː', description='/ai̯/ > /aː/ before labials')
    
    # /ɑi̯/ > /aː/
    word.sub('ɑi̯', 'aː')
    word.sub('ãi̯', 'ɑ̃i̯')
    
    # Stressed /ɛ/ > /æ/ before /r/
    word.sub('ˈɛ(?=ː?[rʀɐ])', 'ˈæ', description='Stressed /ɛ/ > /æ/ before /r/')
    
    word.sub('r', 'ʀ')
    word.sub('ʋ', 'v')
    
    # All lenes become voiceless
    word.multisub(
        patterns=['b(?![̥̊])', 'd(?![̥̊])', 'ɡ(?![̥̊])', 'ɣ(?![̥̊])', 'ʒ(?![̥̊])'],
        repls=['b̥', 'd̥', 'ɡ̊', 'ɣ̊', 'ʒ̊'],
        description='All lenes become voiceless'
    )

    # # /ns/ > /nʣ̥/
    # word.sub('ns', 'nʣ̥')
    
    # Before sonorants lenes are merged with fortes
    word.multisub(
        patterns=[r'b̥([rʀln]([^̩]|$))', r'd̥([rʀln]([^̩]|$))', r'ɡ̊([rʀln]([^̩]|$))'],
        repls=[r'p\1', r't\1', r'k\1'],
        syl_type='ALL',
        description='Before sonorants lenes are merged with fortes',
        uncertain=True
    )

    return word


PennsylvaniaGerman = Lect(
    name = "Pennsylvania German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toRhineFranconian, toPfaelzisch],
    regions = [Pennsylvania]
)

PalatineGerman = Lect(
    name = "Palatine German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toRhineFranconian, toPfaelzisch],
    regions = [SouthRhine]
)

Hessian = Lect(
    name = "Hessian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toRhineFranconian, toHessian],
    regions = [SouthRhine]
)
