from datasets.Germanic.transforms.CommonGermanic import GermanicDevoiceMap, MonosyllabicLengtheningBeforeLenisConsonant
from datasets.Germanic.transforms.EarlyGermanic import (ProtoWestGermanic,
                                                        toLateWestGermanic)
from datasets.Germanic.transforms.Ingvaeonic.English import MiddleEnglish
from datasets.Germanic.transforms.regions import (Flanders, Holland, Limburg,
                                                  MeuseRhine, Netherlands,
                                                  NorthRhine, SouthAfrica,
                                                  SouthHolland,
                                                  SouthwestNetherlands,
                                                  WestFlanders, Zeeland)
from histphon.constants import (CONSONANTS, LIQUIDS, NASALS, NOUN_TAG,
                                NUMERAL_TAG, OBSTRUENTS, PLURAL_TAG, VERB_TAG,
                                VOWELS)
from histphon.loanwords import loanword_source
from histphon.reconstruction import Dialect, Lect
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


def LowFranconianDevoiceMap():
    devoice_map = GermanicDevoiceMap()
    devoice_map['v'] = 'f'
    devoice_map['z'] = 's'
    return devoice_map


def toOldFrankish(word, **kwargs):
    word.set_stage("Old Frankish", add_regions=word.regions)
    try:
        word.end_rule(id='/z/ final devoicing')
    except AttributeError:
        pass

    # Initial /xʷ/ > /hw/
    word.sub('^xʷ', 'hw', description='Initial /xʷ/ > /hw/')
    # Postvocalic /xʷ/ > /h/
    word.sub('xʷ', 'h', description='Postvocalic /xʷ/ > /h/')
    # Elision of intervocalic /h/
    word.sub(rf'([{VOWELS}̯ː])h(?=[{VOWELS}])', r'\1', description='Elision of intervocalic /h/')
    # Hiatus resolution
    word.multisub(
        patterns=['ɑɑ', 'eɑ'],
        repls=['ɑː', 'iɑ'],
        description='Hiatus resolution'
    )

    # /θ/ > /d/ adjacent to /l, n/
    word.multisub(
        patterns=[r'([ln])θ', r'θ([ln])'],
        repls=[r'\1d', r'd\1'],
        description='/θ/ > /d/ adjacent to /l, n/'
    )

    # /hl, hr, hn, hw/ > /l, r, n, w/
    word.sub_syl('^h(?=[lrnw])', '', description='/hl, hr, hw/ > /l, r, n, w/')

    # /xs/ becomes (geminate?) /s/
    word.sub('xs', 's', description='/xs/ > /s/')

    # Loss of /-i/ suffix from singular nouns (except if preceded by fricative or approximant)
    if NOUN_TAG in word.pos and PLURAL_TAG not in word.morph:
        word.sub(rf'(.+)(?<![ˈszʃfvxɣrlw])i$', r'\1',
                 description='Loss of /-i/ suffix from singular nouns'
    )
    
    # /ijɑː/ suffix simplifies to /ɑː/
    word.sub('ijɑː$', 'ɑː', description='/ijɑː/ suffix simplifies to /ɑː/', uncertain=True)
    
    # Short /ɔ/ > /ɑ/
    word.sub('ɔ(?!ː)', 'ɑ', description='Short /ɔ/ > /ɑ/')

    # Loss of /-u/ suffix
    # Except after /n/ ?
    word.sub('(?<!n)u$', '', description='Loss of /-u/ suffix')
    word.sub('u$', 'o', description='/-u/ suffix > /-o/')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # Break up illegal consonant clusters at end of words
    word.add_illegal_sequence(fr'([{OBSTRUENTS}])([{LIQUIDS}{NASALS}])$',
                              r'\1e\2',
                              description='Insert /e/ to break up illegal consonant clusters at end of words',
                              immediate=True
                              )

    # /-(i)jɑn/ verbal suffix > /-jen/
    if VERB_TAG in word.pos:
        word.sub('i?jɑn$', 'jen', description='/-(i)jɑn/ verbal suffix > /-jen/')

    # /hw, hr/ > /w, r/
    word.sub(r'h([wr])', r'\1', description='/hw, hr/ > /w, r/')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{CONSONANTS}])(?<!w)w(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # /ββ/ > /bb/
    word.sub('ββ', 'bb')
    if word.in_region(MeuseRhine):
        # /ɣɣ/ > /ɡɡ/
        word.sub('ɣɣ', 'ɡɡ')
    # /β/ > /v/
    word.sub('β', 'v')

    # Unstressed long vowels shortened
    word.sub(rf'(?<!ˈ)([{VOWELS}])ː', r'\1', description='Unstressed long vowels shortened')

    return word

def toMeuseRhenish(word, **kwargs):
    word.set_stage('Old East Low Franconian')

    # /ɔː/ > /uo̯/
    word.sub('ɔː', 'uo̯', description='/ɔː/ > /uo̯/')

    # Intervocalic dental fricatives > /j/
    word.set_rule(
        patterns=[fr'([{VOWELS}][ː̯̃]?)[ðθ](ˈ?[{VOWELS}])'],
        repls=[r'\1j\2'],
        description='Intervocalic dental fricatives > /j/'
    )

    # East Low Franconian / Meuse-Rhenish umlaut
    word.multisub(
        patterns=[rf'ɑ(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'[ɔo](?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'u(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'(eu̯|io̯)(?=[{CONSONANTS}̻]*([iu](?!.?̯)|j))',
                  rf'(ou̯|ɑu̯)(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  rf'(uo̯)(?=ː?[{CONSONANTS}̻]*(i(?!̯)|j))',
                  ],
        repls=['æ', 'ø', 'y', 'iu̯', 'øy̯', 'yø̯'],
        description='East Low Franconian umlaut: /ɑ, o, u, ou̯~ɑu̯, uo̯/ > /æ, ø, y, øy̯, yø̯/ when /i/ or /j/ follow in the next syllable'
    )

    # Elision of intertonic unstressed vowels
    word.sub(fr'([{VOWELS}][̃ː]*([{VOWELS}]̯)?[{CONSONANTS}]+)([{VOWELS}])([{CONSONANTS}]*[{VOWELS}][ː̃]*)(?!̯)',
             r'\1\4',
             exception=[f'[{CONSONANTS}]{3,}'],
             description='Elision of intertonic unstressed vowels')

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{CONSONANTS}])([{CONSONANTS}])j', r'\1', description='/j/ is lost following two consonants')

    # /-jen/ verbal suffix simplifies to /-en/
    if VERB_TAG in word.pos:
        word.sub('jen$', 'en', description='/-jen/ verbal suffix simplifies to /-en/')

    # /ɑi̯/ > /ɛi̯/ > /ɛː/
    word.sub('ɑi̯', 'ɛi̯')
    word.sub('ɛi̯', 'ɛː')
    
    # /ɑu̯/ > /ɔu̯/
    word.sub('ɑu̯', 'ɔu̯')
    
    # /eu̯/ > /eː/
    word.sub('eu̯', 'eː')
    # /iu̯/ > /yː/
    word.sub('iu̯', 'yː')
    # /øy̯/ > /øː/
    word.sub('øy̯', 'øː')
    
    # /ɑː/ > /ɒː/
    word.sub('ɑː', 'ɒː')

    # /sk/ > /ʃ/ [uncertain when]
    word.sub('sk', 'ʃ', uncertain=True)

    # Voiced and voiceless fricatives are merged:
    # Voicing assimilates to following phone
    # Voiceless word finally and before voiceless obstruents (+nasals), else voiced
    patterns = [
        r'(?<!θ)θ(?![tpksfθxχlɫnm]|$)',
        r'(?<!s)s(?![tpksfθxχlɫnm]|$)',
        r'^x',
    ]
    repls = ['ð', 'z', 'ɣ']
    if not word.in_region(NorthRhine):
        patterns.extend([r'(?<!f)f(?![tpksfθxχnm]|$)',  r'^h'])
        repls.extend(['v', 'ɦ'])
    word.multisub(
        patterns=patterns,
        repls=repls,
        syl_type='ALL',
        description=f'Voiceless fricatives become voiced syllable-initially: /f, θ, s, x, h/ > /v, ð, z, ɣ, ɦ/'
    )

    # Final obstruent devoicing
    word.devoice_map = LowFranconianDevoiceMap()
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ɣ'],
        devoice_dict=word.devoice_map,
        description='Final obstruent devoicing')

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    # Vowels lengthen in monosyllabic words ending in a lenis consonant
    # Not in Low Rhenish
    if not word.in_region(NorthRhine):
        word = MonosyllabicLengtheningBeforeLenisConsonant(
            word,
            description="Vowels lengthen in monosyllabic words ending in a lenis consonant"
        )

    # Loss of gemination
    word.end_rule(id='Intervocalic /s/ > /z/')
    word.transform(degeminate, phones=list(CONSONANTS), description='Loss of gemination')

    # Dental fricatives /θ, ð/ merged with /d/
    word.sub('[θð]', 'd', description='Dental fricatives /θ, ð/ merged with /d/')

    # Lengthening of (non-low?) vowels before /r/ + dental consonant (shared with Limburgish and Low German) # TODO make to areal feature?
    word.sub(rf'([oɔuʊyʏiɪeɛøœ])r([tdn])', r'\1ːr\2', description='Lengthening of vowels before /r/ + dental consonant')

    # Unstressed vowels reduce to /ə/
    word.multisub(
        patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!(.?̯)|̃)', r'ə+', 'ːə'],
        repls=[r'ə', 'ə', 'ː'],
        description='Unstressed vowels reduce to /ə/')

    # Final /ə/ is dropped
    word.sub('ə$', '', description='Final /ə/ is dropped')

    # Short /u/ lowers to /o/
    word.sub('u(?!ː|.?̯)', 'o', description='Short /u/ lowers to /o/')
    
    if word.in_region(NorthRhine):
        word.set_stage('Low Rhenish')
    elif word.in_region(Limburg):
        word.set_stage('Limburgish')

    # Low Rhenish: Long /uː/ shortens > /u/ before coronals
    # occurs before /uo̯/ > /uː/
    if word.in_region(NorthRhine):
        word.sub_syl('uː(?=[tdszln])', 'u', syl_type='CLOSED', description='Long /uː/ shortens > /u/ before coronals')

    # /uo̯/ > /uː~ʊː/
    # /yø̯/ > /yː~øː/
    if word.in_region(NorthRhine):
        word.sub('yø̯', 'yː')
        word.sub('uo̯', 'uː')
    elif word.in_region(Limburg):
        word.sub('yø̯', 'øː')
        word.sub_syl('uo̯', 'ʊː', syl_type='CLOSED', description='/uo̯/ > /ʊː/ in closed syllables')
        word.sub_syl('uo̯', 'oː', syl_type='OPEN', description='/uo̯/ > /oː/ in open syllables')
        
    # Short /y/ > /ø/
    word.sub('y(?!ː|.?̯)', 'ø', description='Short /y/ > /ø/')

    # /ɔu̯/ > /oː/ > /u/ before dental consonants
    if word.in_region(NorthRhine):
        # Low Rhenish
        word.sub('ɔu̯(?=[tdnsz])', 'oː', uncertain=True, description='/ɔu̯/ > /oː/ before dental consonants')
    else: # Limburg:
        # /ɔu̯/ > /u/ before dental consonants (any in-between steps?)
        word.sub('ɔu̯(?=[tdnsz])', 'u', uncertain=True, description='/ɔu̯/ > /oː/ > /u/ before dental consonants')
    # /ɔu̯/ > /ɔː/ elsewhere
    word.sub('ɔu̯', 'ɔː', description='/ɔu̯/ > /ɔː/')
    # /ɑ/ lengthens before /ld/
    word.sub(fr'ɑ(?=ld)', r'ɑː', description='/ɑ/ lengthens before /ld/')
    if word.in_region(NorthRhine):
        word.sub('ɑːl', 'ɔːl', description='/ɑː/ > /ɔː/ before /l/')
        # /ɒː/ > /oː/
        word.sub('ɒː', 'oː')

    # Intervocalic /d/ > /ð/
    word.set_rule(
        patterns=[fr'([{VOWELS}][ː̯̃]?)d(ˈ?[{VOWELS}])'],
        repls=[r'\1ð\2'],
        description='Intervocalic /d/ > /ð/'
    )
    
    # Limburg: /yː/ diphthongizes to /œi̯/
    # except before /r/, where it becomes /øː/
    if not word.in_region(NorthRhine):
        word.multisub(
            patterns=['yː(?=r)' ,'yːj?'],
            repls=['øː', 'œi̯'],
            description='/yː/ > /œi̯~øː/'
        )

    # /w/ > /ʋ~β/
    if word.in_region(NorthRhine):
        word.sub('w', 'ʋ')
    else:
        word.sub('w', 'β')

    # /r/ > /ʀ/
    word.sub('r', 'ʀ')
    
    # Final /ən/ > /ə/
    # Limburgish bu not Low Rhenish
    if not word.in_region(NorthRhine):
        word.sub('ən$', 'ə', description='Final /ən/ > /ə/')

    #  /t/ lost following another obstruent in coda
    word.sub_syl(rf'({[OBSTRUENTS]})t$', r'\1', description='/t/ lost following another obstruent in coda')

    # /ɑː/ > /aː/
    if word.in_region(NorthRhine):
        word.sub('ɑː', 'aː')
    else: # Limburgish
        word.sub('ɑː(?![mlr])', 'aː')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'[y](?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'ø(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ɔ', 'œ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )
    
    # Low Rhenish: /ɪ/ > /e/
    if word.in_region(NorthRhine):
        word.sub('ɪ', 'e')
        word.sub(rf'eː(?![rʀ][tdn])', 'iː')
        
        # /æ/ > /ɛ/
        word.sub('æ', 'ɛ')

        # Long /uː/ shortens > /u/ before nasals
        word.sub_syl('uː(?=[mnŋ])', 'u', syl_type='CLOSED', description='Long /uː/ shortens > /u/ before nasals')

        # /s/ > /ʃ/ before another consonant in onset
        word.sub_syl(fr'^s(?=[{CONSONANTS}])', 'ʃ', description='/s/ > /ʃ/ before another consonant in onset')

    # Unstressed vowels reduce to /ə/
    word.set_rule(
        patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        exception=['əŋ(ɡ̊?)?$'], # <ing> suffix does not reduce
        description='Unstressed vowels reduce to /ə/')

    return word

