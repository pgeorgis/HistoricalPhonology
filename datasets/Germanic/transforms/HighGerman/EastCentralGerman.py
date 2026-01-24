from datasets.Germanic.transforms.CommonGermanic import MonosyllabicLengtheningBeforeLenisConsonant
from datasets.Germanic.transforms.HighGerman.HighFranconian import \
    StandardGerman
from datasets.Germanic.transforms.HighGerman.HighGerman import (
    EarlyNewHighGerman, toNewHighGerman)
from datasets.Germanic.transforms.regions import (EastCentralGermany,
                                                  EasternEurope, EastPrussia,
                                                  Poland)
from histphon.constants import (CONSONANTS, LIQUIDS, NASALS, OBSTRUENTS,
                                PLOSIVES, PLURAL_TAG, VOWELS)
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import regressiveVoicingAssimilation


def toEastCentralGerman(word, pos='', **kwargs):
    word.set_stage("East Central German")

    # Wymysorys and Upper Saxon but not Yiddish
    if not word.in_region(EastPrussia):
        # /β, b, v/ merged to /b/ word-finally, elsewhere /ʋ/
        word.multisub(
            patterns=['β$', 'β', rf'([{VOWELS}ː̯̃][lr]?)b(?=[{VOWELS}ː̯̃ˈ])'],
            repls=['b', 'ʋ', r'\1ʋ'],
            description='/β, b, ʋ/ merged to /b/ word-finally, elsewhere /ʋ/'
        )
        word.add_illegal_sequence('ʋm', 'b̥m', description='/ʋ/ > /b̥/ before /m/')

    # /ʋ/ > /v/
    if word.in_region(EasternEurope):
        word.sub('ʋ', 'v')

    # /ei̯/ > /ai̯/
    word.sub('ei̯', 'ai̯')

    # Vowels lengthened in monosyllabic words ending in a lenis consonant
    word = MonosyllabicLengtheningBeforeLenisConsonant(
        word,
        lenis='bdɡzl',
    )

    # /ø(ː)/ and /y(ː)/ unround to /e(:), i():)/
    unround_patterns =['øː', 'ø(?!ː|.̯)', 'y(?!̯)']
    unround_repls = ['eː', 'e', r'i']
    if not word.in_region(Poland):
        unround_patterns.append('øy̯')
        unround_repls.append('ai̯')
    word.multisub(
        patterns=unround_patterns,
        repls=unround_repls,
        description='Front rounded vowels are unrounded'
    )

    # Centralizing diphthongs simplified to monophthongs
    word.sub('ə̯', 'ː', description='Centralizing diphthongs simplified to long monophthongs')

    # /p͡f/ simplified to /f/
    word.sub('p͡f', 'f', description='/p͡f/ simplified to /f/')
    
    # /xs/ > /ks/
    word.sub('xs', 'ks')

    # /nʃ/ > /ntʃ/
    word.sub('nʃ+', 'ntʃ', description='/nʃ/ > /ntʃ/')
    
    # Eastern Europe (Yiddish and Wymysorys but not Upper Saxon)
    if word.in_region(EasternEurope):
        # Long /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː')
        # /l/ darkens to /ɫ/
        word.sub('l', 'ɫ', description='/l/ darkens to /ɫ/')
        # Loss of gemination
        word.sub(rf'([{CONSONANTS}][̥̊]*)\1', r'\1', description='Loss of gemination')
        # Loss of aspiration
        word.sub('ʰ', '', description='Loss of aspiration')

    return word


