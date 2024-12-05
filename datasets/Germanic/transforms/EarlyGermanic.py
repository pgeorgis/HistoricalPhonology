import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Reflex, Lect
from histphon.constants import vowels, consonants, obstruents, sonorants
from phonUtils.initPhoneData import nasals

def toNorthwestGermanic(word, pos='', regions=[], **kwargs):
    word = Reflex(word, pos=pos)
    word.set_stage('Northwest Germanic', add_regions=regions)

    # /a/-mutation: stressed /u/ is lowered to /o/ when a non-high vowel follows in the next syllable
    # West Germanic version
    if not word.in_region('East Scandinavia', 'West Scandinavia'):
        word.sub(rf'(?<=ˈ)u(?=[{consonants}]*ˈ?[ɑæaɛeoɔ])', 'o', 
                exception=[rf'o[{nasals}][{consonants}]', rf'o[{consonants}]*j'],
                description='/a/-mutation: /u/ is lowered to /o/ when a non-high vowel follows in the next syllable')
    else:
        # Norse version doesn't seem to occur before /l/ (unsure though)
        word.sub(rf'(?<=ˈ)u(?=[{consonants}]*ˈ?[ɑæaɛeoɔ])', 'o', 
                exception=[rf'o[{nasals}][{consonants}]', rf'o[{consonants}]*j', 'ol'],
                description='/a/-mutation: /u/ is lowered to /o/ when a non-high vowel follows in the next syllable')


    # Long vowels are shortened in unstressed syllables
    word.sub(fr'(?<!ˈ)([{vowels}]+̃?)ː(?!̯)', r'\1', description='Long vowels are shortened in unstressed syllables')

    # /ɔːu̯/ > /ɔː/
    word.sub('ɔː?u̯', 'ɔː', description='/ɔ(ː)u̯/ > /ɔː/')
    
    # /ɛː/ > /aː/
    word.sub('ɛː', 'ɑː')
    

    return word

def toWestGermanic(word, pos='', regions=[], **kwargs):
    word.set_stage('West Germanic')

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
    else:
        word.sub(fr'([{vowels}|̩].*)i?(z|(?<=[ptkfɸθ])s)$', r'\1', description='Loss of word final /-(i)z/ suffix')
    # Loss of /-ɑ/ and /-ɑ̃/ suffixes
    word.sub(f'ɑ̃?$', '', description='Loss of /-ɑ/ and /-ɑ̃/ suffixes')
    # /ɔ̃/ suffix > /ɑ/
    word.sub(f'((?<=w)j)?ɔ̃$', 'ɑː', description='/(j)ɔ̃, ɔ/ suffix > /ɑː/', uncertain=True)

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

    # /hr, hl, hn/ > voiceless /r̥, l̥, n̥/
    word.sub(r'h([rln])', r'\1̥', description='/hr, hl, hn/ > voiceless /r̥, l̥, n̥/')
    # Then merged with voiced sonorants except in the North Sea Germanic languages
    if not word.in_region('North Sea'):
        word.sub(r'([rln])̥', r'\1', description='Voiceless sonorants /r̥, l̥, n̥/ merged with voiced equivalents')

    # /z/ > /r/
    word.sub('z', 'r')

    # West Germanic gemination: consonants (but not /r/) after a short vowel and before /j/ are geminated
    word.sub(rf'(?<={[vowels]})([^{vowels}jrː̯̃])j', r'\1\1j', description='West Germanic gemination before /j/')
    
    # West Germanic gemination: inconsistently before /l/ (e.g. EN apple, NL appel, DE Apfel - all require double /p/)
    word.sub(rf'(?<={[vowels]})([pb])l', r'\1\1l', description='West Germanic gemination before /l/')

    # /ij/ > /iː/
    word.multisub(
        patterns=[rf'(?<!ˈ)ij(?=ˈ?[{vowels}])', 'ij'], 
        repls=['j', 'iː'],
        description='/ij/ > /iː~j/'
    )
    
    # Intertonic short non-high vowels lost
    word.sub(rf'([{vowels}].*[^ˈ])([aɑæɐəɛeoɔœø])([^̯ː].*[{vowels}])', r'\1\3', description='Intertonic short non-high vowels lost')
    
    # Postvocalic /s/ is voiced to /z/
    word.sub(rf'([{vowels}][ː̃]*)s(?![ptkfsxh])', r'\1z', description='Postvocalic /s/ is voiced to /z/')
    word.set_rule(patterns=['z$'], repls=['z̥'], id='/z/ final devoicing', description='/z/ surfaces as /z̥/ word-finally')
    
    return word

ProtoWestGermanic = Lect(
    name = 'Proto-West Germanic',
    innovations = [toNorthwestGermanic, toWestGermanic]
)