def toOldDutch(word, **kwargs):
    word.set_stage('Old Dutch')

    # Old Dutch umlaut: /ɑ/ > [ɛ] when /j/ follows in the next syllable
    word.set_rule(
        patterns=[rf'ɑ(?=ː?[{CONSONANTS}]*j)',
                  ],
        repls=['ɛ'],
        exception=['ɛ(xx|hh)'], # blocked by <hh> (<lahhan> 'LAUGH')
        id='Old Dutch umlaut',
        description='Old Dutch umlaut: /ɑ/ > /ɛ/ when /j/ follows in the next syllable'
    )

    # /-jen/ verbal suffix simplifies to /-en/
    if VERB_TAG in word.pos:
        word.sub('jen$', 'en', description='/-jen/ verbal suffix simplifies to /-en/')

    # /j/ is lost following two consonants
    word.sub(rf'(?<=[{CONSONANTS}])([{CONSONANTS}])j', r'\1', description='/j/ is lost following two consonants')

    # Long mid vowels /ɔː, eː/ diphthongize to /u̯o, iə̯/
    word.multisub(
        patterns=['ˈɔː', 'ˈeː'],
        repls=['ˈuo̯', 'ˈiə̯'],
        description='Long mid vowels /ɔː, eː/ diphthongize to /u̯o, iə̯/'
    )
    word.sub('iːɔ', 'iu̯')

    # /ˈuo̯/ > /uː/ before /r/
    word.sub('uo̯r', 'uːr', description='/uo̯/ > /uː/ before /r/')

    # /uː/ > /yː/
    word.sub('uː', 'yː')
    # /ui/ > /y/
    word.sub('ui', 'yi')
    
    # /ɑː/ > /aː/
    word.sub('ɑː', 'aː')
    
    # /eu̯/ > /iu̯/ before /w/
    word.sub('eu̯(?=w)', 'iu̯', description='/eu̯/ > /iu̯/ before /w/')
    
    # /ew/ > /io̯/
    word.sub('ew', 'io̯', description='/ew/ > /iu̯/')

    # Diphthong shifts: /ɑi̯, ɑu̯, eu̯/ > /ei̯, ɔu̯, io̯/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯', 'eu̯'],
        repls=['ei̯', 'ɔu̯', 'io̯'],
        description='Diphthong shifts: /ɑi̯, ɑu̯, eu̯/ > /ei̯, ɔu̯, io̯/'
    )

    # Monophthongization: /ei̯, ɔu̯/ > /eː, oː/
    # Diphthong /ei̯/ remains and merges with /ɛi̯/ in certain cases (before velars + /l/?): <eik>, <eigen>, <heilig>
    word.multisub(
        patterns=['ei̯(?![kɡɫl])', 'ɔu̯(?!w)'],
        repls=['eː', 'oː'],
        description='Monophthongization: /ei̯, ɔu̯/ > /eː, oː/'
    )
    
    # /ɛ/ > /e/
    word.sub('ɛ(?!i̯)', 'e')
    # /ɔ/ > /o/
    word.sub('ɔ(?!u̯)', 'o')
    
    # /ej/ > /ei̯/
    word.sub('ej+', 'ei̯', description='/ej/ > /ei̯/')

    # Geminate /hh/ > /xx/
    word.sub('hh', 'xx', description='Geminate /hh/ > /xx/')

    # Loss of word-final geminates
    word.sub(rf'([{CONSONANTS}])\1$', r'\1', description='Loss of word-final geminates')

    # Final obstruent devoicing
    word.devoice_map = LowFranconianDevoiceMap()
    word.set_rule(
        func=finalDevoicing,
        phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ɣ'],
        devoice_dict=word.devoice_map,
        id='final obstruent devoicing',
        description='Final obstruent devoicing')

    return word


