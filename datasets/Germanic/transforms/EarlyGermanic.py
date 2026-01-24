from datasets.Germanic.transforms.regions import (CentralGermany, EastScandinavia, Netherlands,
                                                  NorthSea, Scandinavia,
                                                  UpperGermany)
from histphon.constants import (ADJECTIVE_TAG, CONSONANTS, FEMININE_TAG, FRICATIVES,
                                MASCULINE_TAG, NASALS, NEUTER_TAG, NOUN_TAG, NUMERAL_TAG,
                                OBSTRUENTS, PRONOUN_TAG, VERB_TAG, VOWELS)
from histphon.reconstruction import Lect


def toNorthwestGermanic(word, **kwargs):
    word.set_stage('Northwest Germanic')

    # Relic of Verner's Law:
    # /s/ > /z/ when non-initial and stem-final, preceding inflectional suffix
    # needed here for EAR <ˈɑu̯sɔːː> and DRY <θˈursuz> in North and West Germanic
    word.sub('(?<=[ː̯r])s(?=ɔːː|uz$)', 'z', description="Verner's Law: /s/ > /z/ when non-initial and stem-final, preceding inflectional suffix")

    # /a/-mutation: stressed /u/ is lowered to /o/ when a non-high vowel follows in the next syllable
    exceptions = [rf'o[{NASALS}][{CONSONANTS}]', rf'o[{CONSONANTS}]*j', 'ow']
    if word.in_region(Scandinavia):
        # Norse version doesn't seem to occur before /l/ + dentals or fricatives (unsure though)
        # North Frisian also seems to follow Norse pattern (added East Scandinavia as region)
        exceptions.append(fr'ol(?=[θðtdszlr]|[{FRICATIVES}])')
    elif word.in_region(UpperGermany, CentralGermany):
        # High German: not blocked by /l/
        pass
    else:
        # remaining West Germanic, only blocked by geminate /ll/
        exceptions.append('oll')
    if word.in_region(Netherlands, UpperGermany, CentralGermany):
        # High German and Low Franconian: blocked by /xs/
        exceptions.append('oxs')
    if not word.in_region(EastScandinavia):
        exceptions.append('om')
    if word.in_region(UpperGermany, CentralGermany):
        # High German: blocked by /rm/
        exceptions.append('orm')
    word.sub(rf'(?<=ˈ)u(?=[{CONSONANTS}]*ˈ?[ɑæaɛeoɔ])', 'o', 
            exception=exceptions,
            description='/a/-mutation: /u/ is lowered to /o/ when a non-high vowel follows in the next syllable')

    # /ɔːu̯/ merged with /ɔːː/
    word.sub('ɔː?u̯', 'ɔːː', description='/ɔ(ː)u̯/ > /ɔːː/')
    
    # Stressed /ɛː/ > /aː/
    word.sub('ˈɛː', 'ˈɑː', description='Stressed /ɛː/ > /aː/')
    

    return word

