import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Lect
from histphon.constants import vowels, consonants, obstruents
from phonUtils.initPhoneData import nasals
from datasets.Germanic.transforms.regions import Scandinavia, NorthSea, Netherlands, UpperGermany, CentralGermany

def toNorthwestGermanic(word, **kwargs):
    word.set_stage('Northwest Germanic')

    # /a/-mutation: stressed /u/ is lowered to /o/ when a non-high vowel follows in the next syllable
    exceptions = [rf'o[{nasals}][{consonants}]', rf'o[{consonants}]*j', 'ow']
    if word.in_region(Scandinavia):
        # Norse version doesn't seem to occur before /l/ (unsure though)
        # North Frisian also seems to follow Norse pattern (added East Scandinavia as region)
        exceptions.append('ol')
    elif word.in_region(UpperGermany, CentralGermany):
        # High German: not blocked by /l/
        pass
    else:
        # remaining West Germanic, only blocked by geminate /ll/
        exceptions.append('oll')
    if word.in_region(Netherlands, UpperGermany, CentralGermany):
        # High German and Low Franconian: blocked by /xs/
        exceptions.append('oxs')
    word.sub(rf'(?<=ˈ)u(?=[{consonants}]*ˈ?[ɑæaɛeoɔ])', 'o', 
            exception=exceptions,
            description='/a/-mutation: /u/ is lowered to /o/ when a non-high vowel follows in the next syllable')

    # Norse and Old English (North Sea?): unstressed final /ɔː/ raises to /uː/
    if word.in_region(NorthSea, Scandinavia):
        word.sub('(?<!ˈ)ɔː$', 'uː', description='Unstressed final /ɔː/ raises to /uː/')

    # /ɔːu̯/ merged with /ɔːː/
    word.sub('ɔː?u̯', 'ɔːː', description='/ɔ(ː)u̯/ > /ɔːː/')
    
    # Stressed /ɛː/ > /aː/
    word.sub('ˈɛː', 'ˈɑː', description='Stressed /ɛː/ > /aː/')
    

    return word