def toMiddleDutch(word, **kwargs):
    # MIDDLE DUTCH (c. 1150-1500 CE)
    word.set_stage('Middle Dutch')

    # Elision of intertonic unstressed vowels (only after sonorants?)
    word.sub(fr'([{VOWELS}][̃ː]*([{VOWELS}]̯)?[rlwjnm]+)([{VOWELS}])([{CONSONANTS}]*[{VOWELS}][ː̃]*)(?!̯)',
             r'\1\4',
             exception=[f'[{OBSTRUENTS}][{OBSTRUENTS}][{OBSTRUENTS}]'],
             description='Elision of intertonic unstressed vowels')

    # /ei̯/ > /ɛi̯/ elsewhere (before velars + /l/?): <eik>, <eigen>, <heilig>
    word.sub('ei̯', 'ɛi̯', description='/ei̯/ > /ɛi̯/')

    # /yːw/ > /yː/
    word.sub('yːw', 'yː')
    # /iu̯/ > /yː/ (not before nasals and /w/?)
    if not word.in_region(SouthwestNetherlands) or word.in_region(Holland):
        word.sub('iu̯(?![nw])', 'yː')

    # /ui/ > /yː/
    word.sub('yi', 'yː')

    # /uo̯/ > /uə̯/
    word.sub("uo̯", "uə̯", description="/uo̯/ > /uə̯/")
    
    # /w/ deletes after glide
    if word.in_region(Holland):
        word.set_rule(
            patterns=['̯[wʋ]'], 
            repls=['̯'],
            description='/w~ʋ/ deletes after glide'
        )
    
    # Old Dutch long mid vowels /eː, oː/ diphthongize to /oɔ̯, eɛ̯, (øœ̯)/ <ô, ê>
    word.multisub(
        patterns=['eː', 'oː'],
        repls=['eɛ̯', 'oɔ̯'],
        description='Old Dutch long mid vowels /eː, oː/ diphthongize to /oɔ̯, eɛ̯/'
    )

    # Intervocalic /h/ is deleted
    word.sub(fr'([{VOWELS}][ː̯̃]?)h(ˈ?[{VOWELS}])', r'\1\2', description='Intervocalic /h/ is deleted')

    # /l/ darkens to /ɫ/ between a back vowel and a dental consonant
    word.sub(r'([aɑoɔuʊ](.̯)?)l(?=[tdθð])', r'\1ɫ', description='/l/ darkens to /ɫ/ between a back vowel and a dental consonant')

    # Short /u/ lowered to /o/
    # unless /i/ followed in next syllable (unless /r/ intervenes?)
    # Does not occur in West Flemish
    exceptions = ['oɣ', rf'o[{CONSONANTS}]*(?<!r)i(?!ŋ)']
    if word.in_region(Zeeland):
        exceptions.append('oŋ')
    if not word.in_region(Flanders):
        word.sub('u(?!ː|.?̯)', 'o', exception=exceptions, description='Short /u/ lowered to /o/')

    # Unstressed short /i/ merged with /e/
    word.sub('(?<!ˈ)i(?![ː̯ŋ])', 'e', description='Unstressed short /i/ merged with /e/')

    # /ɑ/ merged with /o/ before /ɫ, w/
    word.sub(r'ɑ(ɫ|w)', r'o\1', description='/ɑ/ merged with /o/ before /ɫ, w/')

    # /ɫ/ vocalizes to /w/ in syllable coda
    word.sub_syl(rf'([{VOWELS}].*)ɫ', r'\1w', syl_type='CLOSED', description='/ɫ/ vocalizes to /w/ in syllable coda')

    # /ow, oʋ/ > /ɔu̯/
    word.sub('o[wʋ]+', 'ɔu̯', description='/ow/ > /ɔu̯/')

    # Dental fricatives /θ, ð/ merged with /d/, geminate /θθ/ becomes /ss/
    word.sub('θθ', 'ss')
    word.sub('[θð]', 'd', description='Dental fricatives /θ, ð/ merged with /d/')

    # <-Vng> generalized to <-ing>
    word.sub(rf'(?<!ˈ)[{VOWELS}](?=ŋ(ɡ̊?)?$)', 'i', description='<-Vng> generalized to <-ing>')
    
    # Unstressed vowels reduce to /ə/
    word.set_rule(
        patterns=[rf'(?<!ˈ)[{VOWELS}]ː?(?!(.?̯)|̃)', r'ə+'],
        repls=[r'ə', 'ə'],
        exception=['əŋ(ɡ̊?)?$'], # <ing> suffix does not reduce
        description='Unstressed vowels reduce to /ə/')

    # /io̯, ie̯/ > /iə̯/
    word.sub('(io̯|ie̯|iu̯)ə?', 'iə̯', description='/io̯, ie̯, iu̯/ > /iə̯/')
    # /iə/ sequences coalesces to diphthong /iə̯/
    word.sub('iə(?!̯)', 'iə̯', description='/iə/ sequences coalesces to diphthong /iə̯/')

    # Zeeland and Flanders: cardinal numbers develop epenthetic schwa (if not already present)
    # Could postulate that this occurred everywhere and was later loss in Hollandic with universal loss of final schwa,
    # but Middle Dutch spelling does not reflect this
    if word.in_region(Zeeland, Flanders) and NUMERAL_TAG in word.pos:
        word.sub('(?<!ə)$', 'ə', description='Cardinal numbers develop epenthetic schwa')

    # Voiced and voiceless fricatives are merged:
    # Voicing assimilates to following phone
    # Voiceless word finally and before voiceless obstruents (+nasals), else voiced
    word.devoice_map = LowFranconianDevoiceMap()
    word.modify_rule(
        id='final obstruent devoicing',
        devoice_dict=word.devoice_map,
    )
    word.multisub(
        patterns=[
            '(?<!f)f(?![tpksfθxχnm]|$)',
            '(?<!θ)θ(?![tpksfθxχlɫnm]|$)',
            '(?<!s)s(?![tpksfθxχlɫnm]|$)',
            '^x',
            '^h'
        ],
        repls=['v', 'ð', 'z', 'ɣ', 'ɦ'],
        description='Voiceless fricatives become voiced syllable-initially: /f, θ, s, x, h/ > /v, ð, z, ɣ, ɦ/'
    )

    # /ɛ/ > /ɛi̯/ before /n/ plus another consonant, e.g. <einde>
    word.sub(fr'ɛ(?=n[{CONSONANTS}])', 'ɛi̯', description='/ɛ/ > /ɛi̯/ before /n/ plus another consonant')

    # /l/ darkens to /ɫ/ everywhere # Middle Dutch
    word.sub('l', 'ɫ', description='/l/ darkens to /ɫ/ everywhere')

    # /ft/ > /xt/ (e.g. <lucht>)
    word.sub('ft', 'xt')

    # Short /i, y/ lowered to /ɪ, ʏ/
    word.multisub(
        patterns=[
            'i(?![ː̯]|.̯)',
            'y(?![ː̯]|.̯)'],
        repls=['ɪ', 'ʏ'],
        description='Short /i, y/ lowered to /ɪ, ʏ/'
    )
    
    # /ɪ/ lowers further to /e/ before /r/
    word.sub('ɪ(?=r)', 'e', description='/ɪ/ lowers further to /e/ before /r/')

    def rN_to_reN():
        # rN > rəN
        word.add_illegal_sequence(fr'([rɾ])([{LIQUIDS}{NASALS}])$',
                                r'\1ə\2',
                                description='Insert /ə/ to break up illegal consonant clusters at end of words',
                                immediate=True
                                )
    if word.in_region(SouthwestNetherlands) and not word.in_region(Holland):
        rN_to_reN()
    
    # Lengthening of (non-low?) vowels before /r/ + dental consonant (shared with Limburgish and Low German)
    # within a syllable only? e.g. <herte> 'HEART' does not lengthen
    word.sub(rf'([oɔuʊyʏiɪeɛøœ])r([tdn])', r'\1ːr\2', description='Lengthening of vowels before /r/ + dental consonant')

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{VOWELS}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', description='Short vowels in stressed open syllables become long')

    if word.in_region(SouthwestNetherlands): # Afrikaans: after open syllable vowel lengthening
        rN_to_reN()

    # Stressed /eː/ > /ɛː/ before tautosyllabic /r/
    word.sub_syl('ˈeː(?=r)', 'ˈɛː', description='Stressed /eː/ > /ɛː/ before tautosyllabic /r/')

    # Lengthened /ɪː, ʏː/ lowered to /eː, øː/
    word.multisub(
        patterns=['ɪː', 'ʏː'],
        repls=['eː', 'øː'],
        description='Lengthened /ɪː, ʏː/ lowered to /eː, øː/')

    # /sk/ > /sx/
    word.sub('sk', 'sx')

    # Borrowings from Middle English
    word = word.loan_from(
        etyma=[
            "bˈɑi̯tɑz", # BOAT
        ],
        patterns=['ɔː'],
        repls=['oɔ̯'],
        source=MiddleEnglish,
        description="Borrowed from Middle English"
    )

    return word

