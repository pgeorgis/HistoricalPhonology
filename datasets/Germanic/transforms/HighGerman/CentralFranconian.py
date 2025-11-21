from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration
from datasets.Germanic.transforms.HighGerman.HighFranconian import \
    StandardGerman
from datasets.Germanic.transforms.HighGerman.HighGerman import (
    EarlyNewHighGerman, toNewHighGerman)
from datasets.Germanic.transforms.regions import CentralRhine, NorthRhine
from histphon.constants import (CONSONANTS, FRICATIVES, PRONOUN_TAG, VERB_TAG,
                                VOWELS)
from histphon.reconstruction import Lect


def toCentralFranconian(word, pos='', **kwargs):
    word.set_stage('Central Franconian')

    # Loss of gemination
    word.sub(rf'([{CONSONANTS}][̥̊]*)\1', r'\1', description='Loss of gemination')    

    # /ei̯/ > /eː/
    word.sub('[eɛ]i̯', 'eː')

    # /øy̯/ > /øː/
    word.sub('øy̯', 'øː')

    # Loss of final schwa
    word.sub('ə$', '', description='Loss of final schwa')

    if word.in_region(CentralRhine): # Luxembourgish
        # /ɑː/ > /oː/
        word.sub('ɑː', 'oː')
        # /aʊ̯/ > /aː/ before labials
        word.sub('a[uʊ]̯(?=[mbpfv]|$)', 'aː', description='/au̯/ > /aː/ before labials or word-finally')
        # /ar/ > /aː/ before dental consonants
        word.sub(r'([aɑ])([rʀ])([tdʦszn])', r'\1ː\2', description='/ɑr/ > /ɑː/ before dental consonants')
    else: # North Rhine: Ripuarian
        # /aʊ̯/ > /aː/ before /m/ only
        word.sub('a[uʊ]̯(?=m)', 'aː', description='/au̯/ > /aː/ before labials')
        # /ɑː/ > /oː/
        word.sub('ɑː', 'ɔː')

        # /ar/ > /aː/ before dental consonants
        word.sub(r'([aɑ])[rʀ](?=[tdʦszn])', r'\1ː', description='/ɑr/ > /ɑː/ before dental consonants')

    word.sub('r', 'ʀ')

    # Short /u, y/ > /o, œ/
    word.sub('[ʊu](?![^ɣxχɡv]?[ː̯ɣxχv])', 'o', description='Short /u/ > /o/')
    word.sub('[yʏ](?![^rʀɣxχɡv]?[ː̯rʀɣxχv])', 'œ', description='Short /y/ > /œ/')

    # /uː/ > /ɑʊ̯/ before /ʋ/
    word.sub('uː(?=ʋ)', 'ɑʊ̯', description='/uː/ > /ɑʊ̯/ before /ʋ/')

    # /xs/ > /ss/ > /s/
    word.sub('xs', 's', description='/xs/ > /ss/ > /s/')

    # Intervocalic /ŋɡ/ simplifies to /ŋ/
    word.sub(rf'([{VOWELS}][ː̯]*)ŋɡ(?=ˈ?[{VOWELS}])', r'\1ŋ', description='Intervocalic /ŋɡ/ simplifies to /ŋ/')
    
    # /x/ > /ɕ/ except adjacent to back vowels
    word.set_rule(
        patterns=[r'(x|ɣ̊)(?!ˈ?[aɑoɔuʊ])'],
        repls=['ɕ'], 
        exception=[r'[aɑoɔuʊnŋ][ː̯ə]*ɕ'],
        description='/x, ɣ̊/ > /ɕ/ except adjacent to back vowels')
    word.set_rule(
        patterns=[r'ɕ(?=ˈ?[aɑoɔuʊ])', r'([aɑoɔuʊ][ː̯ə]*)ɕ'],
        repls=['x', r'\1x'],
        description='/ɕ/ > /x/ adjacent to back vowels')

    # Schwa inserted between coronal sonorant and final fricative
    word.sub(fr'([rʀlɫn])(?=[fszʃʒxχçɕ]$)', r'\1ə', description='Schwa inserted between coronal sonorant and final fricative')

    # /ɣ/ > /j/ except after back vowels
    #word.end_rule('High German umlaut')
    word.multisub(
        patterns=[r'([^nŋ])[ɣɡ](?!$|̊)', 'j([ln])̩'],
        repls=[r'\1j', r'j\1'],
        exception=[r'[ɑɒɔouʊ][ː̯]*j(?=ˈ?[{vowels}])'],
        description='/ɣ~ɡ/ > /j/'
    )

    # Short /i/ > /e/
    word.sub('[ɪi](?!.̯|ː|j)', 'e', description='Short /i/ > /e/')
    
    # Borrowings from Standard German
    borrowingEtyma = [
        "plˈixti", # PLIGHT <Pflicht>
    ]
    if word.in_region(CentralRhine):
        borrowingEtyma.append("xʷˈɑlɑz")  # WHALE
    word = word.loan_from(
        etyma=borrowingEtyma,
        patterns=['p͡f', 'ɪ', 'ç'],
        repls=['f', 'i', 'ɕ'],
        source=StandardGerman,
        description="Borrowed from Standard German"
    )

    return word


