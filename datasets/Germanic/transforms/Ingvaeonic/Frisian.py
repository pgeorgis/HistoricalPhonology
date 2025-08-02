import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from datasets.Germanic.transforms.CommonGermanic import (GermanicAspiration,
                                                         GermanicDevoiceMap)
from datasets.Germanic.transforms.Ingvaeonic.English import MiddleEnglish
from datasets.Germanic.transforms.Ingvaeonic.LowGerman import MiddleLowGerman
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import (
    ProtoIngvaeonic, toAngloFrisian)
from datasets.Germanic.transforms.regions import (EastFrisia, NorthFrisia,
                                                  NorthFrisianIslands,
                                                  NorthSea, WestFrisia)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, LIQUIDS, NASALS,
                                NOUN_TAG, OBSTRUENTS, PRONOUN_TAG, VERB_TAG,
                                VOWELS)
from histphon.reconstruction import Lect
from phonUtils.phonTransforms import degeminate, finalDevoicing


def toProtoFrisian(word, **kwargs):
    word.set_stage('Proto Frisian')
    word.end_rule('Germanic umlaut')
    word.end_rule('/z/ final devoicing')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # Loss of final /-n/ in verbal infinitives
    if VERB_TAG in word.pos:
        word.sub(r'(?<!t)j([ɑa])n', r'\1n', 'Infinitival /-jan/ suffix simplifies to /-an/') # except after /t/ ? hatian
        word.sub('(?<!ː)n$', '', description='Loss of final /-n/ in verbal infinitives')

    # Loss of voiceless sonorants
    word.sub('(?<=[lrn])̥', '', description='Loss of voiceless sonorants')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # /ær/ > /ar/
    word.sub('ær(?![mn])', 'ar')

    # /æː, æ/ > /ɛː, e/
    word.multisub(
        patterns=['æː', 'æ'],
        repls=['ɛː', 'e'],
        description='/æː, æ/ > /ɛː, e/'
    )

    # /eu̯/ > /i̯aː/
    word.sub('eu̯', 'i̯aː')
    # /ew, iu̯/ > /i̯uː/
    word.sub('ew', 'i̯uː')
    word.sub('iu̯', 'i̯uː')
    # /ɑu̯/ > /ɑː/
    word.sub('[ɑa]u̯', 'aː')
    # /ɑi̯/ > /ɛː/
    word.sub('[ɑa]i̯', 'ɛː')

    # NB: According to Bremmer (2009) i-mutation of /o/ (except before fricatives) and /u/ results in /eː/
    # However, this does not appear to be correct given Modern Frisian varities, only derivable from /ɛː/
    # Front rounded vowels are unrounded /ø(ː)~y(ː), øy̯/ > /ɛ(ː)~e, ei̯/
    # maybe /yː/ merged with /øː/ first
    word.multisub(
        patterns=['[øœ]ː', 'yː', 'øy̯', 'y',],
        repls=['ɛː', 'ɛː', 'ei̯', 'e',],
        description='Front rounded vowels are unrounded /ø(ː)~œ(ː)~y(ː), øy̯/ > /ɛ(ː)~e, ei̯/'
    )
    word.sub('ei̯', 'eː')

    # Short /e/ and /i/ undergo "breaking" to /iu/ before /xx/, /xs/, /xt/
    word.sub(r'(ˈ?)[ei](?=x[xst])', r'j\1u', description='Short /e/ and /i/ undergo "breaking" to /iu/ before /xx/, /xs/, /xt/')

    # /ββ, ɣɣ/ > /bb, ɡɡ/
    word.sub('ββ', 'bb')
    word.sub('ɣɣ', 'ɡɡ')

    # /β/ merged with /v/ intervocalically, /f/ elsewhere
    word.multisub(
        patterns=[rf'([{VOWELS}][̯̃ː]*)[fβv](?=ˈ?[{VOWELS}])', r'^[fβv]', rf'[fβv](?=$|[{CONSONANTS}])'],
        repls=[r'\1v', 'f', 'f'],
        description='/β/ merged with /v/ intervocalically, /f/ elsewhere'
    )

    # /k, ɣ/ palatalize to /ʦ, j/ adjacent to (stressed) front vowels
    word.set_rule(
        patterns=[r'ɣ+(?=ˈ[eɛiɪj])',
                  r'(?<!s)k+(?=ˈ[iɪj])',
                  r'([eɛiɪj]̯?ː?)ɣ+(?=$)',
                  r'([eɛiɪj]̯?ː?)ɣ+(?!̥)',
                  ],
        repls=['j', 'ʦ', r'\1j', r'\1j'],
        description='/k, ɣ/ palatalize to /ʦ, j/ adjacent to front vowels'
    )

    # Final /ɣ/ > [ɣ̥]
    word.set_rule(patterns=['ɣ$'], repls=['ɣ̥'], description='Final /ɣ/ > [ɣ̥]')

    # Initial /ɣ/ > /ɡ/ (not in East Frisian)
    if not word.in_region(EastFrisia):
        word.sub('^ɣ', 'ɡ', description='Initial /ɣ/ > /ɡ/')

    # Break up illegal consonant clusters at end of words
    word.sub(
        fr'([{OBSTRUENTS}])([{LIQUIDS}{NASALS}])$',
        r'\1e\2',
        description='Insert /e/ to break up illegal consonant clusters at end of words',
    )

    return word