def toYiddish(word, pos='', **kwargs):
    word.set_stage('Yiddish')

    # /ɛ/ > /a/ before /rC/ in closed syllables
    word.sub_syl(rf'ɛ(?=[ʀr][{CONSONANTS}])', 'a', split_affricate=True, illegal_onset=['ts'], description='/ɛ/ > /a/ before /rC/ in closed syllables')

    # Final /ə/ is dropped, triggers loss of final obstruent devoicing as it was no longer clear which final obstruents were devoiced
    word.end_rule('final obstruent devoicing')
    word.sub('ə$', '', description='Final /ə/ is dropped')
    # Loss of final obstruent devoicing
    word.sub('[̥̊]', '', description='Loss of final obstruent devoicing')

    # Development of regressive voicing assimilation
    word.set_rule(func=regressiveVoicingAssimilation, exception=[r'[bdɡʣvzʒɣʁɦ][vmnlɫrʀ]'], description='Regressive voicing assimilation')
    
    # /oː/ > /au̯/
    word.sub('oː', 'au̯')

    # /β/ > /b/
    word.sub('β', 'b')

    # MHG /eː/ > /ei̯/
    word.sub('eː|ej+', 'ei̯')

    # /au̯, ou̯/ > /ɔi̯/
    word.sub('[ao]u̯', 'ɔi̯', description='/au̯, ou̯/ > /ɔi̯/')

    # Short /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ə/ dropped between a fricative and stop or nasal
    #word.sub(fr'(?<=[^mnŋ][{obstruents}])ə(?=[{plosives.union(nasals).union({"l"})}])', '', description='/ə/ dropped between a fricative and stop or nasal')
    oral_obstruents = ''.join(set(OBSTRUENTS) - set(NASALS))
    word.multisub(
        patterns=[
            fr'([{oral_obstruents}ʀ][̥̊]?)ə([{PLOSIVES}{NASALS}l])',
            fr'(?<=[{OBSTRUENTS}])([{NASALS}{LIQUIDS}])$',
        ],
        repls=[r'\1\2', r'\1̩'],
        description='/ə/ dropped between an oral obstruent and a sonorant'
    )
    
    # /ə/ epenthesis between glide and /ʀ/
    word.sub('̯ʀ', '̯əʀ', description='/ə/ epenthesis between glide and /ʀ/')
    
    # /nz/ > /ndz/
    word.sub('n[sz]', 'ndz', description='/nz/ > /ndz/')
    
    # Litvish: Loss of vowel length distinctions
    word.sub('ː', '', description='Standard Yiddish and Litvish: Loss of vowel length distinctions')

    # /æ/ > /ɛ/
    word.sub('æ', 'ɛ')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?!ː)',
                rf'u(?!ː)',
                rf'o(?!ː)',
                rf'e(?!ː)',
                'i̯',
                'u̯',
                ],
        repls=['ɪ', 'ʊ', 'ɔ', 'ɛ', 'ɪ̯', 'ʊ̯'],
        description='Short vowels and diphthongs laxen'
    )

    # /x/ > /χ/
    word.sub('x', 'χ')

    # Borrowings from Standard German
    word = word.loan_from(
        etyma=[
            "ɣˈɑi̯stɑz", # GHOST <Geist>
            "sprˈɑːku", # SPEECH <Sprache>
        ],
        patterns=['ː', '[çx]', 'ə$'],
        repls=['ː', 'χ', ''],
        source=StandardGerman,
        description="Borrowed from Standard German"
    )

    return word