def toModernDutch(word, **kwargs):
    word.set_stage('Early Modern Dutch')

    # /w/ > /ʋ/ except in long diphthongs <eeuw>, <ieuw>
    word.sub('(?<!ː)w', 'ʋ', description='/ʋ/ > /w/')

    # /ɣ/ > /j/ before /i/
    if not word.in_region(Flanders):
        word.sub('ɣ(?=ˈ?i)', 'j', description='/ɣ/ > /j/ before /i/')

    # /x/ in Middle Dutch <hooch> reanalyzed as devoiced [ɣ̊] due to final obstruent devoicing
    word.add_irregularity(
        etyma=['xˈɑu̯xɑz'],
        patterns=['x$'],
        repls=['ɣ̊'],
        description='/x/ in Middle Dutch <hooch> reanalyzed as devoiced [ɣ̊] due to final obstruent devoicing'
    )

    # Long vowels /iː, yː/ diphthongize to /ɛi̯, œy̯/ (not in West Flemish or Zeelandic)
    if word.in_region(Holland):
        word.multisub(
            patterns=['ˈiː(?!r)', 'ˈyː(?!r)'],
            repls=['ˈɛi̯', 'ˈœy̯'],
            description='Stressed long vowels /iː, yː, ɔː, eː/ diphthongize to /ɛi̯, œy̯, iə̯/'
        )

    # Loss of gemination
    word.end_rule(id='Intervocalic /s/ > /z/')
    word.transform(degeminate, phones=list(CONSONANTS), description='Loss of gemination')

    word.sub('r', 'ɾ')

    # Non-initial /sx/ simplified to /s/
    word.sub('(?<!^)sx', 's', description='Non-initial /sx/ simplified to /s/')

    # Hollandic: Loss of final schwa except on inflected adjectives and plural nouns
    if word.in_region(Holland):
        if PLURAL_TAG not in word.morph:
            word.sub('ə$', '', description='Loss of final schwa')
    if not word.in_region(SouthHolland, Zeeland):
        # Standard Dutch and West Flemish
        # Plural generalized to <-en> for all nouns
        if PLURAL_TAG in word.morph:
            word.sub('ə$', 'ən', description='Plural generalized to <-en> for all nouns')

    if word.in_region(Holland):
        # /iə̯, uə̯/ > /iː, uː/
        word.sub('uə̯', 'uː')
        word.sub('iə̯', 'iː')

    if not word.in_region(Flanders):
        # /ɣ, x/ merged to /x~χ/
        if word.in_region(Zeeland):
            x_target = 'x'
        else:
            x_target = 'χ'
        word.sub('[ɣx][̥̊]?', x_target, description=f'/ɣ, x/ merged to /{x_target}/')

    # Middle High Dutch "soft-long" mid vowels merge with "sharp-long" mid vowels
    # Standard Dutch (North Hollandic): merge with monophthongs (soft-long)
    # Afrikaans (South Hollandic): merge with diphthongs (sharp-long)
    # Zeelandic: merge with diphthongs only before /r/
    # West Flemish: keep fully distinct
    # Similarly, MHD "sharp-long" <â> /aː/ and <soft long> <ā> /ɑː/ merge in Hollandic
    # Standard Dutch merges to sharp-long, Afrikaans and West Flemish merge to soft-long
    # Zeelandic merges to sharp-long before /r/ only
    if word.in_region(SouthHolland, Flanders):
        word.sub('aː', 'ɑː', description='"Sharp-long" /aː/ is merged with "soft-long" /ɑː/')
        if word.in_region(SouthHolland):
            word.multisub(
                patterns=['oː', 'eː'],
                repls=['oɔ̯', 'eɛ̯'],
                description='South Holland: Middle High Dutch "soft-long" mid vowels merge with "sharp-long" mid vowels'
            )
    elif word.in_region(Zeeland):
        word.multisub(
            patterns=['oː(?=[rɾ])', 'eː(?=[rɾ])'],
            repls=['oɔ̯', 'eɛ̯'],
            description='Zeeland: Middle High Dutch "soft-long" mid vowels merge with "sharp-long" mid vowels before /r/'
        )
        word.sub('ɑː(?=[rɾ])', 'aː', description='Zeeland: MHD "soft-long" /ɑː/ is merged with "sharp-long" /aː/ before /r/')
    elif word.in_region(Holland):
        word.multisub(
            patterns=['oɔ̯', 'eɛ̯'],
            repls=['oː', 'eː'],
            description='North Holland: Middle High Dutch "sharp-long" mid vowels merge with "soft-long" mid vowels'
        )
        word.sub('ɑː', 'aː', description='"Soft-long" /ɑː/ is merged with "sharp-long" /aː/')

    # /ŋɡ/ simplifies to /ŋ/
    if word.in_region(Holland):
        word.sub('ŋɡ[̥̊]?', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')
    else:
        # /ŋɡ/ simplifies to /ŋ/ except word-finally
        word.sub('ŋɡ[̥̊]?(?![̥̊]?$)', 'ŋ', description='/ŋɡ/ simplifies to /ŋ/')

    if word.in_region(SouthwestNetherlands):
        return toSouthwesternDutch(word, **kwargs)

    word.set_stage('Modern Standard Dutch')

    # /ɔu̯/ > /ɑu̯/ (alternatively /ɔu̯/)
    word.sub('ɔu̯', 'ɑu̯')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'i(?![ː̯]|.̯)',
                  rf'[yu](?![ː̯]|.̯)',
                  rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  ],
        repls=['ɪ', 'ʏ', 'ɔ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )
    # Then long high vowels shorten
    word.sub(r'([iu])ː', r'\1', description='Long high vowels shorten: /iː, uː/ > /i, u/')

    return word

def toAfrikaans(word, **kwargs):
    word.set_stage('Afrikaans')

    # Loss of verb inflection for person/infinitive
    if VERB_TAG in word.pos:
        word.sub('ə[nt]?$', '', description='Loss of verb inflection for person/infinitive')

    # /sx/ reverts to /sk/
    word.sub('sχ', 'sk', description='/sx/ reverts to /sk/')

    # /ɾ/ reverts back to trilled /r/
    word.sub('ɾ', 'r', description='/ɾ/ reverts back to trilled /r/', uncertain=True)

    # Word-final /sx, xt/ simplified to /s, x/
    word.sub('sx$', 's', description='Word-final /sx/ simplified to /s/')
    word.sub(r'([xχ])t$', r'\1', description='Word-final /xt/ simplified to /x/')

    # /v, z, ɣ/ merge with /f, s, χ/
    # except intervocalic /v/
    word.multisub(
        patterns=['[fv][̥̊]?', '[sz][̥̊]?'],
        repls=['f', 's'],
        exception=[fr'(?<=[{VOWELS}ː̯])f(?=[ˈ{VOWELS}])'],
        description='/v, z/ merge with /f, s/'
    )

    # /ʋ/ > /v, w/
    #word.sub(r'([bptdksz[̥̊]?)ʋ', r'\1w', description='/ʋ/ > /w/ after obstruents')
    word.sub('ʋ', 'v', description='/ʋ/ > /v/')

    # Afrikaans diphthong shifts: /œy̯, ɔu̯, ɛi̯/ > /œɪ̯, œu̯, əɪ̯/
    word.multisub(
        patterns=['ɔu̯', 'œy̯', 'ɛi̯'],
        repls=['œu̯', 'œɪ̯', 'əɪ̯'],
        description='Afrikaans diphthong shifts: /œy̯, ɔu̯, ɛi̯/ > /œɪ̯, œu̯, əɪ̯/'
    )

    # Short /ɑ/ > /a/
    word.sub('ɑ(?!ː)', 'a', description='Short /ɑ/ > /a/')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'o(?![ː̯]|.̯)',
                  rf'e(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  ],
        repls=['ɔ', 'ɛ', 'œ'],
        description='Short mid vowels laxen and lower'
    )
    # Then long high vowels shorten
    word.sub(r'([iu])ː', r'\1', description='Long high vowels shorten: /iː, uː/ > /i, u/')
    # /ɪ/ lowered further to /ə/
    word.sub('ɪ(?!.?̯)', 'ə', description='/ɪ/ lowered further to /ə/')
    # /rən/ > /rəŋ/
    word.sub('rən$', 'rəŋ')
    
    # /ɛ/ > /æ/ before /r, ɫ, k/
    word.sub('ɛ(?=[rɫk])', 'æ', description='/ɛ/ > /æ/ before /r, ɫ, k/')

    return word