def toOldFrisian(word, **kwargs):
    word.set_stage('Old Frisian')

    # Loss of /-i/ suffix on nouns
    if NOUN_TAG in word.pos:
        word.sub('(?<!ˈ)i$', '', description='Loss of /-i/ suffix')


    word.set_stage("Late Old Frisian")

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{VOWELS}](?!ː|(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        description='Unstressed vowels reduce to /ə/')

    # Mid vowels lengthen before /r, l/ plus /n, d, ð/
    word.sub(fr'([ɛeɔo])(?=[lr][tdðθn])', r'\1ː', description='Mid vowels lengthen before /r, l/ plus dental consonant')
    # /oː/ lowers to /ɔː/ before tautosyllabic /r/
    word.sub_syl('oː(?=[rl][tdðθn])', 'ɔː',  syl_type='CLOSED', use_context=True, description='/oː/ lowers to /ɔː/ before tautosyllabic /r, l/ plus dental consonant')
    return word


def toMiddleFrisian(word, **kwargs):
    word.set_stage('Middle Frisian')
    # /eː/ lowers to /ɛː/ before tautosyllabic /r/
    # (NB: later than /oːr/ > /ɔːr/, which occurred in late Old Frisian; lengthened /eː/ remained as such in Old Frisian )
    word.sub_syl('eː(?=r)', 'ɛː',  syl_type='CLOSED', description='/eː/ lowers to /ɛː/ before tautosyllabic /r/')
    
    # Initial /h/ lost before sonorants
    word.sub('h(?=[nrlw])', '', description='Initial /h/ lost before sonorants')

    # Borrowings from Middle English
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT
        ],
        # patterns=['ɔː'],
        # repls=['oː'],
        source=MiddleEnglish,
        description="Borrowed from Middle English"
    )

    # Verbal /-ən/ suffix (infinitive, plural conjugations) reduces to /-ə/
    if VERB_TAG in word.pos:
        word.sub('ən$', 'ə', description='Verbal /-ən/ suffix reduces to /-ə/')

    # Stressed vowels lengthen in open syllables (East Frisia only?)
    if word.in_region(EastFrisia):
        word.sub_syl(
            rf'(ˈ[{VOWELS}])(?!ː|.?̯)',
            r'\1ː',
            syl_type='OPEN',
            g_open=False,
            description='Stressed vowels lengthen in open syllables')


    # Non-initial single /ɡ/ > /ɣ/
    word.sub(r'([^ŋ])ɡ', r'\1ɣ', description='Non-initial single /ɡ/ > /ɣ/')
    # Loss of gemination
    word.transform(degeminate, phones=list(CONSONANTS), description='Loss of gemination')

    if word.in_region(NorthFrisia):
        word.sub('aː', 'oː')
        word.sub_syl(rf'ˈa(?!ː|.?̯)', 'ˈaː', syl_type='OPEN', illegal_coda=['x'], description='Stressed /a/ lengthens in open syllables')

    # Borrowings from Middle Low German
    etyma = []
    if word.in_region(NorthFrisianIslands, WestFrisia, EastFrisia):
        # 'SPEECH' loaned from Middle Low German, except Mainland North Frisian
        etyma.extend([
            "sprˈɑːku", # SPEECH
        ])
    word = word.loan_from(
        etyma=etyma,
        source=MiddleLowGerman,
        description="Loaned from Middle Low German"
    )

    return word