def toWymysorys(word, pos='', **kwargs):
    word.set_stage("Wymysorys")

    # Final /ə/ is dropped in plurals
    if not word.is_morph(PLURAL_TAG):
        word.sub('ə$', '',
                 # except where this would cause an illegal final consonant cluster
                 exception=['nʦ$'],
                 description='Final /ə/ is dropped except in plurals')

    # /ɛi̯C, ɛi̯/ > /aC, ai̯/
    word.multisub(
        patterns=[f'ɛi̯(?=[{CONSONANTS}])', 'ɛi̯'],
        repls=['a', 'ai̯'],
        description='/ɛi̯C, ɛi̯/ > /aC, ai̯/'
    )
            
    # /ɛ, e/ > /i/ before /ɫ/
    word.sub('[eɛ]ɫ', 'iɫ', description='/ɛ, e/ > /i/ before /ɫ/')


    # /k, ɡ, x/ > /c, ɟ, ç/ after front vowels
    word.set_rule(
        patterns=[r'([yʏɪi][ː̯]?ŋ)k', r'([yʏɪi][ː̯]?ŋ)ɡ', r'([yʏɪi][ː̯]?)x'],
        repls=[r'\1c', r'\1ɟ', r'\1ç'],
        exception=['ɟ̊?$'],
        description='/k, ɡ, c/ > /c, ɟ, ç/ after front vowels'
    )

    # Short /i/ > /ei̯/ before /v, ʃ/
    #word.sub('i(?=[vʃ])', 'ei̯', description='Short /i/ > /ei̯/ before /v, ʃ/', uncertain=True)
    # Short /i/ > /ɘ̟/ elsewhere
    word.sub('i(?![ː̯])', 'ɘ̟', description='Short /i/ > /ɘ̟/')
    # /ɑ/ > /i̯ø/ adjacent to /r/
    word.multisub(
        patterns=['ɑː?r', r'(rˈ?)ɑː(?!.̯)', r'(rˈ?)ɑ(?!.̯)'],
        repls=['i̯ø', r'\1i̯ø', r'\1i̯ø'],
        description='/ɑ/ > /i̯ø/ adjacent to /r/'
    )

    # /au̯~ou̯, u/ > /œʏ̯, ʏ/
    word.multisub(
        patterns=['[ao][uʊ]̯', 'øy̯', 'u(?!ː?m)'],
        repls=['œʏ̯', 'œʏ̯', 'ʏ'],
        description='/au̯~ou̯~øy̯, u/ > /œʏ̯, ʏ/'
    )
    # Postvocalic /r/ lost in closed syllables before another consonant
    word.sub_syl(fr'([{VOWELS}][ː̯]?)r(?=[{CONSONANTS}])', r'\1', description='Postvocalic /r/ lost in closed syllables before another consonant')
    # /oː/ > /uː/
    word.sub('oː', 'uː')
    # Long vowels shortened
    word.sub('ː', '', description='Long vowels shortened')
    
    # /æ/ > /ɘ̟/
    word.sub('æ', 'ɘ̟')

    # /ɫ/ > /w/ after back vowels
    # /ɫ/ > /l/ after front vowels
    word.end_rule(id='post-glide /w~ʋ/ deletion')
    word.multisub(
        patterns=['(?<![aiʏy])ɫ̩(?![cɟ])', '(?<![aiʏy])ɫ(?![cɟ])', 'ɫ'],
        repls=['uw', 'w', 'l'],
        description='/ɫ/ > /(u)w/ after back vowels, > /l/ after front vowels'
    )

    # /o/ > /u/ before /ɫ~w/
    word.sub('o(?=[ɫw])', 'u', description='/o/ > /u/ before /ɫ/')
    # /o, ɔ/ > /ø, œ/ in closed syllables (not adjacent to coronals?)
    word.sub(r'(?<![tdʦszˈ])(ˈ)?ɔ(?![tdʦsz])', r'\1œ', description='/ɔ/ > /œ/ except adjacent to coronal obstruents')
    word.sub(r'(?<![tdʦsznˈ])(ˈ)?o(?![tdʦszn])', r'\1ø', exception=['øx'], description='/o/ > /ø/ except adjacent to coronal obstruents')

    # /ɛ(r)/ > /ɑ~a/
    word.multisub(
        patterns=['ɛr$', 'ɛr?(?=[xkɡ])', 'ɛr?'],
        repls=['ɑr', 'a', 'ɑ'],
        description='/ɛ(r)/ > /ɑ~a/'
    )

    # /e/ merged with /ɛ/
    word.sub('e(?!.̯)', 'ɛ', description='/e/ merged with /ɛ/')

    # /ən/ suffix simplifies to /ə/
    word.sub('ən$', 'ə', description='/ən/ suffix simplifies to /ə/')

    word.sub('ə$', 'a', description='Final /-ə/ > /-a/')

    # /ə/ epenthesis between glide and /r/
    word.sub('̯r', '̯ər', description='/ə/ epenthesis between glide and /ʀ/')

    return word