@loanword_source
def toSouthwesternDutch(word, **kwargs):
    word.set_stage("Modern Southwestern Dutch")

    # /oɔ̯, eɛ̯/ > /ʊə̯~oə̯, eə̯~ɪə̯/
    if word.in_region(Flanders): # West Flemish
        diphthong_targets = ['oə̯', 'eə̯']
    else: # Zeelandic and Afrikaans
        diphthong_targets = ['ʊə̯', 'ɪə̯']
    word.multisub(
        patterns=['oɔ̯', 'eɛ̯'],
        repls=diphthong_targets,
        description=f'/oɔ̯, eɛ̯/ > /{", ".join(diphthong_targets)}/'
    )
    
    # /e, ɛ/ > /æ/ before tautosyllabic /r, l/
    word.sub_syl('[eɛ](?=[rɾlɫ])', 'æ', description='/e, ɛ/ > /æ/ before tautosyllabic /r, l/')

    # /oː, uː/ > /øː/
    afrikaansEuEtyma = [
        "nˈozu", # NOSE <neus>
        "sˈunuz", # SON <seun>
        "xnˈuts", # NUT <neut>
        "xˈunɑŋɡɑ̃", # HONEY <heuning>
    ]
    if word.in_region(Flanders):
        word.sub(rf'[ou]ː(?![rɾ]([{CONSONANTS}]|ə[{CONSONANTS}]$))', 'øː', description='/oː, uː/ > /øː/')
    elif word.in_region(Zeeland):
        word.sub('oː(?![rɾ])', 'øː', description='/oː/ > /øː/')
        word.loan_into(
            etyma=afrikaansEuEtyma,
            target_lects=["Pre-Afrikaans"],
        )
    elif word.in_region(SouthAfrica):
        word.set_stage("Pre-Afrikaans")
        # /oː/ > /øː/ (> /ɪø̯/) occurs only sporadically in Afrikaans in certain words
        # Can be regarded as individual lexical swaps from Zeelandic substrate varieties in pre-Afrikaans
        word = word.loan_from(
            etyma=afrikaansEuEtyma,
            patterns=['ə$', 'ŋɡ[̥̊]?'],
            repls=['', 'ŋ'],
            source=Zeelandic,
            description='Zeelandic influence: /ʊə̯/ (from earlier /oː/) > /øː/ sporadically'
        )
        word.sub("øː", "ɪø̯")

    # Point at which Afrikaans branches off
    if word.in_region(SouthAfrica):
        return word

    # Loss of /ɦ/
    word.sub('ɦ', '', description='Loss of /ɦ/')

    # /iː/ > /yː/ adjacent to labials (but not preceding a /n, r)
    word.sub(r'([vʋw]ˈ?)iː(?![mnŋrɾ])', r'\1yː', description='/iː/ > /yː/ adjacent to labials')

    # /iː/ > /i/
    word.sub('iː', 'i')

    # /ɑː/ > /ɒː/
    word.sub('ɑː', 'ɒː')

    # Zeelandic
    if word.in_region(Zeeland):
        return toZeelandic(word, **kwargs)
    # West Flemish
    elif word.in_region(WestFlanders):
        return toWestFlemish(word, **kwargs)

    return word