def toModernFrisian(word, **kwargs):
    word.set_stage('Modern Frisian')

    # /ŋɡ/ simplifies to /ŋ/
    word.sub('ŋɡ', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    if not word.in_region(WestFrisia):
    # East + North Frisian
        word.sub('eu̯', 'iː')

    # /θ/ > /t/ initially, /d/ elsewhere
    # Except in pronouns, articles, > /d/
    if PRONOUN_TAG not in word.pos:
        word.sub('^θ', 't', description='/θ/ > /t/ initially')
    else:
        word.sub('^θ', 'd', description='Initial /θ/ > /d/ in pronouns')
    if not word.in_region(NorthFrisia):
        word.sub('ðər', 'r', description='/ðər/ reduces to /r/')
        
        # /ð/ > /d/
        word.sub('θ', 'd', description='Non-initial /θ/ > /d/')
        word.sub('ð', 'd')
        
        # /ʣ/ > /z/
        word.sub('ʣ', 'z')

    return word


def toWestFrisian(word, pos='', **kwargs):
    word.set_stage("West Frisian")

    if ADJECTIVE_TAG in word.pos:
        word.sub('ə$', '', description='Adjectives lose /-ə/ suffix')

    # /nd/ simplifies to /n/ within a syllable
    word.multisub(
        patterns=['(?<=ə)nd̥?', 'ː?nd̥?'],
        repls=['n', 'ːn'],
        syl_type='CLOSED',
        description='/nd/ simplifies to /n/ within a syllable with compensatory lengthening of preceding stressed vowel'
    )

    # /al/ > /ɔː/ before another consonant
    word.sub(fr'al(?=[{CONSONANTS}])', 'ɔː', description='/al/ > /ɔː/ before another consonant')
    word.sub('i̯aː', 'iə̯')
    word.sub(r'(ˈ?)i̯uː', r'j\1oː', description='/i̯uː/ > /joː/')
    word.sub(r'(ˈ?)iu̯', r'j\1y', description='/i̯u/ > /jy/')
    # Long vowels break into diphthongs
    word.multisub(
        patterns=['ɛː(?!rn)', '(?<!̯)aː(?!j)', 'oːw', 'uː$', 'oː(?![mn])', '(?<!j)ˈoː(?=n)', 'jˈoː', 'ɔː(?=r)'],
        repls=['iə̯', 'ɪə̯', 'ɔu̯', 'ou̯', 'uə̯', 'ˈoə̯', 'ˈøə̯', 'oə̯'],
        description='Long vowels break into diphthongs'
    )
    # /or/ > /oə̯/
    # /r/ retained only in open syllables OR if not followed by another obstruent
    word.multisub(
        patterns=[fr'(?<=ˈ)or(?![{OBSTRUENTS}])', r'(?<=ˈ)or'],
        repls=['oə̯r', 'oə̯'],
        syl_type='ALL',
        description='/or/ > /oə̯(r)/'
    )
    # /ɑː/ > /aː/
    word.sub('ɑː', 'aː')

    # Stressed /u/ lengthens before /NC/
    word.sub(f'ˈu(?=[nŋ][{CONSONANTS}])', 'ˈuː', description='Stressed /u/ lengthens before /NC/')
    # Stressed /u/ lengthens before /ɣ/
    word.sub(f'ˈu(?=ɣ)', 'ˈuː', description='Stressed /u/ lengthens before /ɣ/')
    
    # Short /u/ lowered to /o/
    word.sub('u(?!ː|.?̯)', 'o', description='Short /u/ lowered to /o/')
    
    # /r/ lost before coronals /n, s, t, d/
    word.sub('r(?=[nstd])', '', description='/r/ lost before coronals /n, s, t, d/')
    
    word.multisub(
        patterns=['^w', 'w'],
        repls=['ʋ', 'v'],
        description='/w/ > /ʋ~v/'
    )

    # /ej/ > /ɛi̯/
    word.sub('[eɛ]j', 'ɛi̯')

    # /x/ > /χ/
    word.sub('x', 'χ')

    # /t/ > /ʦ/ before /j/
    word.sub('tj', 'ʦj', description='/t/ > /ʦ/ before /j/')
    
    # Final obstruent devoicing
    word.set_rule(finalDevoicing,
                  phones=['b', 'd', 'ɡ', 'v', 'z', 'ɣ'],
                  devoice_dict=GermanicDevoiceMap(),
                  description='Final obstruent devoicing'
    )

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?!ː|.?̯)',
                rf'o(?!ː|.?̯)',
                rf'e(?!ː|.?̯)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ',],
        description='Short vowels laxen'
    )


    # /iː/ shortens before /n, ŋ/ but does not laxen
    word.sub(r'iː(?=[nŋ])', r'i', description='/iː/ shortens before /n, ŋ/')

    return word