def toWestGermanic(word, **kwargs):
    word.set_stage('West Germanic')

    # Long vowels are shortened in unstressed syllables (unless part of the inflectional ending?)
    word.sub(fr'(?<!ˈ)([{VOWELS}]+̃?)ː(?![ː̯]|$)', r'\1',
             exception=["[ɑɔ]nɑ̃$"], # -ɑːnɑ̃/-ɔːnɑ̃ ending of verbal infinitives does not shorten
             description='Long vowels are shortened in unstressed syllables')
    
    # Unstressed /ɑː/ > /ɛː/ (unsure)
    word.sub('(?<!ˈ)ɑː', 'ɛː', description='Unstressed /ɑː/ > /ɛː/', uncertain=True)

    # Unstressed /ɑi̯, ɑu̯/ > /ɛː, ɔː/
    word.multisub(
        patterns=[r'(?<!ˈ)ɑi̯', r'(?<!ˈ)ɑu̯'],
        repls=['ɛː', 'ɔː'],
        description='Unstressed /ɑi̯, ɑu̯/ > /ɛː, ɔː/'
    )
    
    # Relic of Verner's Law:
    # /θ/ > /ð/ when non-initial and stem-final, preceding inflectional suffix
    # Note: unsure if the requirement of a preceding long vowel is valid, but is needed to distinguish <BLOOD> from <BATH> 
    word.sub('(?<=ː)θ(?=(i?jɑn)?[ɑɔ][̃ː]*$)', 'ð', description="Verner's Law: /θ/ > /ð/ when non-initial and stem-final, preceding inflectional suffix")

    # Loss of word-final /-(i)z/ suffix
    # Adjectives lose only /-z/, others (= nouns) lose /-iz/
    if ADJECTIVE_TAG in word.pos:
        word.sub(fr'(z|(?<=[ptkfɸθ])s)$', '', description='Loss of word final /-z/ suffix')
        word.sub('ijɑ$', 'iː', description='Adjectival /-ijɑ/ suffix > /-iː/')
    elif NOUN_TAG in word.pos:
        word.sub(rf'z$', r'', description='Loss of /-z/ suffix')
        word.sub('(?<=[ptkfɸθ])s$', r'', 'Loss of /-z/~/-s/ suffix')
    # Loss of /-ɑ/ and /-ɑ̃/ suffixes
    word.sub(f'ɑ̃?$', '', description='Loss of /-ɑ/ and /-ɑ̃/ suffixes')
    # /ɔ̃/ suffix > /ɑː/
    word.sub(f'((?<=w)j)?ɔ̃ː?$', 'ɑː', description='/(j)ɔ̃ː, ɔː/ suffix > /ɑː/', uncertain=True)
    # /ɔː/ suffix > /u/
    word.sub(rf'ɔː(?=$)', 'u', description='/ɔː/ suffix > /u/')

    # Adjectival /u/ suffix > /iː/
    if ADJECTIVE_TAG in word.pos:
        word.multisub(
            patterns=['(?<=[kɡ])u$', 'u$'],
            repls=['ʷiː', 'iː'],
            description='Adjectival /u/ suffix > /iː/'
        )

    # /zw, ðw/ > /ww/
    word.sub(r'[zð]w', 'ww', description='/zw, ðw/ > /ww/')

    # /ew/ > /eu̯/
    word.sub('ew(?!u)', 'eu̯', description='/ew/ > /eu̯/')

    # /x/ > /h/ except before obstruents or word-finally
    word.multisub(
        patterns=[f'x(?![ʷ{OBSTRUENTS}]|$)'], 
        repls=['h'],
        description='/x/ > /h/ except before obstruents or word-finally')

    # /ɸ/ > /f/
    word.sub('ɸ', 'f')

    # /ð/ > /d/
    word.sub('ð', 'd')

    # /z/ > /ʀ/
    word.sub('z', 'ʀ')

    # Intervocalic /s/ is voiced to /z/
    word.set_rule(
        patterns=[rf'([{VOWELS}][ː̯̃n]*)s(?=ˈ?[{VOWELS}])'],
        repls=[r'\1z'],
        id='Intervocalic /s/ > /z/',
        description='Intervocalic /s/ is voiced to /z/'
    )
    word.set_rule(patterns=['z$'], repls=['s'], id='/z/ final devoicing', description='/z/ devoices word-finally')

    # West Germanic gemination: consonants (but not /r~ʀ, z~s/) after a short vowel and before /j/ are geminated
    word.sub(rf'(?<={[VOWELS]})([^{VOWELS}jrʀzsː̯̃])j', r'\1\1j', description='West Germanic gemination before /j/')

    # West Germanic gemination: inconsistently before /l/ (e.g. EN apple, NL appel, DE Apfel - all require double /p/)
    word.sub(rf'(?<={[VOWELS]})([pb])l', r'\1\1l', description='West Germanic gemination before /l/')

    # /-ɔː/ suffix shortens to /-o/
    word.sub('ɔː$', 'ɔ', description='/-ɔː/ suffix shortens to /-ɔ/')
    # /-ɔːː/ suffix shortens to /-ɔː/
    word.sub('ɔːː$', 'ɔː', description='/-ɔːː/ suffix shortens to /-ɔː/')
    # /-ɔː/ suffix (former /-ɔːː/)> /ɑː/ on neuter nouns
    if NEUTER_TAG in word.morph and NOUN_TAG in word.pos:
        word.sub('ɔː$', 'ɑː', description='/-ɔː/ suffix > /ɑː/ on neuter nouns')
    word.sub(r'(?<![ˈj])ɔ(?!ː)', 'ɑ', description='Unstressed /ɔ/ > /ɑ/')
    
    # non-adjectives/pronouns:
    # /-iː/ suffix shortens to /-i/
    if not any(pos in word.pos for pos in [ADJECTIVE_TAG, PRONOUN_TAG]):
        word.sub('iː$', 'i', description='/-iː/ suffix shortens to /-i/') 

    # Stressed /ij, j/ > /iː, i/
    word.sub('ˈij', 'ˈiː', description='Stressed /ij/ > /iː/')
    word.sub('(?<!j)j$', 'i', description='Word-final /j/ > /i/')

    # /ijɔ~iːɔ/ > /iu̯/
    word.sub('iːɔ', 'iu̯', uncertain=True)
    # /ij/ > /iː/
    word.multisub(
        patterns=[rf'(?<!ˈ)ij(?=ˈ?[{VOWELS}])', 'ij'], 
        repls=['j', 'iː'],
        syl_type='ALL',
        use_context=True,
        description='/ij/ > /iː~j/'
    )
    
    # /ɑ/ > /ɑu̯/ before /w/
    word.sub('ɑ(?=w)', 'ɑu̯', description='/ɑ/ > /ɑu̯/ before /w/')
    
    # Intertonic short non-high vowels lost
    word.sub(rf'([{VOWELS}].*[^ˈ])([aɑæɐəɛeoɔœø])([^̯ː].*[{VOWELS}])',
             r'\1\3',
             exception=[rf'[{CONSONANTS}]h'],
             description='Intertonic short non-high vowels lost'
    )

    # Intervocalic labialized velars become geminated
    word.sub(fr'(?<=[{VOWELS}ː̯̃])([kɡ])ʷ(?=[{VOWELS}ˈ])', r'\1\1ʷ', description='Intervocalic labialized velars become geminated')

    # Irregularity: /ɸˈɔːr/ > /fˈuir/ as a result of paradigm normalization/leveling from GEN/DAT/INSTR forms <*fui-niz/ni/nē>
    word.add_irregularity(etyma=['ɸˈɔːr'], patterns=['ɔː'], repls=['ui'], description='/ɔː/ > /ui/ as a result of paradigm normalization/leveling')
    
    # Final /Cw/ > /Co/
    word.sub(rf'([{CONSONANTS}][̥̊]*)w$', r'\1o', description='Final /Cw/ > /Co/')

    # Gender changes
    # Feminine > masculine
    word.change_gender(
        FEMININE_TAG, MASCULINE_TAG,
        etyma=[
            "stˈernɔ̃ː", # STAR
        ]
    )

    return word

