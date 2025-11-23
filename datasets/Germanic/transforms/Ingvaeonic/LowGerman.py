from datasets.Germanic.transforms.CommonGermanic import (GermanicAspiration,
                                                         GermanicDevoiceMap)
from datasets.Germanic.transforms.Ingvaeonic.English import MiddleEnglish
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import (
    IngvaeonicUmlaut, ProtoIngvaeonic, i_suffixLoss)
from datasets.Germanic.transforms.regions import (EastFrisia, Eastphalia,
                                                  LowerGermany,
                                                  NortheastGermany,
                                                  NorthernLowerGermany,
                                                  Schleswig, Westphalia)
from histphon.constants import (CONSONANTS, FEMININE_TAG, LIQUIDS, NASALS,
                                NOUN_TAG, OBSTRUENTS, PLURAL_TAG, VERB_TAG,
                                VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Dialect, Lect
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


def toOldSaxon(word, **kwargs):
    word.set_stage('Old Saxon')

    word.end_rule('/z/ final devoicing', error_on_missing=False)

    # /kʷ, ɡʷ/ merged with /k, ɡ/, rounds following stressed vowel
    word.multisub(
        patterns=[rf'([kɡ])ʷˈ[{VOWELS}]', r'([kɡ])ʷ'],
        repls=[r'\1ˈu', r'\1'],
        description='/kʷ, ɡʷ/ merged with /k, ɡ/ with rounding of following stressed vowel'
    )
    # Initial /xʷ/ > /hw/
    word.sub('^xʷ', 'hw', description='Initial /xʷ/ > /hw/')
    # Postvocalic /xʷ/ > /h/
    word.sub('xʷ', 'h', description='Postvocalic /xʷ/ > /h/')
    

    # /θ/ > /d/ adjacent to /l/
    word.multisub(
        patterns=['lθ'],
        repls=['ld'],
        description='/θ/ > /d/ adjacent to /l/'
    )

    # Verbs: /ijɑn/ > /iɑn/
    if VERB_TAG in word.pos:
        word.sub('ijɑn$', 'jɑn', description='Verbs: /ijɑn/ > /jɑn/')

    # /ɑ̃ː/ > /ɔ̃ː/
    word.sub('ɑ̃ː', 'ɔ̃ː')

    # Unstressed long vowels shortened
    if not word.is_pos(VERB_TAG):
        word.sub(rf'(?<![ˈ̯])([{VOWELS}])ː', r'\1', description='Unstressed long vowels shortened')

    # Loss of /-u/ suffix (seemingly only after coronals/dentals?)
    word.sub(rf'([{VOWELS}].*[tdθð])uː?$', r'\1', description='Loss of /-u/ suffix')

    if NOUN_TAG in word.pos and FEMININE_TAG in word.pos:
        # Feminine nouns: /-u/ suffix merged with /-ɑ/
        word.sub('u$', 'ɑ', description='/-u/ suffix merged with /-ɑ/ on feminine nouns')
    else:
        # Masculine/neuter nouns: /-u/ suffix lost
        # Except after /n/ (as in Low Franconian)?
        word.sub('(?<!n)u$', '', description='/-u/ suffix lost on masculine/neuter nouns')

    # Break up illegal consonant clusters at end of words
    word.set_rule(
        patterns=[fr'([{OBSTRUENTS}])([{LIQUIDS}{NASALS}])$'],
        repls=[r'\1ɑ\2'],
        description='Insert /ɑ/ to break up illegal consonant clusters at end of words',
        id='word-final cluster resolution',
        immediate=True
    )
    # Final /ɛr/ > /ɑr/ analogously with epenthetic vowel
    word.sub('ɛr$', 'ɑr', description='Final /ɛr/ > /ɑr/')


    # /-i/ suffix lost after onset of umlaut in Anglo-Frisian, but umlaut follows loss of /-i/ suffix in Low German
    word = i_suffixLoss(word)
    word = IngvaeonicUmlaut(word)

    # Stressed /ɔː/ > /oː/
    word.sub('ˈɔː', 'ˈoː', description='Stressed /ɔː/ > /oː/')

    # Diphthongs monophthongize /ɑi̯, ɑu̯, øy̯/ > /ɛː, ɔː, øː/
    word.multisub(
        patterns=['[ɑæ]i̯', 'ɑu̯', 'øy̯'],
        repls=['ɛː', 'ɔː', 'øː'],
        description='/ɑi̯~æi̯, ɑu̯, øy̯/ > /ɛː, ɔː, øː/'
    )

    # /eu̯/ > /io̯/
    word.sub('eu̯', 'io̯')
    
    # Short /e/ > /ɛ/
    word.sub('e(?!ː|.?̯)', 'ɛ', description='Short /e/ > /ɛ/')
    # Short /o/ > /ɔ/
    word.sub('o(?!ː|.?̯)', 'ɔ', description='Short /o/ > /ɔ/')

    # Double /ɣɣ, ββ, hh/ undergo fortition to /ɡɡ, bb, xx/
    word.sub('ɣɣ', 'ɡɡ', description='Fortition: /ɣɣ/ > /ɡɡ/')
    word.sub('ββ', 'bb', description='Fortition: /ββ/ > /bb/')
    word.sub('hh', 'xx', description='Fortition: /hh/ > /xx/')

    # /ɣ/ > /ʝ/ before front vowels
    # Except in northwestern dialects
    if not word.in_region(EastFrisia, Schleswig):
        word.sub(r'ɣ(?=ˈ?[iɪyʏeɛøœj])', 'ʝ', description='/ɣ/ > /ʝ/ before front vowels')

    # /β/ > /v/
    word.sub('β', 'v')

    # Intervocalic /f, θ, s/ > /ð, z/
    word.multisub(
        patterns=[rf'([{VOWELS}][̯̃ː]*r?)f(?=ˈ?[{VOWELS}lr])',
                  rf'([{VOWELS}][̯̃ː]*r?)θ(?=ˈ?[{VOWELS}lr])',
                  rf'([{VOWELS}][̯̃ː]*r?)s(?=ˈ?[{VOWELS}])'],
        repls=[r'\1v', r'\1ð', r'\1z'],
        exception=['rz'],
        #id='Intervocalic fricative voicing',
        description='Intervocalic /f, θ, s/ > /v, ð, z/'
    )
    
    # /v, z, ɣ/ in coda fully merged with /f, s, x/
    word.multisub(
        patterns=['v̥?$', 'z̥?$', 'ɣ[̥̊]?$'],
        repls=['f', 's', 'x'],
        description='/v, z, ɣ/ in coda fully merged with /f, s, x/'
    )

    # Loss of /-i/ suffix from plural nouns
    # Not in Westphalia or Eastphalia
    if not word.in_region(Westphalia, Eastphalia):
        if NOUN_TAG in word.pos and PLURAL_TAG in word.morph:
            word.sub(rf'i$', '', description='Loss of /-i/ suffix from plural nouns')

    return word


@loanword_source
def toMiddleLowGerman(word, **kwargs):
    word.set_stage('Middle Low German')

    # Initial /h/ dropped before another consonant
    word.sub(rf'^h(?=[{CONSONANTS}])', '', description='Initial /h/ dropped before another consonant')

    # Verbs: /iɑn/ > /ɛn/
    if VERB_TAG in word.pos:
        word.sub('jɑn$', 'ɛn', description='Verbs: /jɑn/ > /ɛn/')

    # /iu̯, io̯/ > /eː/
    word.multisub(
        patterns=['iu̯|i̯uː', 'io̯|iːy̯'],
        repls=['yː', 'eː'],
        description='/iu̯, io̯, iːy̯/ > /yː, eː/'
    )

    # /θ, ð/ > /d/
    word.sub('[θð]', 'd', description='/θ, ð/ > /d/')

    # /hw/ > /w/
    word.sub('hw', 'w')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{CONSONANTS}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # /xs/ > /ss/
    word.sub('xs', 'ss')

    # /sk, sʧ(i)/ > /ʃ/
    if word.in_region(Westphalia):
        # Westphalia: syllable onset > /ʃ/, /ʃk/ elsewhere
        word.sub_syl(rf'^sk', 'ʃ', syl_type='ALL', description='/sk/ > /ʃ/ in syllable onset')
        word.sub(rf'sk', 'ʃk', description='/sk/ > /ʃk/ in syllable coda')

    # East Frisian: /sk/ remains unchanged
    elif word.in_region(EastFrisia):
        word.sub(rf'(?<![{CONSONANTS}])w', 'v', description='/w/ > /v/')

    else:
        word.sub(rf'^sk(i(ˈ?[{VOWELS}]|$))?', 'ʃ', description='Word-initial /sk/ > /ʃ/')
        word.sub(rf'sk(i(ˈ?[{VOWELS}]|$))?', 'ʃʃ', description='/sk/ > /ʃʃ/')

    # /w/ > /ʋ/
    word.sub('w', 'ʋ')
    if word.in_region(Eastphalia, NortheastGermany, Schleswig):
        # /ʋ/ > /v/
        word.sub('ʋ', 'v')
    elif word.in_region(Westphalia, EastFrisia):
        # Westphalia and East Frisia: /ʋ/ > /v/ except as non-initial component of clusters
        word.sub(rf'(?<![{CONSONANTS}])ʋ', 'v', description='/ʋ/ > /v/')
    
    # Nasals restored from nasal vowels before former fricatives: ṼːF > VnF
    # only before former /θ, ð/ (now /d/) and /ʃ/
    # when this occurs, [ɔ̃ː] (from /ɑNF/) reverts to [ɑn]
    word.multisub(
        patterns=['ɔ̃ː(?=[dʃ]|sk)', rf'([{VOWELS}])̃ː([dʃ]|sk)'],
        repls=['ɑ̃ː', r'\1n\2'],
        description='Nasals restored from nasal vowels before (former) fricatives: ṼːF > VːnF'
    )
    # Other nasal vowels lost
    word.sub('̃', '', description='Loss of nasal vowels')

    # Borrowings from Middle English
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT
        ],
        patterns=['ɔː'],
        repls=['oː'],
        source=MiddleEnglish,
        description="Borrowed from Middle English"
    )

    # Unstressed vowels reduce to /ə/ (copied from Dutch)
    word.multisub(
        patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    # Postvocalic /h/ > deleted
    word.sub(fr'([{VOWELS}][ː̯]?)h', r'\1', description='Postvocalic /h/ deleted')

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{CONSONANTS}])([{CONSONANTS}])j', r'\1', description='/j/ is lost following two consonants')

    # Breaking: short vowels in stressed open syllables diphthongize
    word.multisub(
        patterns=['ˈ[æɛ](?![ː̯]|.̯)',
                  'ˈ[ie](?![ː̯]|.̯)',
                  'ˈu(?![ː̯]|.̯)',
                  'ˈ[yø](?![ː̯]|.̯)',
                  'ˈɔ(?![ː̯]|.̯)',
                  'ˈœ(?![ː̯]|.̯)',
                  'ˈɑ(?![ː̯]|.̯)',
        ],
        #repls=['ˈɪɛ̯', 'ˈɪə̯', 'ˈʊə̯', 'ˈʏə̯', 'ˈʊɒ̯', 'ʏœ̯', 'ɔɑ̯'],
        repls=['ˈɛɛ̯', 'ˈee̯', 'ˈuu̯', 'ˈøø̯', 'ˈɔɔ̯', 'ˈœœ̯', 'ˈɑɑ̯'],
        syl_type='OPEN',
        illegal_onset=['ŋ'],
        coda_glide_as_open=False,
        description='Breaking: short vowels in stressed open syllables lengthen into diphthongs'
    )
    
    # Hiatus resolution
    word.sub(rf'([{VOWELS}][ː̯]?)ə', r'\1', description='Hiatus resolution')

    # Lengthening of stressed vowels before /r/ + dental consonant (shared with Dutch)
    word.multisub(
        patterns=[
            rf'ˈ([ɛeɔoø])r([td])',
            rf'ˈ([{VOWELS}])rn',
        ],
        repls=[r'ˈ\1\1̯r\2', r'ˈ\1\1̯rn'],
        description='Stressed vowels before /r/ + dental consonant lengthen into diphthongs' 
    )
    # Stressed vowel lengthens before final /l/
    word.sub(rf'ˈ([{VOWELS}])l$', r'ˈ\1\1̯l', description='Stressed vowels before final /l/ lengthen into diphthongs')
    # /ɑ/ > /ɔ/ before /l/ plus dental consonant
    # unclear if it was first lengthened?
    word.sub('ɑ(?=l[td])', 'ɔ', description='/ɑ/ > /ɔ/ before /l/')

    # /u/ > /ɔ/ before /r/
    if not word.in_region(EastFrisia, Westphalia):
        word.sub('u(?=r)', 'ɔ', description='/u/ > /ɔ/ before /r/')

    # Loss of gemination
    word.set_rule(func=degeminate, phones=list(CONSONANTS), description='Loss of gemination')

    if not word.in_region(Schleswig): # 'Westphalia'
        lowGermanDevoiceMap = GermanicDevoiceMap()
        lowGermanDevoiceMap['ʝ'] = 'ç'
        word.set_rule(finalDevoicing,
                    phones=['b', 'd', 'ɡ', 'ʝ'],
                    devoice_dict=lowGermanDevoiceMap,
                    id='final devoicing stage 2',
                    description='Final obstruent devoicing (second stage: stops)')

    # Schwa deletes between sonorant and obstruent
    word.multisub(
        patterns=[fr'([lrmnŋjwʋ])ə(?=[{OBSTRUENTS}])', rf'([{CONSONANTS}])\1\1'], 
        repls=[r'\1', r'\1\1'],
        exception=[rf'[{CONSONANTS}]r$', rf'[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}][̥̊]$'],
        description='Schwa deletes between sonorant and obstruent'
    )


    return word