def toSaterlandFrisian(word, pos='', **kwargs):
    word.set_stage("Saterland Frisian")
    word.sub('ð', 'd')

    # /oː, i̯aː/ > /uː, iː/ before /r/
    word.sub('oː(?=r)', 'uː', description='/oː/ > /uː/ before /r/')
    word.sub('i̯aː(?=r)', 'iː', description='/i̯aː/ > /iː/ before /r/')
    
    # /i̯aː, i̯uː/ > /jaː, juː/
    word.multisub(
        patterns=[r'(ˈ)?i̯aː', r'(ˈ)?i̯uː'],
        repls=[r'j\1aː', r'j\1uː'],
        description='/i̯aː, i̯uː/ > /jaː, juː/'
    )
    # /ɛj/ > /aːi̯/
    word.sub('ej', 'aːi̯')

    # /r/ lost before /d, t/
    word.sub('r(?=[td])', '', description='/r/ lost before /d, t/')
    # /r/ > /d/ before /n/
    word.sub('r(?=n)', 'd', description='/r/ > /d/ before /n/')
    # Schwa epenthesis between /d/ and /n/
    # /rn/ > /rən/ > /dən/
    word.sub('dn', 'dən', description='Schwa epenthesis between /d/ and /n/')

    # /ɔː~oː, ɛː/ diphthongize to /oːu̯, ɛɪ̯/
    word.sub('[oɔ]ː(?![ŋr])', 'oːu̯', description='/ɔː, oː/ > /oːu̯/')
    word.sub('ɛː', 'ɛɪ̯')
    # /ɑː/ > /ɔː/
    word.sub('ɑː', 'ɔː')

    # /aː/ > /oː/
    word.sub('aː(?!i̯|j)', 'oː', description='/aː/ > /oː/')
    
    # /dj/ > /j/
    word.sub('dj', 'j')

    word.sub('[ʧʦ]', 's')
    word.sub('w', 'v')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?![ː̯])',
                rf'o(?!ː)',
                rf'e(?!ː)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ',],
        description='Short vowels laxen'
    )

    return word


