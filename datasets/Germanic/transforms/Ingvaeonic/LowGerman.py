from collections import defaultdict
import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from phonUtils.initPhoneData import nasals, liquids
from phonUtils.phonTransforms import finalDevoicing, degeminate
from histphon.constants import vowels, consonants, obstruents
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect, Dialect
from datasets.Germanic.transforms.CommonGermanic import GermanicAspiration, GermanicDevoiceMap
from datasets.Germanic.transforms.EarlyGermanic import ProtoWestGermanic
from datasets.Germanic.transforms.Ingvaeonic.NorthSeaGermanic import toIngvaeonic
from datasets.Germanic.transforms.Ingvaeonic.English import MiddleEnglish
from datasets.Germanic.transforms.regions import LowerGermany, Schleswig, Westphalia, Eastphalia, NortheastGermany, EastFrisia 


def toOldSaxon(word, **kwargs):
    word.set_stage('Old Saxon')

    # Loss of nasal vowels
    word.sub('̃', '', description='Loss of nasal vowels')

    # Unstressed long vowels shortened
    word.sub(rf'(?<![ˈ̯])([{vowels}])ː', r'\1', description='Unstressed long vowels shortened')

    # Loss of /-u/ suffix (seemingly only after coronals/dentals?)
    word.sub(rf'([{vowels}].*[tdθð])uː?$', r'\1', description='Loss of /-u/ suffix')

    # Verbs: /iɑn/ > /ɛn/
    if 'VERB' in word.pos:
        word.sub('iɑn$', 'ɛn', description='Verbs: /iɑn/ > /ɛn/')

    # Diphthongs monophthongize /ɑi̯, ɑu̯, iu̯, eu̯/ > /eː, oː, yː, eː/
    word.multisub(
        patterns=['ɑi̯', 'ɑu̯', 'iu̯|i̯uː', 'eu̯', 'øy̯'],
        repls=['eː', 'oː', 'yː', 'eː', 'øː'],
        description='/ɑi̯, ɑu̯, iu̯~i̯uː, eu̯, øy̯/ > /eː, oː, yː, eː, øː/'
    )

    # Stressed /ɔː/ > /oː/
    word.sub('ˈɔː', 'ˈoː', description='Stressed /ɔː/ > /oː/')

    # /θ/ > /d/
    word.sub('θ', 'd')

    # /β/ > /v/
    word.sub('β', 'v')

    # Final obstruent devoicing (fricatives first, later stops)
    word.set_rule(finalDevoicing,
                  phones=['v', 'z', 'ɣ'],
                  devoice_dict=GermanicDevoiceMap(),
                  id='final devoicing stage 1',
                  description='Final obstruent devoicing (first stage: fricatives)')
    return word


@loanword_source
def toMiddleLowGerman(word, **kwargs):
    word.set_stage('Middle Low German')

    # /hw/ > /w/
    word.sub('hw', 'w')

    # /w/ lost between a consonant and a rounded vowel
    word.sub(fr'([{consonants}])w+(?=ˈ?[uʊʉyʏoøɔœɒ])', r'\1', description='/w/ lost before rounded vowels')

    # /xs/ > /ss/
    word.sub('xs', 'ss')

    # Voiceless sonorants merge with voiced equivalents
    word.sub(r'(?<=[lrn])̥', '', description='Voiceless sonorants merge with voiced equivalents')

    # /sk, sʧ(i)/ > /ʃ/
    if word.in_region(Westphalia):
        # Westphalia: syllable onset > /ʃ/, /ʃk/ elsewhere
        word.sub_syl(rf'^sk', 'ʃ', syl_type='ALL', description='/sk/ > /ʃ/ in syllable onset')
        word.sub(rf'sk', 'ʃk', description='/sk/ > /ʃk/ in syllable coda')

        # Westphalia: /w/ > /v/ except as non-initial component of clusters, where it becomes /ʋ/
        word.sub_syl(rf'(?<=[{consonants}])w', 'ʋ', syl_type='ALL', description='Westphalia: /w/ > /ʋ/ within clusters')
        word.sub('w', 'v')

    # East Frisian: /sk/ remains unchanged
    # /w/ after consonants remains unchanged
    elif word.in_region(EastFrisia):
        word.sub(rf'(?<![{consonants}])w', 'v', description='/w/ > /v/')

    else:
        word.sub(rf'sk(i(ˈ?[{vowels}]|$))?', 'ʃ', description='/sk/ > /ʃ/')

        # /w/ > /v/
        word.sub('w', 'v')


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

    # Double /ɣɣ/ undergoes fortition to /ɡɡ/
    word.sub('ɣɣ', 'ɡɡ', description='Fortition: /ɣɣ/ > /ɡɡ/')

    # Postvocalic /h/ > ∅ with compensatory lengthening (when?)
    word.sub(fr'([{vowels}])ː?hə?', r'\1ː', description='Postvocalic /h/ > ∅ with compensatory lengthening')

    # Schwa deletes between two consonants
    word.sub(fr'([{consonants}])ə(?=[{consonants}])', r'\1',
             exception=[rf'[{consonants}]r$'],
             description='Schwa deletes between two consonants')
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

    if not word.in_region(Schleswig): # 'Westphalia'
        word.set_rule(finalDevoicing,
                    phones=['b', 'd', 'ɡ'],
                    devoice_dict=GermanicDevoiceMap(),
                    id='final devoicing stage 2',
                    description='Final obstruent devoicing (second stage: stops)')
    return word