def toZeelandic(word, **kwargs):
    word.set_stage('Zeelandic')

    # /-ən/ suffix on verbs reduces to schwa
    if VERB_TAG in word.pos:
        word.sub('ən$', 'ə', description='/-ən/ suffix on verbs reduces to schwa')

    # /iə̯, uə̯/ > /iː, uː/
    # (same change occurred in Hollandish, but earlier)
    word.sub('uə̯', 'uː')
    word.sub('iə̯', 'iː')

    # /aː/ > /ɛː/
    word.sub('aː', 'ɛː')
    
    # /ɛi̯/ > /æi̯/
    word.sub('ɛi̯', 'æi̯')
    
    # /ɪ/ > /i/ before /ŋ/
    word.sub(r'(ɪ)(?=ŋ)', r'i', description='/ɪ/ > /i/ before /ŋ/')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[
            rf'[yu](?![ː̯ŋ]|.̯)',
            rf'o(?![ː̯ŋ]|.̯)',
            rf'e(?![ː̯ŋ]|.̯)',
        ],
        repls=['ʏ', 'ɔ', 'ɛ'],
        description='Short high and mid vowels laxen and/or lower'
    )
    
    # /ɔu̯/ > /ɑu̯/
    word.sub('ɔu̯', 'ɑu̯')

    return word