def toWestGermanic(word, pos='', regions=[], **kwargs):
    word.set_stage('West Germanic')

    # Long vowels are shortened in unstressed syllables (unless part of the inflectional ending?)
    word.sub(fr'(?<!ˈ)([{vowels}]+̃?)ː(?![ː̯]|$)', r'\1', description='Long vowels are shortened in unstressed syllables')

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
    if word.pos == 'ADJ':
        word.sub(fr'(z|(?<=[ptkfɸθ])s)$', '', description='Loss of word final /-z/ suffix')
        word.sub('ijɑ$', 'iː', description='Adjectival /-ijɑ/ suffix > /-iː/')
        # <þursuz> /θˈursuz/ 'dry' > /þurʀī/
        word.add_irregularity(
            etyma=['θˈursuz'],
            patterns=['su$'],
            repls=['ʀiː'],
            description="<þursuz> /θˈursuz/ 'dry' > /þurʀī/"
        )
    elif 'NOUN' in word.pos:
        word.sub(rf'z$', r'', description='Loss of /-z/ suffix')
        word.sub('(?<=[ptkfɸθ])s$', r'', 'Loss of /-z/~/-s/ suffix')
    # Loss of /-ɑ/ and /-ɑ̃/ suffixes
    word.sub(f'ɑ̃?$', '', description='Loss of /-ɑ/ and /-ɑ̃/ suffixes')
    # /ɔ̃/ suffix > /ɑ/
    word.sub(f'((?<=w)j)?ɔ̃ː?$', 'ɑː', description='/(j)ɔ̃ː, ɔː/ suffix > /ɑː/', uncertain=True)

    # Adjectival /u/ suffix > /iː/
    if word.pos == 'ADJ':
        word.multisub(
            patterns=['(?<=[kɡ])u$', 'u$'],
            repls=['ʷiː', 'iː'],
            description='Adjectival /u/ suffix > /iː/'
        )

    # /zw, ðw/ > /ww/
    word.sub(r'[zð]w', 'ww', description='/zw, ðw/ > /ww/')

    # /x/ > /h/ except before obstruents
    word.multisub(
        patterns=['^xʷ', f'xʷ?(?![{obstruents}]|$)'], 
        repls=['hw', 'h'],
        description='/x/ > /h/ except before obstruents or word-finally')

    # /ɸ/ > /f/
    word.sub('ɸ', 'f')

    # /ð/ > /d/
    word.sub('ð', 'd')

    # /z~ʀ/ > /r/
    word.sub('[zʀ]', 'r')
    
    # /r/ lost on pronouns with compensatory lengthening on stressed vowels
    # Except in High German
    if 'PRON' in word.pos and word.in_region(NorthSea, Netherlands):
        word.multisub(
            patterns=[rf'(?<=ˈ[{vowels}])ː?[rʀ]$', r'[rʀ]$'],
            repls=['ː', ''],
            description='/r/ lost on pronouns with compensatory lengthening on stressed vowels'
        )

    # Postvocalic /s/ is voiced to /z/
    word.sub(rf'([{vowels}][ː̯̃n]*)s(?![ptkfsxh])', r'\1z', description='Postvocalic /s/ is voiced to /z/')
    word.set_rule(patterns=['z$'], repls=['z̥'], id='/z/ final devoicing', description='/z/ surfaces as /z̥/ word-finally')

    # West Germanic gemination: consonants (but not /r, z/) after a short vowel and before /j/ are geminated
    word.sub(rf'(?<={[vowels]})([^{vowels}jrzː̯̃])j', r'\1\1j', description='West Germanic gemination before /j/')

    # West Germanic gemination: inconsistently before /l/ (e.g. EN apple, NL appel, DE Apfel - all require double /p/)
    word.sub(rf'(?<={[vowels]})([pb])l', r'\1\1l', description='West Germanic gemination before /l/')

    # /-ɔː/ suffix shortens to /-o/
    word.sub('ɔː$', 'ɔ', description='/-ɔː/ suffix shortens to /-ɔ/')
    # /-ɔːː/ suffix shortens to /-ɔː/
    word.sub('ɔːː$', 'ɔː', description='/-ɔːː/ suffix shortens to /-ɔː/')
    
    # non-adjectives/pronouns:
    # /-iː/ suffix shortens to /-i/
    if not any(pos in word.pos for pos in ['ADJ', 'PRON']):
        word.sub('iː$', 'i', description='/-iː/ suffix shortens to /-i/') 

    # Stressed /ij, j/ > /iː, i/
    word.sub('ˈij', 'ˈiː', description='Stressed /ij/ > /iː/')
    word.sub('(?<!j)j$', 'i', description='Word-final /j/ > /i/')

    # /ijɔ~iːɔ/ > /iu̯/
    word.sub('iːɔ', 'iu̯', uncertain=True)
    # /ij/ > /iː/
    word.multisub(
        patterns=[rf'(?<!ˈ)ij(?=ˈ?[{vowels}])', 'ij'], 
        repls=['j', 'iː'],
        syl_type='ALL',
        use_context=True,
        description='/ij/ > /iː~j/'
    )
    
    # /ɑ/ > /ɑu̯/ before /w/
    word.sub('ɑ(?=w)', 'ɑu̯', description='/ɑ/ > /ɑu̯/ before /w/')
    
    # Intertonic short non-high vowels lost
    word.sub(rf'([{vowels}].*[^ˈ])([aɑæɐəɛeoɔœø])([^̯ː].*[{vowels}])',
             r'\1\3',
             exception=[rf'[{consonants}]h'],
             description='Intertonic short non-high vowels lost'
    )

    # /e/ raises to /i/ before /k/ (cf. "I", "thick")
    # but seemingly not before other velars
    word.sub('e(?=k)', 'i', uncertain=True, description='/e/ raises to /i/ before /k/')

    # Irregularity: /ɸˈɔːr/ > /fˈuir/ as a result of paradigm normalization/leveling from GEN/DAT/INSTR forms <*fui-niz/ni/nē>
    word.add_irregularity(etyma=['ɸˈɔːr'], patterns=['ɔː'], repls=['ui'], description='/ɔː/ > /ui/ as a result of paradigm normalization/leveling')

    # Old English, Old Frisian, Old Saxon, Old Dutch
    if word.in_region(NorthSea):
        # /θ/ > /d/ adjacent to /l/
        word.multisub(
            patterns=['lθ', 'θl'],
            repls=['ld', 'dl'],
            description='/θ/ > /d/ adjacent to /l/'
        )
    elif word.in_region(Netherlands):
        # /θ/ > /d/ adjacent to /l, n/
        word.multisub(
            patterns=[r'([ln])θ', r'θ([ln])'],
            repls=[r'\1d', r'd\1'],
            description='/θ/ > /d/ adjacent to /l, n/'
        )
    
    # Final /Cw/ > /Co/
    word.sub(rf'([{consonants}][̥̊]*)w$', r'\1o', description='Final /Cw/ > /Co/')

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