def toNorthFrisian(word, pos='', **kwargs):
    word.set_stage("North Frisian")
    word.end_rule('Intervocalic fricative voicing')
    if word.in_region(NorthFrisianIslands):
        # Unstressed vowels reduce to /ə/
        word.multisub(
            patterns=[rf'(?<!ˈ)[{VOWELS}](?!ː|(.?̯)|̃)', r'ə+'],
            repls=[r'ə', 'ə'],
            description='Unstressed vowels reduce to /ə/')
    if ADJECTIVE_TAG in word.pos:
        word.sub('ə$', '', description='Adjectives lose /-ə/ suffix')
    word.sub('[aɑ]ː', 'ɔː')
    if not word.in_region(NorthFrisianIslands):
        word.sub('ɔː', 'ɒː')
        word.multisub(
            patterns=['θ', 'z$'],
            repls=['z', 'z̥'],
            description='/θ/ > /z/'
        )
        word.sub('i̯oː', 'iː')
    else:
        word.sub('z', 's')
        word.sub(r'([rl]ˈ?)i̯oː', r'\1yː', description='/i̯oː/ > /yː/ following liquids')
        word.sub('i̯oː(?=[pfvmr])', 'iː')
        word.sub('i̯oː(?=[xɣɾðtdszn])', 'eː')
    word.sub('ʣ', 'd')
    word.sub('ʦ', 's')
    word.sub('(?<!r)ˈ[eɛ]ː(?!r)', 'ˈiː', description='/ɛː, eː/ > /iː/')
    #word.sub('ˈeːr', 'ˈɛːr', description='/eː/ > /ɛː/ adjacent to /r/')
    if word.in_region(NorthFrisianIslands):
        word.sub('ɛː', 'eː')
    word.sub('[ɛe]j', 'ɛi̯', description='/ɛj~ej/ > /ɛi̯/')
    if word.in_region(NorthFrisianIslands):
        word.sub('ɛi̯', 'aɪ̯')
    
    word.sub('(i̯)?uː', 'yː', description='/uː, i̯uː/ > /yː/')
    word.sub('o(?!ː)', 'ɔ', description='Short /o/ > /ɔ/')

    # /nd, ld/ > /nʲ, lʲ/
    word.sub(r'([nl])d', r'\1ʲ', description='/nd, ld/ > /nʲ, lʲ/')
    # /tj/ > /tʲ/
    word.sub('tj', 'tʲ')

    if not word.in_region(NorthFrisianIslands):
        # Mainland: /e/ lengthens before /n/ in coda
        word.sub_syl('e(?=n)', 'eː', syl_type='CLOSED', description='/e/ lengthens before /n/ in coda')

    # Short vowels laxen
    word.multisub(
        patterns=[rf'i(?![ː̯])',
                rf'o(?!ː)',
                rf'e(?!ː)',
                rf'u(?!ː)',
                ],
        repls=['ɪ', 'ɔ', 'ɛ', 'ʊ'],
        description='Short vowels laxen'
    )

    # Loss of final schwa
    # In Mainland North Frisian, schwa is retained on verbal infinitives but lost on nouns/adjectives
    if word.in_region(NorthFrisianIslands):
        word.sub('(?<!̯)ə$', '', description='Loss of final schwa')
    else:
        if VERB_TAG not in word.pos:
            word.sub('ə$', '', description='Loss of final schwa')
    
    # Insular: Schwa epenthesis before final /rɣ/ > /rəɣ/
    # Mainland: Final /rɣ/ > /rj/ > /ri/
    if word.in_region(NorthFrisianIslands):
        word.sub(r'rɣ([̥̊])?$', r'rəɣ\1', description='Schwa epenthesis before final /rɣ/ > /rəɣ/')
    else:
        word.sub('rɣ[̥̊]?$', 'ri', description='Final /rɣ/ > /rj/ > /ri/')

    # Mainland: intervocalic /ɣ/ > /w/~/j/
    if not word.in_region(NorthFrisianIslands):
        word.sub(rf'(?<=[{VOWELS}ː̯])ɣ(?=ˈ?[{VOWELS}])', 'w', exception=['[yʏiɪ]ː?w'], description='Intervocalic /ɣ/ > /w/')
        word.sub(rf'(?<=[{VOWELS}ː̯])ɣ(?=ˈ?[{VOWELS}])', 'j', description='Intervocalic /ɣ/ > /j/ following front vowels')
    word.sub('w', 'v')

    # /ɣ̥/ > /ç/ after front vowels
    word.set_rule(
        patterns=[r'([yʏiɪøœeɛ]ː)ɣ̥'],
        repls=[r'\1ç'],
        description='/ɣ̥/ > /ç/ after front vowels'
    )

    # Stressed /ɪ/ lowers to /ə/
    word.sub('ˈɪ', 'ˈə', description='/ɪ/ lowers to /ə/')
    # Mainland: /ə/ further lowers to /a/
    if not word.in_region(NorthFrisianIslands):
        word.sub('ˈə', 'ˈa', description='/ə/ further lowers to /a/')

    word.sub('sj', 'ʃ')
    if word.in_region(NorthFrisianIslands):

        # Insular: /sk/ > /ʃ/ before /i, j/ only
        word.sub('sk(?=ˈ?[ij])', 'ʃ', description='Insular North Frisian: /sk/ > /ʃ/ before /i/ only')
        
        # Postvocalic /d/ > /ð/, postvocalic but not intervocalic /ð~θ/ > /ɾ/
        word.sub(rf'([{VOWELS}][ː̯]*)d', r'\1ð', description='Postvocalic /d/ > /ð/')
        # /ðj/ > /j/
        word.sub('ðj', 'j')
        word.sub(rf'([{VOWELS}][ː̯]*)[ðθ](?=[^ˈ{VOWELS}]|$)', r'\1ɾ', description='Non-intervocalic /ð~θ/ > /ɾ/')
        
        # /oː/ > /uː/ > /ua̯/ before /r~ɾ, l, n/
        word.sub('oː(?=[rɾln])', 'ua̯', description='/oː/ > /uː/ > /ua̯/ before /r~ɾ, l, n/')
        
        # /r/ in syllable coda before an obstruent > /x/
        word.sub_syl(rf'r(?=[{OBSTRUENTS}]$)', 'ʁ̥', syl_type='CLOSED', description='/r/ in coda before obstruents > /ʀ̥/')

        # Postvocalic /r/ is vocalized to /ɐ/
        word.multisub(
            patterns=[fr'ər(?=$|[{CONSONANTS}]|ə$)', rf'([{VOWELS}][ː̯]?)r(?=$|[{CONSONANTS}]|ə$)', 'ɐə', 'a̯ɐ'],
            repls=['ɐ', r'\1ɐ', 'ɐ', 'a̯'],
            description=f'Postvocalic /r/ is vocalized to /ɐ/')

        # Allophonic aspiration of voiceless stops before stressed syllables
        word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')
        
    else:  # Mainland
        word.sub('oː', 'uː')
        word.sub('r', 'ʀ')
        word.sub('sk', 'ʃ')

    # Voiceless consonants following stressed vowels become voiced (similar to Danish and North Low Saxon)
    word.sub(rf'([{VOWELS}]ː?([{VOWELS}]̯)?)t(?!$|[{CONSONANTS}])', r'\1d', description='/t/ > /d/ after stressed vowels')
    
    # /eː/ > /iː/ in open syllables
    word.sub_syl('eː', 'iː', syl_type='OPEN', description='/eː/ > /iː/ in open syllables')

    return word