def toWestFlemish(word, **kwargs):
    word.set_stage('West Flemish')

    # /u/ > /ɔu̯/ before nasal coda
    word.sub_syl(
        r'u(?=[nŋ])',
        'ɔu̯',
        syl_type='CLOSED',
        illegal_onset=['ŋ'],
        description='/u/ > /ɔu̯/ before nasal coda'
    )

    # /sx/ > /ʃx/
    word.sub('s(?=[kxh])', 'ʃ', description='/sx/ > /ʃx/')

    # /ɣ/ > /ɦ/
    word.multisub(
        patterns=['ɣ̊', 'ɣ'],
        repls=['ɦ̥', 'ɦ'],
        description='/ɣ/ > /ɦ/'
    )
    
    # /x/ > /h/
    word.sub('x', 'h')

    # /r/ > /ɾ/
    word.sub('r', 'ɾ')

    # /ɫ/ > /w/ in coda before another consonant
    word.sub_syl(f'(?<!^)ɫ(?=[{CONSONANTS}])', 'w', syl_type='CLOSED', use_context=True, description='/ɫ/ > /w/ in coda before another consonant')
    word.sub('ɑ(?=w)', 'ɔ', description='/ɑ/ > /ɔ/ before /w/')

    # Short vowels lower/laxen
    word.multisub(
        patterns=[rf'o(?![ː̯]|.̯)',
                  rf'[eɛ](?![ː̯]|.̯)',
                  rf'ˈɪ(?![ː̯]|.̯)',
                  rf'u(?![ː̯]|.̯)',
                  ],
        repls=['ɔ', 'æ', 'ˈɛ', 'œ'],
        description='Short vowels laxen and lower'
    )
    word.sub('ɔu̯', 'u')
    word.sub('ɛː?(i̯|j)', 'ɛː', description='/ɛi̯~ɛj/ > /ɛː/')

    # Epenthetic /j/ inserted
    word.sub(rf'(?<=[ə̯])ə$', 'jə', description='Epenthetic /j/ inserted')
    
    # /ən/ simplifies to /n̩/
    word.sub('ən$', 'n̩', description='/-ən/ simplifies to /n̩/')
    # /ər/ simplifies to /ɾ̩/
    word.sub('əɾ$', 'ɾ̩', description='/-əɾ/ simplifies to /ɾ̩/')

    return word