def toLateWestGermanic(word, **kwargs):
    word.set_stage("Late West Germanic")

    # /e/ raises to /i/ before /k/ (cf. "I", "thick")
    # but seemingly not before other velars
    word.sub('e(?=k)', 'i', uncertain=True, description='/e/ raises to /i/ before /k/')

    # /CʷeB, CʷɛB/ sequences > to /CuB/
    word.multisub(
        patterns=[r'(?!^)ʷ(ˈ)?e(?=[mbpfvw])', r'(?!^)ʷ(ˈ)?ɛ(?=[mbpfvw])'],
        repls=[r'\1u', r'\1u'],
        description='/CʷeB, CʷɛB/ sequences > to /CuB/'
    )
    # Labialized velars (except /xʷ/, which later merges with /h/) merge with plain velars
    # however, before stressed vowel > /kw/
    word.multisub(
        patterns=['ŋʷ', r'([kɡ])([kɡ])?ʷ(?!ˈ)',  r'([kɡ])([kɡ])?ʷ'],
        repls=['ŋ', r'\1\2', r'\1\2w'],
        description='Labialized velars merge with plain velars'
    )
    # Posttonic and postvocalic /xʷ/ > /w~u̯/
    # coalesces with preceding /e/ to /eu̯/ (e.g. WHEEL)
    word.sub(fr'(ˈ.*[{VOWELS}[ː]?)xʷ(?=l)', r'\1u̯', description='Posttonic and postvocalic /xʷ/ > /w~u̯/')

    # -ōn/-ān verb infinitive endings merge to -ōn
    if word.is_pos(VERB_TAG):
        word.sub("(?<!ˈ)ɛːn$", "ɔːn", description="-ōn/-ēn verb infinitive endings merge to -ōn")

    # Stressed /i/ > /e/ before tautosyllabic /r~ʀ/
    if not word.in_region(UpperGermany):
        word.sub_syl('ˈi(?=[rʀ])', 'ˈe', syl_type='CLOSED', description='/i/ > /e/ before tautosyllabic /r/')

    # /ʀ/ lost on pronouns/numerals with compensatory lengthening on stressed vowels
    # Except pronouns in High German
    if ((PRONOUN_TAG in word.pos) and word.in_region(NorthSea, Netherlands)) or (NUMERAL_TAG in word.pos):
        if PRONOUN_TAG in word.pos:
            target_pos = 'pronouns'
        else:
            assert NUMERAL_TAG in word.pos
            target_pos = 'numerals'
        word.multisub(
            patterns=[rf'(?<=ˈ[{VOWELS}])ː?ɑ?ʀ$', r'ɑ?ʀ$'],
            repls=['ː', ''],
            description=f'/ʀ/ lost on {target_pos} with compensatory lengthening on stressed vowels'
        )

    # /ʀ/ merged with /r/
    word.sub('ʀ', 'r', description='/ʀ/ merged with /r/')

    # Feminine nouns: /-u/ suffix > /-ɑ/
    if FEMININE_TAG in word.morph and NOUN_TAG in word.pos:
        word.sub('(?<!ˈ)uː?$', 'ɑ', description='Feminine nouns: /-u(ː)/ suffix > /-ɑ/')

    # Loss of final geminated nasals
    word.sub(r'([mn])\1$', r'\1', description='Loss of final geminated sonorants')

    return word


ProtoNorthWestGermanic = Lect(
    name = 'Proto-Northwest Germanic',
    innovations = [toNorthwestGermanic]
)

ProtoWestGermanic = Lect(
    name = 'Proto-West Germanic',
    ancestor = ProtoNorthWestGermanic,
    innovations = [toWestGermanic]
)