def toRipuarian(word, pos='', **kwargs):
    word.set_stage('Ripuarian')

    # Loss of aspiration (or was never aspirated)
    # Workaround for aspiration already being transcribed in OHG and MHG
    word.sub('ʰ', '', description='Loss of aspiration')

    # /ɣ/ > /j/ in initial position
    word.sub('^[ɣɡ]', 'j', description='/ɣ~ɡ/ > /j/ in initial position')

    # Loss of /-n/ on verbal infinitives
    if VERB_TAG in word.pos:
        word.sub('n$', '', exception=['[ː]ə?$'], description='Loss of verbal /-n/ suffix following consonantal stems')
        word.sub('(?<=[ː̯])ən$', 'n',description='Verbal /-en/ suffix > /-n/ following vowel stems')

    # elsewhere /au̯/ > /ɔʊ̯/
    word.sub('[ɑa][uʊ]̯', 'ɔʊ̯', description='/au̯~ɑʊ̯/ > /ɔʊ̯/')

    # Word-final /iː, uː/ > /eɪ̯, aʊ̯/
    if PRONOUN_TAG not in word.pos:
        word.multisub(
            patterns=['iː$', 'uː$'],
            repls=['eɪ̯', 'ɔʊ̯'],
            description='Word-final /iː, uː/ > /eɪ̯, ɔʊ̯/'
        )

    # Open vowels lengthened in monosyllabic words ending in a lenis fricative
    word.sub_nsyl(rf'([{VOWELS}])(?=[vzɣ][̥̊]?$)', r'\1ː', n_syl=1, op='=', exception=['[uiyoe]ː[vz][̥̊]?$'], description='Open vowels lengthened in monosyllabic words ending in a lenis fricative')

    # Syllable-final coronals /n, t, d/ become velars /ŋ, ɡ, k/
    # /d, t/ > /ɡ, k/ following /n/ or historically high vowels
    # Previous vowel is then shortened and lowered
    word.multisub(
        patterns=[
            'nt$',
            'nd̥(?=[rʀ]?$)',
            'nd(?=[rʀ]?$)',
            'uː?t$', 'uː?d̥?$',
            'iː?t$', 'iː?d̥?$',
            'iːn$', 'yːn$'],
        repls=['ŋk', 'ŋɡ̊', 'ŋɡ', 'ok', 'oɡ̊', 'ɪk', 'ɪɡ̊', 'ɪŋ', 'ʏŋ'],
        syl_type='CLOSED',
        use_context=True,
        description='Syllable-final coronals /n, t, d/ become velars /ŋ, ɡ, k/ after historically high vowels with shortening of preceding vowel'
    )

    # Mid vowels /ɛː~æː, oː, øː/ raised to /iː, uː, yː/
    word.multisub(patterns=['[ɛæ]ː', 'oː(?![mn])', 'øː(?!m)'],
                  repls=['iː', 'uː', 'yː'],
                  description='Mid vowels /ɛː~æː, oː, øː/ raised to /iː, uː, yː/')

    # /aː/ > /oː/
    word.sub('aː', 'oː')

    # /yə̯/ > /øː/
    word.sub('yə̯', 'øː')
    # /uə̯, u/ > /oː, o/
    word.sub('uə̯', 'oː')
    
    # Short /e, i/ round to /ø, y/ adjacent to /v, f/
    word.multisub(
        patterns=[r'([vf]ˈ?)e(?![ːrʀ])', r'([vf]ˈ?)i(?![ːrʀ]|ə̯)'],
        repls=[r'\1œ', r'\1y'],
        description='Short /e, i/ round to /ø, y/ adjacent to /v, f/'
    )

    # /aː/ merged with /ɑː/
    word.sub('aː', 'ɑː', description='/aː/ merged with /ɑː/')

    # /ɑ/ > /a/
    word.sub('ɑ', 'a')

    # Clusters /xt, ʃt/ reduce to /x, ʃ/ in coda (unsure: with compensatory lengthening of previous vowel?)
    word.multisub(
        patterns=[rf'([{VOWELS}])ː?ʀ?([xɕʃ])([td]̥?)$', r'([xɕʃ])([td]̥?)$', '̯ː'], 
        repls=[r'\1ː\2', r'\1', '̯'], 
        description='Clusters /xt, ʃt/ reduce to /x, ʃ/ in coda with compensatory lengthening')
    
    # /ɛj, aj/ > /ɛː/
    word.sub('[ɛa]j', 'ɛː', description='/ɛj, aj/ > /ɛː/')

    # /iə̯/ > /eː/
    word.sub('iə̯', 'eː', description='/iə̯/ > /eː/')
    
    # /l/ > /ɫ/ in syllable coda
    word.sub_syl(rf'l(?!.*[{VOWELS}])', r'ɫ', description='/l/ > /ɫ/ in syllable coda')

    # /aʀ/ > /ɛʀ/ except before dental consonants (shared with Low Franconian)
    word.sub(r'aʀ(?![tdʦszn])', 'ɛʀ', description='/aʀ/ > /ɛʀ/ except before dental consonants')

    # /ɛʀ/ > /ɛː/ before dental consonants
    word.sub('ɛʀ(?=[tdʦszn])', 'ɛː', description='/ɛʀ/ > /ɛː/ before dental consonants')

    # /V(ː)ʀN/ > /VːN/
    word.sub(rf'([{VOWELS}])ː?ʀ(?=[n])', r'\1ː', description='/V(ː)ʀN/ > /VːN/')
    # R-vocalization
    word.sub('əʀ', 'ɐ', description='R-vocalization')

    return word