def toModernLowGerman(word, **kwargs):
    word.set_stage('Modern Low German')

    if not word.in_region(Eastphalia):
        # Final /ə/ is dropped and blocks final devoicing from occurring, as if the /ə/ were still present
        # Lengthens preceding vowel
        word.end_rule('/z/ final devoicing')
        word.end_rule('final devoicing stage 1')
        if word.in_region(Westphalia):
            # Final /ə/ is dropped in nouns whose stem ends in a voiceless consonant
            if 'NOUN' in word.pos:
                word.sub(rf'([{vowels}]ː?[bdɡvðzɣ])ə$', r'\1',
                         uncertain=True,
                         description='Final /ə/ is dropped in nouns whose stem ends in a voiced consonant')
            else:
                # on non-nouns (adjectives, numerals) final /ə/ is dropped across the board (unsure)
                word.sub('ə$', '', 'Final /ə/ is dropped', uncertain=True)
        else:
            if not word.in_region(Schleswig): # Northern Low Saxon never had stage 2
                word.end_rule('final devoicing stage 2')
            word.multisub( #
                patterns=[
                    rf'([{vowels}])(.̯)?([ptkfθsxχmnŋlr]+)ə$',
                    rf'([{vowels}])(.̯)?([bdɡvðzɣ]+)ə$',
                ],
                repls=[r'\1ː\2\3', r'\1ː\2\3'],
                description='Final /ə/ is dropped with compensatory lengthening of preceding vowel'
            )

    # Short vowels in stressed open syllables become long
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯]|.̯)', r'\1ː', syl_type='OPEN', illegal_onset=['ŋ'], description='Short vowels in stressed open syllables become long')

    # Intervocalic /nd/ > /nn/
    word.sub(fr'nd(?=[{vowels}n])', 'nn')

    # Loss of gemination
    word.transform(degeminate, phones=list(consonants), description='Loss of gemination')

    # Lengthening of vowels before /r/ + dental consonant (shared with Dutch)
    word.sub(rf'([{vowels}])r([tdn])', r'\1ːr\2', description='Lengthening of vowels before /r/ + dental consonant')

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
    word.sub(r'([iyɪʏeɛøœ][̯ː]?)ɣ̊?', r'\1ç', description='/ɣ/ palatalizes to /ç/ following front vowels')

    # Northern Low Saxon: voiceless consonants following stressed vowels become voiced (as in Danish)
    if word.in_region(Schleswig):
        word.multisub(
                patterns=[
                        rf'([{vowels}]ː?([{vowels}]̯)?)p',
                        rf'([{vowels}]ː?([{vowels}]̯)?x?)t',
                        rf'([{vowels}]ː?([{vowels}]̯)?)k',
                        ],
                repls=[r'\1b', r'\1d', r'\1ɡ'],
                description='Lenition: /p, t, k/ following stressed vowels > /b, d, ɡ/'
            )

    # Westphalian
    if word.in_region(Westphalia):
        # /ɣ/ > /x/ in syllable onset
        word.sub_syl('^ɣ|ɣ̊', 'x', syl_type='ALL', description='Westphalia: /ɣ/ merged with /x/')

        # /ɑː/ > /ɔː/
        word.sub('ɑː', 'ɔː')

    # Diphthongization of long mid vowels
    elif word.in_region(EastFrisia):
        # /øː/ > /œy̯/
        word.sub('øː', 'œy̯')

    else:
        # /øː/ > /ɔʏ̯/
        word.sub('øː', 'ɔʏ̯')

    # Eastphalian
    if word.in_region(Eastphalia):
        # /oː, eː/ > /eo̯, ɛɪ̯/
        word.multisub(
            patterns=['oː', 'eː'],
            repls=['eo̯', 'ɛɪ̯'],
            description='/oː, eː/ > /eo̯, ɛɪ̯/'
        )
        # /ɑː/ > /ɒː/
        word.sub('ɑː', 'ɒː')

    else:
        # East Frisian Low Saxon: /oː, eː/ > /ɑʊ̯, æɪ̯/, but not before /r, t, d/
        if word.in_region(EastFrisia):
            patterns = ['oː(?![rdt])', 'eː(?![rdt])']
            repls = ['ɑʊ̯', 'æɪ̯']
        # /oː, eː/ > /aʊ̯, aɪ̯/
        else:
            patterns = ['oː', 'eː']
            repls = ['aʊ̯', 'aɪ̯']
        word.multisub(
            patterns=patterns,
            repls=repls,
            description=f'/oː, eː/ > /{", ".join(repls)}/'
        )

        if word.in_region(EastFrisia):
            # /ɑː/ > /ɒː/
            word.sub('ɑː', 'ɒː')
            # Final /iː/ > /eɪ̯/
            word.sub('iː$', 'eɪ̯')

        else:
            # /ɑː/ > /oː/
            word.sub('ɑː', 'oː')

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
    vowelLaxeningRepls = repls=['ɪ', 'ʏ', 'ʊ', 'ɔ', 'ɛ']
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
        patterns=['ərə?', rf'([{vowels}][ː̯]?)rə?'],
        repls=[target, rf'\1{target}'],
        description=f'Postvocalic /r/ is vocalized to /{target}/')
    
    if word.in_region(EastFrisia):
        word.sub('x', 'χ')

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