def toUpperSaxon(word, **kwargs):
    word.set_stage('Upper Saxon')
    
    # /v/ > /f/
    word.sub('v', 'f')
    # Postvocalic /ɡ̊/ > /ɣ/ > /x/
    word.sub(fr'([{VOWELS}][ː̯]?[rʀl]?)ɡ(̊)?(?!ɡ)', r'\1x', description='Postvocalic /ɡ/ > /ɣ/ > /x/')
    # /x/ > /χ/
    word.sub('x', 'χ')
    # /oː/ > /uː/
    word.sub('oː', 'uː')
    # /o/ > /u/ before /l/
    word.sub('o(?=l)', 'u', description='/o/ > /u/ before /l/')
    
    # Syllable-initial /k/ before stressed vowels acquires aspiration
    word.sub_syl('^k(?=[lrn]?ˈ)', 'kʰ', syl_type='ALL', description='Syllable-initial /k/ before stressed vowels acquires aspiration')

    # Binnendeutsche Konsonantenschwächung: all plosives become (voiceless) lenes
    word.multisub(
        patterns=['p͡f', 'pʰ?|b̥?', 'tʰ?|d̥?', rf'k(?![ˈʰ{VOWELS}])', 'k(?!ʰ)', 'ɡ̊?'],
        repls=['b̥͡v̥', 'b̥', 'd̥', 'ɡ̊', 'ɡ̊', 'ɡ̊'],
        description="Binnendeutsche Konsonantenschwächung: plosives become (voiceless) lenes"
    )
    
    # /z/ merged with /s/
    word.sub('z̥?', 's', description='/z/ merged with /s/')
    
    # Stressed vowels lengthen in open syllables
    word.sub_syl(
        rf'(ˈ[{VOWELS}])$', r'\1ː',
        syl_type='OPEN',
        split_affricate=True,
        illegal_onset=['ts', 'lʋ'], # treat affricate /ʦ/ as belonging to two separate syllables /t.s/
        description='Stressed vowels lengthen in open syllables'
    )

    # Loss of gemination
    word.sub(rf'([{CONSONANTS}][̥̊]*)\1', r'\1', description='Loss of gemination')

    # Stressed vowels lengthen before /r/ in coda
    word.sub_syl(rf'(ˈ[{VOWELS}])(?=[rʀ])', r'\1ː', syl_type='CLOSED', description='Vowels lengthen before /r/ in coda')
    # Stressed (non-high) vowels lengthen before /lD/ in coda
    word.sub_syl(rf'(ˈ[{VOWELS}])(?=l[dt])', r'\1ː', syl_type='CLOSED', exception=['[iuɪʊ]ːl[dt]'], description='Vowels lengthen before /lD/ in coda')

    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː')
    # /eː/ > /iː/ (in closed syllables only? e.g. <See>, <schneene> remains unchanged)
    word.sub_syl('eː', 'iː', syl_type='CLOSED', description='/eː/ > /iː/ in closed syllables')
    # /ɛi̯~ei̯/ > /eː/
    word.sub('[eɛ](i̯|j+)', 'eː', description='/ɛi̯~ei̯/ > /eː/')
    # /ou̯/ > /oː/
    word.sub('ou̯', 'oː')
    # /uː, u/ > /ʉː, ɵ/
    word.sub('uː', 'ʉː')
    word.sub('u', 'ɵ', description='Short /u/ > /ɵ/')
    # Short /i/ > /ɪ/
    word.sub('i(?!ː)', 'ɪ', description='Short /i/ > /ɪ/')
    # Short /ɛ/ > /ɑ/
    word.sub('ɛ(?!ː)', 'ɑ', description='Short /ɛ/ > /ɑ/')
    # Short /e/ > /ɛ/
    word.sub('e(?!ː)', 'ɛ', description='Short /e/ > /ɛ/')
    # /ɑ/ > /ʌ/
    word.sub('ɑ', 'ʌ', description='/ɑ/ > /ʌ/')
    # /aɪ̯/ > /ae̯/
    word.sub('aɪ̯', 'ae̯')

    # /ʀ/ > /ʁ̞/
    word.sub('ʀ', 'ʁ̞')
    # Postvocalic /ʁ̞/ > /Vˤ/
    word.multisub(
        patterns=['əʁ̞', rf'(?<=̯)ʁ̞(?!ˈ?[{VOWELS}])', rf'([{VOWELS}]ː?)ʁ̞'],
        repls=['oˤ', r'oˤ', r'\1ˤ'],
        description='Postvocalic /ʁ̞/ > /Vˤ/'
    )
    # /ɛːˤ~eːˤ, iːˤ, ʌːˤ, ʉːˤ/ > /aːˤ, ʌːˤ, ɔːˤ, ʊːˤ/
    word.sub('ʌːˤ', 'ɔːˤ')
    word.sub('[ɛe]ːˤ', 'aːˤ')
    word.sub('iːˤ', 'ʌːˤ')
    word.sub('ʉːˤ', 'ʊːˤ')
    # /oː/ > /ɵː/
    word.sub('oː(?!ˤ)', 'ɵː')
    # /o/ > /ɞ/
    word.sub('o(?![ːˤ])', 'ɞ')
	# /æː/ > /eː/
    word.sub('æː', 'eː')
 
    # /lʦ/ > /ls/
    word.sub('lʦ', 'ls')

    # /ns/ > /nd̥s/ within a syllable
    word.sub_syl('n[sz]', 'nd̥s', description='/ns/ > /nd̥s/')
    
    # /ən/ reduces to /n̩/
    word.multisub(
        patterns=['ŋɡ̊ən', rf'([{VOWELS}]ː?ˤ?)ən', 'ən'],
        repls=['ŋɡ̊ə', r'\1n', 'n̩'],
        description='/ən/ reduces to /n̩~n~ə/'
    )
    # /n̩/ > /m̩/ after labial consonants
    word.sub(r'([bpmʋ]̥?)n̩', r'\1m̩', description='/n̩/ > /m̩/ after labial consonants')
    # Syllabic /n̩/ dropped following /m, n/
    word.sub('(?<=[mn])(n̩|m̩)', '', description='Syllabic /n̩/ dropped following /m, n/')

    # # Final /ə/ is dropped on nouns, not adjectives
    # if word.is_pos(NOUN_TAG) and not word.morph(PLURAL_TAG):
    #     word.sub('ə$', '', description='Final /ə/ is dropped from nouns', uncertain=True)

    # /l/ becomes syllabic in coda after obstruents
    word.sub_syl(rf'([{OBSTRUENTS}])l$', r'\1l̩', syl_type='CLOSED', description='/l/ becomes syllabic in coda after obstruents')

    # Loss of final /n/ after diphthongs
    word.sub(rf'(?<=̯)n$', '', description='Loss of postvocalic final /n/')

    return word


EastCentralGerman = Lect(
    name = "East Central German",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toEastCentralGerman],
    regions = [EastCentralGermany]
)

Yiddish = Lect(
    name = "Yiddish",
    ancestor = EastCentralGerman,
    innovations = [toYiddish],
    regions = [EastPrussia]
)

UpperSaxon = Lect(
    name = "Upper Saxon",
    ancestor = EastCentralGerman,
    innovations = [toUpperSaxon],
)

Wymysorys = Lect(
    name = "Wymysorys",
    ancestor = EastCentralGerman,
    innovations = [toWymysorys],
    regions = [Poland]
)