def toLuxembourgish(word, pos='', **kwargs):
    word.set_stage('Luxembourgish')

    # /dl̩/ simplifies to /l/
    word.sub('dl̩', 'l', description='/dl̩/ simplifies to /l/')

    # /ʋ/ > /v/~/w/
    word.multisub(
        patterns=[fr'(?<=[{CONSONANTS}])ʋ', 'ʋ'],
        repls=[r'w', 'v'],
        description='/ʋ/ > /v/~/w/'
    )
    
    # /x/ > /χ/
    word.sub('x', 'χ')
    
    # Word-initial /ɣ/ > /ɡ/
    word.sub('^ɣ', 'ɡ', description='Word-initial /ɣ/ > /ɡ/')

    # Allophonic aspiration of voiceless stops before stressed syllables
    word.set_rule(GermanicAspiration, description='Allophonic aspiration of voiceless stops before stressed syllables')

    # Front round vowels are unrounded, (seemingly) first in closed syllables
    word.multisub(
        patterns=['ø', 'œ', 'y'],
        repls=['ɛ', 'e', 'i'],
        syl_type='CLOSED',
        description='Front round vowels are unrounded'
    )

    # /iə̯/ > /ɜɪ̯/
    word.sub('iə̯j?', 'ɜɪ̯', description='/iə̯/ > /ɜɪ̯/')

    # Diphthongization of long vowels /iː, uː, oː/ > /æːɪ̯, ɑʊ̯~æːʊ̯, əʊ̯/
    # some only before dentals or word boundary
    if PRONOUN_TAG not in word.pos:
        word.multisub(
            patterns=['yːj?', 'iː(?=[tdʦszɕʑn]|$)', 'iː', 'uː(?=[tdʦszɕʑn]|$)', 'uː', 'oː(?=[tdʦszɕʑn]|$)', 'ɛː|æː(?!.̯)', 'øː'],
            repls=['øʏ̯', 'eːɪ̯', 'ɛɪ̯', 'æːʊ̯', 'ɑʊ̯', 'əʊ̯', 'ɜɪ̯', 'ɜɪ̯'],
            description='Diphthongization of long vowels'
        )
    # (Remaining) front round vowels are unrounded
    word.multisub(
        patterns=['øʏ̯', 'ø', 'œ', 'y'],
        repls=['ɛɪ̯', 'ɛ', 'e', 'i'],
        description='Front round vowels are unrounded'
    )
    
    # Diphthongs lower
    word.multisub(
        patterns=['aʊ̯', 'eːɪ̯', 'ɛɪ̯'],
        repls=['æːʊ̯', 'æːɪ̯', 'ɑɪ̯'],
        description='Diphthongs lower'
    )
    
    # /uə̯, iə̯/ > /u, i/
    word.sub('uə̯', 'u')
    word.sub('iə̯', 'i')
    
    # # /u, a/ > /uə̯/ before /x/
    # word.sub('[uaɑ][χx]', 'uə̯ɕ', description='/u, ɑ/ > /uə̯/ before /x/')

    # /ɛ, o/ raise to /i/ before /ʀ/
    word.multisub(
        patterns=['[eɛ](?=ʀ(?![td]))', 'o(?=ʀ(?![td]))'],
        repls=['i', 'u'],
        description='/ɛ~e, o/ raise to /i, u/ before /ʀ/'
    )

    # Open vowels lengthened in monosyllabic words ending in a lenis obstruent
    word.sub_nsyl(rf'([{VOWELS}])(?=[bdɡvz][̥̊]?$)', r'\1ː', n_syl=1, op='=', exception=['[uiyoe]ː[bdɡvz][̥̊]?$'], description='Open vowels lengthened in monosyllabic words ending in a lenis obstruent')

    # /ɑː/ > /uə̯/ before fricatives(?)
    word.sub(rf'ɑː(?=[{FRICATIVES}])', 'uə̯', description='/ɑː/ > /uə̯/ before fricatives', uncertain=True)

    # /ʀ/ lengthens preceding vowel and either undergoes vocalization or is assimilated into preceding vowel
    word.multisub(
        patterns=[
            'əʀ',
            rf'([{VOWELS}])ː?ʀə?',
            rf'([{VOWELS}]̯)ʀə?',
            r'([ɑ])ːɐə?'
                  ],
        repls=[
            r'ɐ',
            r'\1ːɐ',
            r'\1ɐ',
            r'\1ː'
               ],
        description='/ʀ/ is vocalized and/or lengthens preceding vowel')

    # /ɑː/ > /aː/
    word.sub('ɑː', 'aː')

    # Short /ɛ/ > /iə̯/
    word.sub('ɛ(?!ː|.̯)', 'iə̯', description='Short /ɛ/ > /iə̯/')
    # /ɛND, eND/ > /əND/
    word.sub('([ɛe])n(?=[tdʦsʃz])', 'ɑn', description='/ɛND, eND/ > /ɑND/')
    # /ɛD, eD, ɑɪ̯D/ > /əD/
    word.sub('([ɛe]|ɑɪ̯)(?=[tdʦsʃzn])', 'ə', description='/ɛD, eD, ɑɪ̯D/ > /əD/')
    # Intervocalic /nd/ simplifies to /n/
    word.sub(rf'([{VOWELS}][ː̯]*)nd(?=ˈ?[{VOWELS}])', r'\1n', description='Intervocalic /nd/ simplifies to /n/')

    return word


Luxembourgish = Lect(
    name = "Luxembourgish",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toLuxembourgish],
    regions = [CentralRhine]
)

Ripuarian = Lect(
    name = "Ripuarian",
    ancestor = EarlyNewHighGerman,
    innovations = [toNewHighGerman, toCentralFranconian, toRipuarian],
    regions = [NorthRhine]
)