@loanword_source
def toModernLowGerman(word, **kwargs):
    if word.in_region(Westphalia):
        word.set_stage("Westphalian")
    elif word.in_region(Eastphalia):
        word.set_stage("Eastphalian")
    elif word.in_region(EastFrisia):
        word.set_stage("East Frisian")
    elif word.in_region(Schleswig):
        word.set_stage("Schleswigian")
    elif word.in_region(NortheastGermany):
        word.set_stage("East Low German")
    else:
        word.set_stage("Modern Low German")
    
    if word.in_region(Eastphalia):
        # Intervocalic /d/ > /ð/ > ∅
        word.sub(rf'([{VOWELS}][ː̯]?r?)d(?=[{VOWELS}])', r'\1', description='Intervocalic /d/ > /ð/ > ∅')
    elif word.in_region(NortheastGermany):
        # Intervocalic /d/ > /ɾ/
        word.sub(rf'([{VOWELS}][ː̯]?r?)d(?=[{VOWELS}])', r'\1ɾ', description='Intervocalic /d/ > /ɾ/')
    
    # /ən/ reduces to /-n̩/
    word.end_rule(id='word-final cluster resolution', error_on_missing=False)
    word.multisub(
        patterns=[fr'(?<![{VOWELS}])ən', 'ən'],
        repls=['n̩', 'n'],
        description='/ən/ reduces to /-n/'
    )

    # Schwa deletes between two consonants
    word.multisub(
        patterns=[fr'([{CONSONANTS}])ə(?=[{CONSONANTS}])', rf'([{CONSONANTS}])\1\1'], 
        repls=[r'\1', r'\1\1'],
        exception=[rf'[{CONSONANTS}]r$', rf'[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}][̥̊]$'],
        description='Schwa deletes between two consonants'
    )
    # Contrarily, schwa inserted between a consonant and word-final /r/
    word.set_rule(patterns=[fr'([{CONSONANTS}])r$'], repls=[r'\1ər'], description='Schwa inserted between a consonant and word-final /r/')
    # Sonorant consonant then becomes syllabic
    word.set_rule(
        patterns=[fr'([{OBSTRUENTS}mnŋl]+)([{NASALS}{LIQUIDS}])$'],
        repls=[r'\1\2̩'],
        exception=['ll̩$'],
        description='Final sonorant after an obstruent becomes syllabic'
        )

    # Intervocalic /nd/ > /nn/
    word.sub(fr'nd(?=[{VOWELS}n])', 'nn')

    # /ɣ/ > /ɡ/ before nasals
    word.sub('ɣ(?=[mnŋ])', 'ɡ', description='/ɣ/ > /ɡ/ before nasals')
    # /v/ > /b/ before nasals in Eastphalian and East Low German
    if word.in_region(Eastphalia, NortheastGermany):
        word.sub('v(?=[mnŋ])', 'b', description='/v/ > /b/ before nasals')

    # Final /xt/ reduces to /x/
    if word.in_region(Schleswig):
        word.sub('([xç])[td]$', r'\1', description='Final /xt, çt/ reduce to /x, ç/')

    if not word.in_region(Eastphalia):
        # Final /ə/ is dropped and blocks final devoicing from occurring, as if the /ə/ were still present
        # Lengthens preceding vowel
        #word.end_rule('final devoicing stage 1')
        if word.in_region(Westphalia):
            # Final /ə/ is dropped in nouns whose stem ends in a voiced plosive
            if NOUN_TAG in word.pos:
                word.sub(rf'([{VOWELS}]ː?[bdɡ])ə$', r'\1',
                         uncertain=True,
                         description='Final /ə/ is dropped in nouns whose stem ends in a voiced plosive')
            else:
                # on non-nouns (adjectives, numerals) final /ə/ is dropped across the board (unsure)
                word.sub('ə$', '', 'Final /ə/ is dropped', uncertain=True)
        else:
            if not word.in_region(Schleswig): # Northern Low Saxon never had stage 2
                word.end_rule('final devoicing stage 2')
            word.multisub(
                patterns=[
                    rf'([{VOWELS}]ː?)(.̯)?([ptkfθsxχmnŋlr]+)ə$',
                    rf'([{VOWELS}]ː?)(.̯)?([bdɡvðzɣʝ]+)ə$',
                ],
                repls=[r'\1ː\2\3', r'\1ː\2\3'],
                description='Final /ə/ is dropped with compensatory lengthening of preceding vowel'
            )
            if not word.in_region(Eastphalia):
                word.sub('ə$', '', 'Final /ə/ apocope')
            if not word.in_region(EastFrisia):
                # Overlong vowels merged with long vowels except in East Frisia
                word.sub('ːː', 'ː', description='Overlong vowels are merged with long vowels')
    
    # /ʝ/ merged with /ç/ in coda
    if word.in_region(EastFrisia):
        word.sub('ʝ$', 'ɣ', description='/ʝ/ merged with /ɣ/ in coda')
    else:
        word.sub('ʝ$', 'ç', description='/ʝ/ merged with /ç/ in coda')

    # /ŋɡ/ > /ŋ/ (when?)
    word.sub(fr'ŋ[ɡ]̊?(?=$|[{VOWELS}r]|.̩)', 'ŋ', description='/ŋɡ, ŋk/ > /ŋ/')

    # Northern Low Saxon and East Low German
    if not word.in_region(Westphalia, Eastphalia, EastFrisia):
        # Allophonic aspiration of voiceless stops before stressed syllables
        # No aspiration in Westphalian or Eastphalian or East Frisian
        word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    if not word.in_region(Westphalia):
        # /s/ > /z/ in syllable onset unless followed by another consonant
        word.sub_syl(f'^s(?!{[CONSONANTS]})', 'z', syl_type='ALL', description='/s/ > /z/ in syllable onset')

        if not word.in_region(Eastphalia):
            # /ɣ/ > /ɡ/ in syllable onset (but not intervocalically)
            word.sub_syl('^ɣ', 'ɡ', syl_type='ALL', exception=[rf'([{VOWELS}̯ː])ɡ(?=[ˈ{VOWELS}])'], description='/ɣ/ > /ɡ/ in syllable onset')

    # /ɣ/ palatalizes to /ç/ except after back vowels
    if not word.in_region(EastFrisia):
        word.set_rule(
            patterns=[r'([iyɪʏeɛøœəɐ][̯ː]?)(ɣ̊?|x)', rf'([{VOWELS}][ː̯]?r?)ç(?=[{VOWELS}])'],
            repls=[r'\1ç', r'\1ʝ'],
            description='/x~ɣ/ palatalizes to /ç~ʝ/ except after back vowels'
        )
    if word.in_region(Schleswig):
        word.sub_syl('^j', 'ʒ', syl_type='ALL', description='/j/ > /ʒ/ in onset')
    if word.in_region(Westphalia):
        word.sub('ʝ', 'ç')

    # Short /æ/ > /ɛ/
    word.sub('æ(?!ː|.?̯)', 'ɛ')
    # /æː/ > /eː/
    if not word.in_region(EastFrisia):
        word.sub('æː', 'eː')

    # Westphalian
    if word.in_region(Westphalia):
        # /ɣ/ > /x/ in syllable onset
        word.sub_syl('^ɣ|ɣ̊', 'x', syl_type='ALL', description='Westphalia: /ɣ/ merged with /x/')
        
        # /øː/ lowers to /œː/ before /r/
        word.sub('øː(?=r)', 'œː', description='/øː/ lowers to /œː/ before /r/')

    # /øː/ > /œy̯~ɔʏ̯/
    elif word.in_region(EastFrisia):
        # /œː/ > /œy̯/
        word.sub('œː+(?!r|œ̯)', 'œy̯', description='/œː/ > /œy̯/')
        # /øː/ > /œː/
        word.sub('øː(?!ø̯)', 'œː')
    elif word.in_region(Eastphalia):
        word.sub('øː(?=r)', 'œː', description='/øː/ lowers to /œː/ before /r/')
        word.sub('œː', 'ɔʏ̯')
    elif word.in_region(NortheastGermany):
        word.sub('œː', 'ɔʏ̯')
    else:  # Northern Low Saxon
        # /øː/ > /ɔʏ̯/
        # not before tautosyllabic /r/
        word.sub_syl('(øː|œː)(?!r|[øœ]̯)', 'ɔʏ̯', description='/øː, œː/ > /ɔʏ̯/')
        
        # Schleswigian: /ɣ/ merged with /ç/
        word.sub('ɣ', 'ç', description='Schleswigian: /ɣ/ merged with /ç/')
    
    # /øø̯/ > /øː/
    word.multisub(
        patterns=['øø̯'],
        repls=['øː'],
        description='/øø̯/ > /øː/'
    )

    if word.in_region(Schleswig):
        # /oː, ɔɔ̯/ merge with /ɔː/, then all later diphthongize
        word.sub('oː|ɔɔ̯', 'ɔː', description='/oː, ɔɔ̯/ merge with /ɔː/')
        # /ɛː/ merges with /eː/
        word.sub('ɛː(?!ɛ̯)', 'eː', description='/ɛː/ merges with /eː/')

    # Westphalian breaking: /ɛɛ̯, ee̯, uu̯/ > /ɪɛ̯, ɪə̯, uə̯/
    if word.in_region(Westphalia):
        word.multisub(
            patterns=['ɛɛ̯(?![rn])', 'ee̯', 'uu̯'],
            repls=['ɪɛ̯', 'ɪə̯', 'uə̯'],
            syl_type='ALL',
            description='Westphalian breaking: /ɛɛ̯, ee̯, uu̯/ > /ɪɛ̯, ɪə̯, uə̯/'
        )

    # Eastphalian & Eastern Low German
    if word.in_region(Eastphalia):
        # /oː, eː/ > /aʊ̯, aɪ̯/
        word.multisub(
            patterns=['oː(?!.̯)', 'eː(?!.̯)'],
            repls=['aʊ̯', 'aɪ̯'],
            description='/oː, eː/ > /aʊ̯, aɪ̯/'
        )
        # /ɛː, ɛ(ː)ɛ̯/ > /aɪ̯/ before tautosyllabic dentals
        word.sub_syl(r'((ɛː?ɛ̯)|(ɛː))(?=[ntd])', 'aɪ̯', syl_type='CLOSED', description='/ɛː, ɛ(ː)ɛ̯/ > /aɪ̯/ before dentals')
        # /ɔː, ɛː/ > /oː, eː/
        word.multisub(
            patterns=['ɔː(?!.̯)', 'ɛː(?!.̯)'],
            repls=['oː', 'eː'],
            description='/ɔː, ɛː/ > /oː, eː/'
        )
        # Monophthongization of lengthened vowels (now diphthongs)
        word.sub(rf'([{VOWELS}])\1̯', r'\1ː', description='Monophthongization: /VV̯/ -> /Vː/')
        # /ɑː/ > /ɒː/
        word.sub('ɑː', 'ɒː')

    elif word.in_region(NortheastGermany):
        # /oː, eː~ɛː/ > /aʊ̯, aɪ̯/
        word.multisub(
            patterns=['oː(?!.̯)', '[eɛ]ː(?!.̯)'],
            repls=['aʊ̯', 'aɪ̯'],
            description='/oː, eː~ɛː/ > /aʊ̯, aɪ̯/'
        )
        # Monophthongization of lengthened vowels (now diphthongs)
        word.sub(rf'([{VOWELS}])ː?\1̯', r'\1ː', description='Monophthongization: /V(ː)V̯/ -> /Vː/')
        # /ɑː/ > /ɒː/
        word.sub('ɑː', 'ɒː')

    elif word.in_region(Westphalia, Schleswig):
        # /ɔː, eː/ > /aʊ̯, aɪ̯/
        # Westphalian: not before /r/
        word.multisub(
            patterns=['ɔː', 'eː(?!.̯)'],
            repls=['aʊ̯', 'aɪ̯'],
            exception=[r'(aʊ̯|aɪ̯)r'] if word.in_region(Westphalia) else None,
            description=f'/ɔː, eː/ > /aʊ̯, aɪ̯/'
        )
        # /ɛɛ̯/ > /aɪ̯/ before /n/ (dentals?)
        word.sub('ɛɛ̯(?=n)', 'aɪ̯', description='/ɛɛ̯/ > /aɪ̯/ before /n/')
        # /ɛː, ɛːɛ̯, eːe̯/ > /eː/
        word.sub('ɛː(ɛ̯)?|eː?e̯', 'eː', description='/ɛː, ɛːɛ̯, e(ː)e̯/ > /eː/')
        # Word-final /eː/ > /aɪ̯/
        #word.sub('eː$', 'aɪ̯', description='Word-final /eː/ > /aɪ̯/')
        # Remaining /ɛɛ̯/ > /ɛː/ (Westphalian) or /eː/ (Schleswigian)
        if word.in_region(Westphalia):
            word.sub('ɛɛ̯', 'ɛː')
        elif word.in_region(Schleswig):
            word.sub('ɛɛ̯', 'eː')
        # /œː/ > /øː/ except before /r/
        word.sub('œː(?!r)', 'øː')
        # /ɑː, ɑɑ̯/ > /ɔː/
        word.sub('ɑː(ɑ̯)?|ɑɑ̯', 'ɔː', description='/ɑː, ɑɑ̯, ɑːɑ̯/ > /ɔː/')
        if word.in_region(Westphalia):
            word.sub('ɔɔ̯', 'ʊɔ̯')

    elif word.in_region(EastFrisia):
        # East Frisian Low Saxon
        # /oː, eː~ɛː/ > /ɑʊ̯, æɪ̯/
        word.multisub(
            patterns=['oː(?!.̯)', '[eɛ]ː(?!.̯|ː)', 'æː(?!.̯|ː)'],
            repls=['ɑʊ̯', 'æɪ̯', 'ɛə̯'],
            description='/oː, eː~ɛː, æː/ > /ɑʊ̯, æɪ̯, ɛə̯/'
        )
        # Monophthongization of lengthened vowels (now diphthongs)
        # /ɑɑ̯, ee̯~ɛɛ̯, oo̯~ɔɔ̯, øø̯/ > /ɑː, eː, oː, øː/
        word.multisub(
            patterns=['ɑɑ̯', r'([eɛ])\1̯', r'([oɔ])\1̯', 'øø̯|œœ̯', 'uu̯'], # œœ̯
            repls=['ɑː', 'eː', 'ɔː', 'øː', 'uː'],
            description='Monophthongization: /ɑɑ̯, ee̯~ɛɛ̯, oo̯~ɔɔ̯, øø̯~œœ̯, uu̯/ > /ɑː, eː, ɔː, øː, uː/'
        )
        # /ɑː, ɑːɑ̯/ > /ɒː, ɒːɒ̯/
        word.multisub(
            patterns=['ɑːɑ̯', 'ɑː'],
            repls=['ɒːɒ̯', 'ɒː'],
            description='/ɑː, ɑːɑ̯/ > /ɒː, ɒːɒ̯/'
        )
        # /ɒː/ > /ɔː/ before /r/
        word.sub('ɒː(?=r)', 'ɔː', description='/ɒː/ > /ɔː/ before /r/')
        # /ɛːɛ̯/ > /ɛː/
        word.sub('ɛːɛ̯', 'ɛː')
        # /ɛː/ > /eː/
        word.sub('ɛː', 'eː')
        # Final /iː/ > /eɪ̯/
        word.sub('iː$', 'eɪ̯')
        
        # /øːø̯/ > /œː/
        word.sub('øːø̯', 'œː', description='/øːø̯/ > /œː/')

        # Overlong /æːː, eːː/ > /æːæ̯/
        word.sub('[æe]ːː', 'æːæ̯', description='Overlong /æːː, eːː/ > /æːæ̯/')
        # Overlong /ɒːː/ > /ɒːɒ̯/ except before /n/
        word.sub('ɒːː(?!n)', 'ɒːɒ̯', description='Overlong /ɒːː/ > /ɒːɒ̯/')
        # Overlong /ɔːː/ > /oːo̯/
        word.sub('ɔːː', 'oːo̯', description='Overlong /ɔːː/ > /oːo̯/')        
        # Overlong /œːː/ > /øːø̯/
        word.sub('œːː', 'øːø̯', description='Overlong /œːː/ > /øːø̯/')
        # Overlong /uːː/ > /uːu̯/ before labials and /l/
        word.sub('uːː(?=[fvbpml])', 'uːu̯', description='Overlong /uːː/ > /uːu̯/ before labials and /l/')
        # Other overlong vowels are merged with long vowels
        word.sub('ːː', 'ː', description='Overlong vowels are merged with long vowels')
    
    if word.in_region(NortheastGermany):
        # /ɔː/ > /oː/
        word.sub('ɔː', 'oː')
        # /eː, oː, ɒː, øː/ raise to /iː, uː, ɔː/ before /r/
        word.multisub(
            patterns=['eːr', 'oːr', 'ɒːr', 'øːr'],
            repls=['iːr', 'uːr', 'ɔːr', 'yːr'],
            syl_type='CLOSED',
            illegal_onset=['r'],
            description='/eː, oː, ɒː, øː/ raise to /iː, uː, ɔː, yː/ before /r/'
        )

    if word.in_region(Westphalia, Schleswig, NortheastGermany):
        # /s/ > /ʃ/ in syllable onset when followed by another consonant
        if word.in_region(Schleswig):
            exception = ["ʃl"]  # <sl> does not change to /ʃl/ in Schleswigian
        else:
            exception = None
        word.sub_syl(f'^s(?={[CONSONANTS]})', 'ʃ', syl_type='ALL', exception=exception, description='/s/ > /ʃ/ in syllable onset before another consonant')

    # East Low German: /aɪ̯/ > /ae̯/
    if word.in_region(NortheastGermany):
        word.sub('aɪ̯', 'ae̯')

    # Short vowels lower/laxen
    vowelLaxeningPatterns = [
        rf'i(?![ː̯]|.̯)',
        rf'y(?![ː̯]|.̯)',
        rf'u(?![ː̯]|.̯)',
        rf'o(?![ː̯]|.̯)',
        rf'e(?![ː̯]|.̯)',
    ]
    vowelLaxeningRepls = ['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ']
    if not word.in_region(EastFrisia):
        vowelLaxeningPatterns.append(rf'ɑ(?![ː̯]|.̯)')
        vowelLaxeningRepls.append('a')
    word.set_rule(
        patterns=vowelLaxeningPatterns,
        repls=vowelLaxeningRepls,
        id='Germanic short vowel laxening',
        description='Short vowels laxen and/or lower'
    )

    if word.in_region(EastFrisia):
        word.sub('x', 'χ')

    # Assimilation of /-(e)n/ to preceding consonants
    # /-(e)n/ > /-m/ following labials
    if word.in_region(Schleswig):
        word.sub(r'(?<=[pbvʋfm])n̩', r'm̩', description='/-(e)n/ > /-m/ following labials')
    else:
        word.sub(r'(?<=[pbvʋf])n̩', r'm̩', description='/-(e)n/ > /-m/ following labials')
    # /-(e)n/ > /-ŋ/ following velars
    word.sub(r'(?<=[kɡçxɣ])n̩', r'ŋ̩', description='/-(e)n/ > /-ŋ/ following velars')
    if word.in_region(Schleswig):
        # Voiced obstruents assimilate into /-m̩, -n̩, -ŋ̩/ after long vowels/diphthongs
        word.multisub(
            patterns=[r'(?<=[ː̯])([bv])m̩$', r'(?<=[ː̯])([ɡɣ])ŋ̩$', r'(?<=[ː̯])dn̩$'],
            repls=[r'm̩', r'ŋ̩', 'n̩'],
            description='Voiced obstruents assimilate into /-m̩, -n̩, -ŋ̩/'
        )

    # Northern Low Saxon: voiceless consonants following stressed vowels become voiced (as in Danish)
    if word.in_region(Schleswig):
        word.set_rule(
                patterns=[
                        rf'([{VOWELS}]ː?([{VOWELS}]̯)?[ml]?)p',
                        rf'([{VOWELS}]ː?([{VOWELS}]̯)?[xnl]?)t',
                        rf'([{VOWELS}]ː?([{VOWELS}]̯)?[ŋl]?)k',
                        r'([bdɡ])[̥̊]',
                        ],
                repls=[r'\1b', r'\1d', r'\1ɡ', r'\1'],
                id='Schleswigian lenition',
                description='Lenition: /p, t, k/ following stressed vowels > /b, d, ɡ/'
            )


    # Loans into North Frisian
    word.loan_into(
        etyma=[
            "brˈɔːθɛːr", # BROTHER
            "wˈɛːpnɑ̃", # WEAPON
            "wˈundrɑ̃", # WONDER
        ],
        target_lects=["Modern North Frisian"]
    )

    # Postvocalic /r/ is vocalized to /ɐ̯/ (/æ/ in East Low German)
    if word.in_region(NortheastGermany):
        target = 'æ'
    else:
        target = 'ɐ'
    word.multisub(
        patterns=['ərə?', rf'([{VOWELS}][ː̯]?)r(?!ˈ?[{VOWELS}])', r'([ɐæ])n̩', 'rə'],
        repls=[target, rf'\1{target}', r'\1n', target],
        description=f'Postvocalic /r/ is vocalized to /{target}/')
    if word.in_region(Schleswig, Westphalia, EastFrisia):
        word.multisub(
            patterns=['ˈaː?ɐ', '(?<!ˈ)[aɑ]ɐ', 'ɔɐ(?!ç)', 'ʊɔ̯ɐ'],
            repls=['ˈaː', 'ɐ', 'ʊɔ̯' if word.in_region(Westphalia) else 'ɔː', 'ɔː'],
            description='Hiatus resolution'
        )

    return word


OldSaxon = Lect(
    name = "Old Saxon",
    ancestor = ProtoIngvaeonic,
    innovations = [toOldSaxon],
    regions=[LowerGermany]
)

MiddleLowGerman = Lect(
    name = "Middle Low German",
    ancestor = OldSaxon,
    innovations = [toMiddleLowGerman],
)

ModernLowGerman = Lect(
    name="Modern Low German",
    ancestor = MiddleLowGerman,
    innovations = [toModernLowGerman],
)

NorthernLowSaxon = Dialect(
    ModernLowGerman,
    name = "Northern Low Saxon",
    regions=[Schleswig],
)

Westphalian = Dialect(
    ModernLowGerman,
    name = "Westphalian",
    regions=[Westphalia],
)

Eastphalian = Dialect(
    ModernLowGerman,
    name = "Eastphalian",
    regions=[Eastphalia],
)

EastLowGerman = Dialect(
    ModernLowGerman,
    name = "East Low German",
    regions=[NortheastGermany],
)

EastFrisianLowSaxon = Dialect(
    ModernLowGerman,
    name = "East Frisian Low Saxon",
    regions = [EastFrisia],
)
