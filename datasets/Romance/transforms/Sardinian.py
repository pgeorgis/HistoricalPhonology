from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.regions import (NorthSardinia, Nuoro,
                                                 Sardinia, SouthSardinia)
from histphon.constants import CONSONANTS, INFINITIVE_TAG, VERB_TAG, VOWELS
from histphon.reconstruction import Dialect, Lect, Reflex


def toSardinian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Sardinian')

    # /ŋ/ assimilates in place to adjacent consonants
    word.multisub(
        patterns=['ŋ(?=[ʦʣʧʤʃʒʎ]|.ʲ)', 'ŋ(?=[tdszrl])', 'ŋ(?=[pbfv])'],
        repls=['ɲ', 'n', 'm'],
        description='/ŋ/ assimilates in place to adjacent consonants'
        )

    # Campidanese dialect only
    if word.in_region(SouthSardinia):
        word.sub('(?<=[kɡ])l', 'ʎ', description='Campidanese: /kl, ɡl/ > /kʎ, ɡʎ/')

    # /ɪ, ʊ/ > /i, u/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['i', 'u'],
        description='/ɪ, ʊ/ > /i, u/'
    )
    # Metaphony
    # /e, o/ > /ɛ, ɔ/ unless next syllable contains /i, u/
    # /ɛ, ɔ/ > /e, o/ if next syllable contains /a, ɛ, ɔ/
    word.set_rule(
        patterns=[
            fr'e(?![^{VOWELS}]*[iu])',
            fr'o(?![^{VOWELS}]*[iu])',
            fr'ɛ(?=[^{VOWELS}]*[iu])',
            fr'ɔ(?=[^{VOWELS}]*[iu])',
        ],
        repls=[
            'ɛ',
            'ɔ',
            'e',
            'o',
        ],
        id='Sardinian metaphony',
        immediate=True,
        description='Sardinian metaphony'
    )

    # /au̯/ > /o/ before /r/, > /a/ elsewhere
    word.multisub(
        patterns=['au̯r', 'au̯'],
        repls=['or', 'a'],
        description='/au̯/ > /o/ before /r/, > /a/ elsewhere'
    )

    # Final vowel shortens in /V_i r V_i/ sequences, stress shifts backward
    word.multisub(
        patterns=[r'([aeiou])([^aeiou]*)ˈ([ei])r\3', r'([^aeiou]+)ˈ([ei])r\2([^aeiou]*)'],
        repls=[r'ˈ\1\2\3r\3̆', r'\1ˈ\2r\3'],
        description='Final vowel shortens or is deleted in /V_i r V_i/ sequences, stress shifts backward'
    )

    # /β~v/ > /b/
    word.sub('[βv]', 'b', description='Betacism: /β~v/ merged with /b/')

    # Logudorese: /kʷ, ɡʷ/ > /b/
    if not word.in_region(SouthSardinia):
        word.multisub(
            patterns=['(?<=[aeiou])[kɡ]ʷ', '^[kɡ]ʷ', 'ŋ[kɡ]ʷ'],
            repls=['bb', 'b', 'mb'],
            description='Logudorese: Labialized /kʷ, ɡʷ/ > /b(b)/'
        )
    else: # Campidanese: /kʷ, ɡʷ/ > /kw, ɡw/
        word.sub(r'([kɡ])ʷ', r'\1w', description='Campidanese: /kʷ, ɡʷ/ > /kw, ɡw/')

    # Logudorese: Initial /ɡV/ > /b/
    if not word.in_region(Nuoro, SouthSardinia):
        word.sub(fr"^ɡ(?![{CONSONANTS}])", "b", description="Initial /ɡ/ > /b/")

    # /kj, ɡj, dʲ/ > / /ʦ, ʣ/
    word.multisub(
        patterns=['k+j', 'ɡj'],
        repls=['ʦ', 'ʣ'],
        description='Palatal assibilation: /kj, ɡj/ > / /ʦ, ʣ/'
    )

    # /ss/ > /ʃʃ/
    word.sub('ss', 'ʃʃ')

    # Metathesis of /r/: /C(r)VCrV/ > /CrVCV/
    if word.in_region(SouthSardinia):
        word.sub(r'([ptkf])(r?)(ˈ?)([aeiou])([ptk])r(ˈ?)([aeiou])', r'\1r\3\4\5\6\7', description='Metathesis of /r/: /C(r)VCrV/ > /CrVCV/')

    # Cl > Cr
    # Cʎ > Cj
    # word.sub('(?<=[pf])l', 'r', description='Cl > Cr')
    # word.sub('(?<=[kɡ])[ʎl]', 'j', description='Cʎ > Cj')
    word.sub('(?<=[kɡpf])l', 'r', description='Cl > Cr')
    word.sub('(?<=[kpɡpf])ʎ', 'j', description='Cʎ > Cj')
    word.sub('ɡj', 'ɡ')

    # Single stops undergo lenition intervocalically
    # Logudorese and Campidanese: both voiced and voiceless stops undergo lenition
    # Nuorese: only voiced stops
    if not word.in_region(Nuoro):
        word.multisub(
            patterns=[
                fr'(?<=[{VOWELS}])p(?=[ˈ{VOWELS}j])',
                fr'(?<=[{VOWELS}])t(?=[ˈ{VOWELS}j])',
                fr'(?<=[{VOWELS}])k(?=[ˈ{VOWELS}j])'],
            repls=['b', 'd', 'ɡ'],
            description='Intervocalic lenition of voiceless stops /p, t, k/ > /b, d, ɡ/'
        )
    # Campidanese only: palatalization of velars before front vowels
    if word.in_region(SouthSardinia):
        word.multisub(
            patterns=['sk(?=ˈ?[ieɛ])', 'k(?=ˈ?[ieɛ])', 'ɡ(?=j?ˈ?[ieɛ])'],
            repls=['ʃʃ', 'ʧ', 'ʒ'],
            description='Campidanese: palatalization and lenition of velars before front vowels /k, ɡ, sk/ > /kʲ, ɡʲ, sʲkʲ/ > /ʧ, ʒ, ʃʃ/'
        )

    word.multisub(
        patterns=[
            fr'(?<=[{VOWELS}])b(?=[ˈ{VOWELS}j])',
            fr'(?<=[{VOWELS}])d(?=[ˈ{VOWELS}j])',
            fr'(?<=[{VOWELS}])ɡ(?=[ˈ{VOWELS}j])'],
        repls=['β', 'ð', 'ɣ'],
        description='Intervocalic lenition of voiced stops /b, d, ɡ/ > /β, ð, ɣ/'
    )

    # /iɣi/ > /iji/ > /i/
    word.sub(r'([i])ɣ(ˈ?)\1', r'\2\1', description='/iɣi/ > /iji/ > /i/')

    # Campidanese: Final unstressed /e, o/ reduce to /i, u/
    if word.in_region(SouthSardinia):
        word.end_rule('Sardinian metaphony')
        word.multisub(
            patterns=[r'(?<!ˈ)[ɛe]$', r'(?<!ˈ)[ɔo]$'],
            repls=['i', 'u'],
            description='Campidanese: Final unstressed /e~ɛ, o~ɔ/ reduce to /i, u/'
        )

    if not word.in_region(Nuoro):
        # /iβe, iβa/ > /ie, ia/
        word.multisub(
            patterns=[r'iβ(ˈ?[eɛa])', r'(?<!ˈ)i([eɛa])'],
            repls=[r'i\1', r'j\1'],
            description='/β/ deletes intervocalically between /i/ and /e/ or /a/'
        )

    # Simplification of consonant clusters
    word.multisub(
        patterns=[r'([kl])([ts])', '[βɣ]j', r'([kɡ])([mn])', 'rn'],
        repls=[r'\2\2', 'j', r'\2\2', 'rr'],
        description='Simplification of consonant clusters'
    )

    # Word-initial epenthesis /sC/ > /isC/
    word.sub('^(?=s[ptkf])', 'i', description='Word-initial epenthesis /sC/ > /isC/')

    # /uj/ > /oj/ (?)
    word.sub('uj', 'oj')

    # /ll/ > /ɭɭ/ > /ɖɖ/
    word.sub('ll', 'ɭɭ')
    word.sub('ɭɭ', 'ɖɖ')

    # /ʎ, dʲ, tʲ/ > /ʣ, ʣ, ʦ/
    if not word.in_region(SouthSardinia):
        word.sub('ʎ+', 'ʣ')
    else:
        word.sub('ʎ+', 'ɭɭ')
    word.sub('tʲ', 'ʦ')
    word.sub('dʲ', 'ʤ')

    # Initial /j/ > /ʤ/
    word.sub('^j', 'ʤ', description='Initial /j/ > /ʤ/')

    # /ɲ/ > /nʤ/
    word.sub('ɲ', 'nʤ')
    if not word.in_region(SouthSardinia):
        word.sub('ʤ', 'ʣ')

    # Epenthesis of extra short vowel after word-final consonant
    word.sub(rf'([{VOWELS}])([^{VOWELS}̆])$', r'\1\2\1̆', description='Epenthesis of extra short vowel after word-final consonant')

    # /s/ > /z/ intervocalically
    word.sub(fr'(?<=[{VOWELS}])s(?=[ˈ{VOWELS}j])', 'z', description='/s/ > /z/ intervocalically')

    # De-gemination of voiceless consonants
    word.sub(r'([ptksʃ])\1', r'\1', description='De-gemination of voiceless consonants')

    # Single /r/ > /ɾ/
    word.sub(r'(?<!r)r(?!r)', 'ɾ', description='Single /r/ > /ɾ/')
    # /rr/ > /r/
    word.sub('rr', 'r')
    
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        # Stress shifts to first syllable in -ere verbs
        word.sub(fr'([^{VOWELS}]*)([{VOWELS}].*)ˈ([ɛe][rɾ][eɛ])$', r'\1ˈ\2\3', description='Stress shifts to first syllable in -ere verbs')
        
        # Campidanese: verbal infinitives -are > -ai, -ire > -i
        if word.in_region(SouthSardinia):
            word.sub('a[rɾ][eɛi]$', 'ai', description='Campidanese: verbal infinitives -are > -ai')
            word.sub_nsyl('i[rɾ][eɛi]$', 'i', n_syl=2, op='>', description='Campidanese: verbal infinitives -ire > -i')

    return word

Sardinian = Lect(
    name = "Sardinian",
    ancestor = ProtoRomance,
    innovations = [toSardinian],
    regions = [Sardinia]
)

Nuorese = Dialect(
    Sardinian,
    name = "Nuorese",
    regions = [Nuoro]
)

Logudorese = Dialect(
    Sardinian,
    name = "Logudorese",
    regions = [NorthSardinia]
)

Campidanese = Dialect(
    Sardinian,
    name = "Campidanese",
    regions = [SouthSardinia]
)