OldFrankish = Lect(
    name = "Old Frankish",
    ancestor= ProtoWestGermanic,
    innovations = [toLateWestGermanic, toOldFrankish],
    regions = [Netherlands]
)

OldDutch = Lect(
    name = "Old Dutch",
    ancestor = OldFrankish,
    innovations = [toOldDutch]
)

MiddleDutch = Lect(
    name = "Middle Dutch",
    ancestor = OldDutch,
    innovations = [toMiddleDutch]
)

ModernDutch = Lect(
    name = "Modern Dutch",
    ancestor = MiddleDutch,
    innovations = [toModernDutch],
    regions = [Holland]
)

Afrikaans = Lect(
    name = "Afrikaans",
    ancestor = ModernDutch,
    innovations = [toAfrikaans],
    regions = [SouthAfrica]
)

Zeelandic = Dialect(
    ModernDutch,
    name = "Zeelandic",
    regions = [Zeeland]
)

WestFlemish = Dialect(
    ModernDutch,
    name = "West Flemish",
    regions = [WestFlanders]
)

Limburgish = Lect(
    name = "Limburgish",
    ancestor = OldFrankish,
    innovations = [toMeuseRhenish],
    regions = [Limburg]
)

LowRhenish = Dialect(
    Limburgish,
    name = "Low Rhenish",
    regions = [MeuseRhine, NorthRhine]
)