ProtoFrisian = Lect(
    name = "Proto-Frisian",
    ancestor = ProtoIngvaeonic,
    innovations = [toAngloFrisian, toProtoFrisian],
    regions = [NorthSea]
)

OldFrisian = Lect(
    name = "Old Frisian",
    ancestor = ProtoFrisian,
    innovations = [toOldFrisian]
)

MiddleFrisian = Lect(
    name = "Middle Frisian",
    ancestor = OldFrisian,
    innovations = [toMiddleFrisian]
)

WestFrisian = Lect(
    name = "West Frisian",
    ancestor = MiddleFrisian,
    innovations = [toModernFrisian, toWestFrisian],
    regions = [WestFrisia]
)

SaterlandFrisian = Lect(
    name = "Saterland Frisian",
    ancestor = MiddleFrisian,
    innovations = [toModernFrisian, toSaterlandFrisian],
    regions = [EastFrisia]
)

InsularNorthFrisian = Lect(
    name = "Insular North Frisian",
    ancestor = ProtoFrisian,
    innovations = [toMiddleFrisian, toModernFrisian, toNorthFrisian],
    regions = [NorthFrisianIslands]
)

MainlandNorthFrisian = Lect(
    name = "Mainland North Frisian",
    ancestor = MiddleFrisian,
    innovations = [toModernFrisian, toNorthFrisian],
    regions = [NorthFrisia]
)
