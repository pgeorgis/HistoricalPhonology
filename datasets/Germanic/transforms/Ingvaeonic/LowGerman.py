from collections import defaultdict
import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from phonUtils.initPhoneData import nasals, liquids
from phonUtils.phonTransforms import finalDevoicing, degeminate
from histphon.constants import vowels, consonants, obstruents, fricatives
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect, Dialect
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration, GermanicDevoiceMap
from datasets.Germanic.transforms.EarlyGermanic import ProtoWestGermanic
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import toIngvaeonic
from datasets.Germanic.transforms.Ingvaeonic.English import MiddleEnglish
from datasets.Germanic.transforms.regions import LowerGermany, Schleswig, Westphalia, Eastphalia, NortheastGermany, EastFrisia 


def toOldSaxon(word, **kwargs):
    word.set_stage('Old Saxon')

    word.end_rule('/z/ final devoicing')

    # /θ/ > /d/ adjacent to /l/
    word.multisub(
        patterns=['lθ'],
        repls=['ld'],
        description='/θ/ > /d/ adjacent to /l/'
    )

    # Verbs: /ijɑn/ > /iɑn/
    if 'VERB' in word.pos:
        word.sub('ijɑn$', 'jɑn', description='Verbs: /ijɑn/ > /jɑn/')

    # /ɑ̃ː/ > /ɔ̃ː/
    word.sub('ɑ̃ː', 'ɔ̃ː')

    # Unstressed long vowels shortened
    word.sub(rf'(?<![ˈ̯])([{vowels}])ː', r'\1', description='Unstressed long vowels shortened')

    # Loss of /-u/ suffix (seemingly only after coronals/dentals?)
    word.sub(rf'([{vowels}].*[tdθð])uː?$', r'\1', description='Loss of /-u/ suffix')

    if "NOUN" in word.pos and "FEM" in word.pos:
        # Feminine nouns: /-u/ suffix merged with /-ɑ/
        word.sub('u$', 'ɑ', description='/-u/ suffix merged with /-ɑ/ on feminine nouns')
    else:
        # Masculine/neuter nouns: /-u/ suffix lost
        # Except after /n/ (as in Low Franconian)?
        word.sub('(?<!n)u$', '', description='/-u/ suffix lost on masculine/neuter nouns')

    # Break up illegal consonant clusters at end of words
    word.add_illegal_sequence(
        fr'([{obstruents}])([{"".join(liquids.union(nasals))}])$',
        r'\1ɑ\2',
        description='Insert /ɑ/ to break up illegal consonant clusters at end of words',
        immediate=True
    )
    # Final /ɛr/ > /ɑr/ analogously with epenthetic vowel
    word.sub('ɛr$', 'ɑr', description='Final /ɛr/ > /ɑr/')

    # Stressed /ɔː/ > /oː/
    word.sub('ˈɔː', 'ˈoː', description='Stressed /ɔː/ > /oː/')

    # Diphthongs monophthongize /ɑi̯, ɑu̯, øy̯/ > /ɛː, ɔː, øː/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯', 'øy̯'],
        repls=['ɛː', 'ɔː', 'øː'],
        description='/ɑi̯, ɑu̯, øy̯/ > /ɛː, ɔː, øː/'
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
    word.sub(r'ɣ(?=ˈ?[iɪyʏeɛøœj])', 'ʝ', description='/ɣ/ > /ʝ/ before front vowels')

    # /β/ > /v/
    word.sub('β', 'v')

    # Intervocalic /θ, s/ > /ð, z/
    word.multisub(
        patterns=[rf'([{vowels}][̯̃ː]*r?)θ(?=ˈ?[{vowels}lr])', rf'([{vowels}][̯̃ː]*r?)s(?=ˈ?[{vowels}])'],
        repls=[r'\1ð', r'\1z'],
        exception=['rz'],
        #id='Intervocalic fricative voicing',
        description='Intervocalic /θ, s/ > /ð, z/'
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
        if 'NOUN' in word.pos and 'PL' in word.pos:
            word.sub(rf'i$', '', description='Loss of /-i/ suffix from plural nouns')

    return word


@loanword_source
def toMiddleLowGerman(word, **kwargs):
    word.set_stage('Middle Low German')

    # Initial /h/ dropped before another consonant
    word.sub(rf'^h(?=[{consonants}])', '', description='Initial /h/ dropped before another consonant')

    # Verbs: /iɑn/ > /ɛn/
    if 'VERB' in word.pos:
        word.sub('jɑn$', 'ɛn', description='Verbs: /jɑn/ > /ɛn/')

    # /iu̯, io̯/ > /eː/
    word.multisub(
        patterns=['iu̯|i̯uː', 'io̯'],
        repls=['yː', 'eː'],
        description='/iu̯, io̯/ > /yː, eː/'
    )

    # /θ, ð/ > /d/
    word.sub('[θð]', 'd', description='/θ, ð/ > /d/')

    # /hw/ > /w/
    word.sub('hw', 'w')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{consonants}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # /xs/ > /ss/
    word.sub('xs', 'ss')

    # /sk, sʧ(i)/ > /ʃ/
    if word.in_region(Westphalia):
        # Westphalia: syllable onset > /ʃ/, /ʃk/ elsewhere
        word.sub_syl(rf'^sk', 'ʃ', syl_type='ALL', description='/sk/ > /ʃ/ in syllable onset')
        word.sub(rf'sk', 'ʃk', description='/sk/ > /ʃk/ in syllable coda')

    # East Frisian: /sk/ remains unchanged
    elif word.in_region(EastFrisia):
        word.sub(rf'(?<![{consonants}])w', 'v', description='/w/ > /v/')

    else:
        word.sub(rf'^sk(i(ˈ?[{vowels}]|$))?', 'ʃ', description='Word-initial /sk/ > /ʃ/')
        word.sub(rf'sk(i(ˈ?[{vowels}]|$))?', 'ʃʃ', description='/sk/ > /ʃʃ/')

    # /w/ > /ʋ/
    word.sub('w', 'ʋ')
    if word.in_region(Eastphalia, NortheastGermany, Schleswig):
        # /ʋ/ > /v/
        word.sub('ʋ', 'v')
    elif word.in_region(Westphalia, EastFrisia):
        # Westphalia and East Frisia: /ʋ/ > /v/ except as non-initial component of clusters
        word.sub(rf'(?<![{consonants}])ʋ', 'v', description='/ʋ/ > /v/')
    
    # Nasals restored from nasal vowels before former fricatives: ṼːF > VnF
    # only before former /θ, ð/ (now /d/) and /ʃ/
    # when this occurs, [ɔ̃ː] (from /ɑNF/) reverts to [ɑn]
    word.multisub(
        patterns=['ɔ̃ː(?=[dʃ]|sk)', rf'([{vowels}])̃ː([dʃ]|sk)'],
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
        patterns=[rf'(?<!ˈ)[{vowels}]ː?(?!(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{vowels}])ː?hə?', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{consonants}])([{consonants}])j', r'\1', description='/j/ is lost following two consonants')

    # Westphalian breaking: short vowels in stressed open syllables diphthongize
    if word.in_region(Westphalia):
        word.multisub(
            patterns=['ˈɛ(?![ː̯]|.̯)', 'ˈu(?![ː̯]|.̯)', 'ˈi(?![ː̯]|.̯)'],
            repls=['ˈɪɛ̯', 'ˈuə̯', 'ˈɪə̯'],
            syl_type='OPEN',
            illegal_onset=['ŋ'],
            g_open=False,
            description='Westphalian breaking: short vowels in stressed open syllables diphthongize'
        )

    # Short vowels in stressed open syllables become long
    # remain distinct from originally long vowels
    # /ɛ/ > /eː/
    # /ɔ, u/ > /oː/
    # /y/ > /øː/
    word.multisub(
        patterns=[
            'ˈɛ(?![ː̯]|.̯)',
            'ˈy(?![ː̯]|.̯)',
            'ˈ[ɔu](?![ː̯]|.̯)',
            #'ˈɑ(?![ː̯]|.̯)',
            rf'(ˈ[{vowels}])(?![ː̯]|.̯)'
        ],
        repls=[
            'ˈeː',
            'ˈøː',
            'ˈoː',
            #'ˈaː',
            r'\1ː',
        ],
        syl_type='OPEN',
        illegal_onset=['ŋ'],
        description='Short vowels in stressed open syllables lengthened'
    )

    # Lengthening of vowels before /r/ + dental consonant (shared with Dutch)
    word.multisub(
        patterns=[
            rf'([ɛeɔoø])r([td])',
            rf'([{vowels}])rn',
        ],
        repls=[r'\1ːr\2', r'\1ːrn'],
        description='Lengthening of vowels before /r/ + dental consonant' 
    )

    # Loss of gemination
    word.set_rule(func=degeminate, phones=list(consonants), description='Loss of gemination')

    if not word.in_region(Schleswig): # 'Westphalia'
        word.set_rule(finalDevoicing,
                    phones=['b', 'd', 'ɡ'],
                    devoice_dict=GermanicDevoiceMap(),
                    id='final devoicing stage 2',
                    description='Final obstruent devoicing (second stage: stops)')


    return word


def toModernLowGerman(word, **kwargs):
    word.set_stage('Modern Low German')

    # /-ən/ suffix reduces to /-n̩/
    word.sub('ən$', 'n̩', description='/-ən/ suffix reduces to /-n̩/')

    # Schwa deletes between two consonants
    word.multisub(
        patterns=[fr'([{consonants}])ə(?=[{consonants}])', rf'([{consonants}])\1\1'], 
        repls=[r'\1', r'\1\1'],
        exception=[rf'[{consonants}]r$'],
        description='Schwa deletes between two consonants'
    )
    # Contrarily, schwa inserted between a consonant and word-final /r/
    word.set_rule(patterns=[fr'([{consonants}])r$'], repls=[r'\1ər'], description='Schwa inserted between a consonant and word-final /r/')
    # Sonorant consonant then becomes syllabic
    sonorant_consonants = nasals.union(liquids)
    word.set_rule(
        patterns=[fr'([{obstruents}mnŋl]+)([{sonorant_consonants}])$'],
        repls=[r'\1\2̩'],
        exception=['ll̩$'],
        description='Final sonorant after an obstruent becomes syllabic'
        )

    # Final /xt/ reduces to /x/
    if word.in_region(Schleswig):
        word.sub('([xç])[td]$', r'\1', description='Final /xt, çt/ reduce to /x, ç/')

    # Intervocalic /nd/ > /nn/
    word.sub(fr'nd(?=[{vowels}n])', 'nn')

    if not word.in_region(Eastphalia):
        # Final /ə/ is dropped and blocks final devoicing from occurring, as if the /ə/ were still present
        # Lengthens preceding vowel
        #word.end_rule('final devoicing stage 1')
        if word.in_region(Westphalia):
            # Final /ə/ is dropped in nouns whose stem ends in a voiced plosive
            if 'NOUN' in word.pos:
                word.sub(rf'([{vowels}]ː?[bdɡ])ə$', r'\1',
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
                    rf'([{vowels}])(.̯)?([ptkfθsxχmnŋlr]+)ə$',
                    rf'([{vowels}])(.̯)?([bdɡvðzɣ]+)ə$',
                ],
                repls=[r'\1ː\2\3', r'\1ː\2\3'],
                description='Final /ə/ is dropped with compensatory lengthening of preceding vowel'
            )
            if not word.in_region(Eastphalia):
                word.sub('ə$', '', 'Final /ə/ apocope')

    # /ŋɡ/ > /ŋ/ (when?)
    word.sub(fr'ŋ[ɡk]̊?(?=$|[{vowels}r])', 'ŋ', description='/ŋɡ, ŋk/ > /ŋ/')

    # Northern Low Saxon and East Low German
    if not word.in_region(Westphalia, Eastphalia, EastFrisia):
        # Allophonic aspiration of voiceless stops before stressed syllables
        # No aspiration in Westphalian or Eastphalian or East Frisian
        word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    if not word.in_region(Westphalia, Eastphalia):
        # /s/ > /z/ in syllable onset unless followed by another consonant
        word.sub_syl(f'^s(?!{[consonants]})', 'z', syl_type='ALL', description='/s/ > /z/ in syllable onset')

        # /ɣ/ > /ɡ/ in syllable onset
        word.sub_syl('^ɣ', 'ɡ', syl_type='ALL', description='/ɣ/ > /ɡ/ in syllable onset')

    # /ɣ/ palatalizes to /ç/ following front vowels
    if not word.in_region(EastFrisia):
        word.sub(r'([iyɪʏeɛøœ][̯ː]?)(ɣ̊?|x)', r'\1ç', description='/x~ɣ/ palatalizes to /ç/ following front vowels')

    # Northern Low Saxon: voiceless consonants following stressed vowels become voiced (as in Danish)
    if word.in_region(Schleswig):
        word.set_rule(
                patterns=[
                        rf'([{vowels}]ː?([{vowels}]̯)?)p',
                        rf'([{vowels}]ː?([{vowels}]̯)?x?)t',
                        rf'([{vowels}]ː?([{vowels}]̯)?)k',
                        r'([bdɡ])[̥̊]',
                        ],
                repls=[r'\1b', r'\1d', r'\1ɡ', r'\1'],
                id='Schleswigian lenition',
                description='Lenition: /p, t, k/ following stressed vowels > /b, d, ɡ/'
            )

    # Westphalian
    if word.in_region(Westphalia):
        # /ɣ/ > /x/ in syllable onset
        word.sub_syl('^ɣ|ɣ̊', 'x', syl_type='ALL', description='Westphalia: /ɣ/ merged with /x/')

    # Diphthongization of long mid vowels
    elif word.in_region(EastFrisia):
        # /øː/ > /œy̯/
        word.sub('øː(?!r)', 'œy̯')

    else:
        # /øː/ > /ɔʏ̯/
        # not before tautosyllabic /r/
        word.sub_syl('øː(?!r)', 'ɔʏ̯')

    # Eastphalian
    if word.in_region(Eastphalia):
        # /ɔː, ɛː/ > /eo̯, ɛɪ̯/
        word.multisub(
            patterns=['ɔː', 'ɛː'],
            repls=['eo̯', 'ɛɪ̯'],
            description='/ɔː, ɛː/ > /eo̯, ɛɪ̯/'
        )
        # /ɑː/ > /ɒː/
        word.sub('ɑː', 'ɒː')

    elif word.in_region(EastFrisia):
        # East Frisian Low Saxon: /oː, eː~ɛː/ > /ɑʊ̯, æɪ̯/
        # /ɛː~eː/ not before dentals
        word.multisub(
            patterns=['oː', '[eɛ]ː(?![rdt])'],
            repls=['ɑʊ̯', 'æɪ̯'],
            description='/oː, eː~ɛː/ > /ɑʊ̯, æɪ̯/'
        )
        # /ɔː/ > /oː/
        word.sub('ɔː', 'oː')
        # /ɛː/ > /eː/
        word.sub('ɛː', 'eː')
        # /ɑː/ > /ɒː/
        word.sub('ɑː', 'ɒː')
        # Final /iː/ > /eɪ̯/
        word.sub('iː$', 'eɪ̯')
    else:
        if word.in_region(Schleswig):
            # /oː/ merges with /ɔː/, then both diphthongize
            word.sub('oː', 'ɔː', description='/oː/ merges with /ɔː/')
            # /eː/ merges with /ɛː/ before tautosyllabic /r/
            word.sub_syl('eːr', 'ɛːr', description='/eː/ merges with /ɛː/ before tautosyllabic /r/')
        # /ɔː, eː/ > /aʊ̯, aɪ̯/
        word.multisub(
            patterns=['ɔː', 'ɛː'],
            repls=['aʊ̯', 'aɪ̯'],
            description=f'/ɔː, ɛː/ > /aʊ̯, aɪ̯/'
        )

        # /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː')
        if not word.in_region(Westphalia):
            # /ɔː/ > /oː/
            word.sub('ɔː', 'oː')

        # /s/ > /ʃ/ in syllable onset when followed by another consonant
        word.sub_syl(f'^s(?={[consonants]})', 'ʃ', syl_type='ALL', description='/s/ > /ʃ/ in syllable onset before another consonant')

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

    # Postvocalic /r/ is vocalized to /ɐ̯/ (/æ/ in East Low German)
    if word.in_region(NortheastGermany):
        target = 'æ'
    else:
        target = 'ɐ'
    word.multisub(
        patterns=['ərə?', rf'([{vowels}][ː̯]?)rə?', r'([ɐæ])n̩'],
        repls=[target, rf'\1{target}', r'\1n'],
        description=f'Postvocalic /r/ is vocalized to /{target}/')
    if word.in_region(Schleswig, Westphalia):
        word.multisub(
            patterns=['ˈaː?ɐ', '(?<!ˈ)aɐ'],
            repls=['ˈaː', 'ɐ'],
            description='Hiatus resolution'
        )

    if word.in_region(EastFrisia):
        word.sub('x', 'χ')
    
    if word.in_region(Schleswig, NortheastGermany):
        # /-(e)n/ > /-m/ following labials
        word.sub(r'(?<=[pbvʋfm])n̩', r'm̩', description='/-(e)n/ > /-m/ following labials')
        
        if word.in_region(Schleswig):
            # Labial consonant assimilated into /-m̩/
            word.sub(r'([pbv])m̩', r'm̩', description='Labial consonant assimilated into /-m̩/')
            

    return word


OldSaxon = Lect(
    name = "Old Saxon",
    ancestor = ProtoWestGermanic,
    innovations = [toIngvaeonic, toOldSaxon],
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
