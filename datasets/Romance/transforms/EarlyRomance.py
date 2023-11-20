import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent)
from histphon.reconstruction import Reflex
from histphon.reconstruction import Lect

def VulgarLatin2ProtoRomance(word, pos='', **kwargs):
    word = Reflex(word, pos=pos)
    word.set_stage('Vulgar Latin/Proto-Romance')

    # Multiword expressions re-analized as single phonological word 
    word.sub('‿', '', description='Multiword expressions re-analized as single phonological word')
    
    # Aspirated stops (borrowed from Greek) merged with unaspirated equivalents (unsure of timing?)
    word.sub('ʰ', '', description='Aspirated stops (borrowed from Greek) merged with unaspirated equivalents')
    
    #Monophthongization: /ae̯, oe̯/ > /ɛː, eː/
    word.multisub(
        patterns = ['ae̯', 'oe̯'],
        repls=['ɛː', 'eː'],
        description='Monophthongization: /ae̯, oe̯/ > /ɛː, eː/'
    )

    #/uɔ/ > /ɔ/ (unsure of timing)
    word.sub(r'u(ˈ)?ɔ', r'\1ɔ', description='/uɔ/ > /ɔ/')

    #Vowel /w/ unstressed vowel sequence simplified: /VwV/ > /Vw/
    #word.sub(r'(?<=[aeɛiɪoɔuʊ])w([aeɛiɪoɔuʊ])(?![̃aeɛiɪoɔuʊ])', r'w',  description='/VwV/ > /Vw/')
    #Unstressed vowel deleted between glide and obstruent
    word.sub(r'([aeɛiɪoɔuʊ]̃?ː?[wj])([aeɛiɪoɔuʊ]̃?ː?)([pbtdkɡfvszh].+)', r'\1\3', description='Intertonic vowel deleted between glide and obstruent')

    #Glide insertion to break up hiatus
    word.multisub(
        patterns=[r'(?<=[aeɛiɪoɔuʊw])(ˈ)?iː?(?=[ˈaeɛiɪoɔuʊ][^̃ː$])', r'(?<=[aeɛiɪoɔuʊw])(ˈ)?uː?(?=[ˈaeɛiɪoɔuʊ][^$])'], 
        repls=[r'\1ij', r'\1uw'], 
        description='Glide insertion to break up word-medial hiatus'
    )

    #Pre-vocalic /w/ > /β/
    word.sub('w(?=[ˈaeɛiɪoɔuʊ])', 'β', description='Pre-vocalic /w/ > /β/')

    #/Vː/ > /V/
    word.sub(r'([aeɛiouy]̃?)ː', r'\1', description='Loss of vowel length distinctions')

    #/h/ > ø
    word.sub('h', '', description='/h/ > ø')

    #Neutralization of /ɫ, lʲ/ > /l/
    word.sub('ɫ|lʲ', 'l', description='Neutralization of /ɫ, lʲ/ > /l/')

    #Diphthongization: /[iɪe]V/ > /jV/
    word.sub('(?<!ˈ)[ɪieɛ](?=ˈ*[aeɛiɪoɔuʊ])', 'j', description='Diphthongization: /IV, EV/ > /jV/')

    #Coronal palatalization: /tj, dj, rj, nj, lj/ > /tʲ, dʲ, rʲ, ɲ, ʎ/
    word.multisub(
        patterns=['(?<=[tdr])j', 'n+j', 'l+j'],
        repls=['ʲ', 'ɲ', 'ʎ'],
        description='Coronal palatalization: /tj, dj, rj, nj, lj/ > /tʲ, dʲ, rʲ, ɲ, ʎ/'
    )

    #Dissimilation: /kʷ, ɡʷ/ > /k, ɡ/ when there is a labialized velar later in the following syllable
    word.sub('ʷ(?=.+ʷ)', '', description='Dissimilation: /kʷ, ɡʷ/ > /k, ɡ/ when there is a labialized velar in the following syllable')

    #/ʊ/ deleted between /k, ɡ, t/ (also /p, f/?) and /l, r/
    word.sub('(?<=[pbtdkɡ])ʊ(?=[lr]ˈ?[aeɛiɪoɔuʊ])', '', description='Unstressed /ʊ/ deleted between plosives and intervocalic /l, r/')
 
    #/tl/ > /kl/
    word.sub('tl', 'kl', description='/tl/ > /kl/')

    #Consonant cluster reduction
    word.sub(r'([nŋ])[kɡ]([td])', r'\1\2', description='Consonant cluster reduction')

    #Loss of final -(u/i/e)s nominative suffix
    #if word.pos != 'VERB':
    #    word.sub('(?<=[ʊɪe])s$', '', description='Loss of nominative -(u/i/e)s suffix')

    #Loss of final /-t/ suffix
    if word.pos == 'VERB':
        word.sub('t$', '', description='Loss of final /-t/ suffix in 3SG verbs')

    #Loss of vowel nasalization
    #/n/ added if followed by a fricative
    #lengthened nasal vowels then shortened
    word.multisub(
        patterns=['̃(?=[fvszh])', '̃', 'ː'],
        repls=['n', '', ''],
        description='Loss of vowel nasalization'
    )
    
    return word

def ContinentalRomance(word, **kwargs):
    word.set_stage('Continental Romance')

    #/kl, ɡl/ > /kʎ, ɡʎ/
    word.sub('(?<=[kɡ])l', 'ʎ', description='/kl, ɡl/ > /kʎ, ɡʎ/')

    #/o, u/ lower to /ɔ/ before /β/
    word.multisub(
        patterns=['[o](?=β)', '[eɪ](?=β)'], 
        repls=['ɔ', 'ɛ'], 
        description='/e, ɪ, o/ lower to /ɛ, ɔ/ before /β/'
    )

    #/β/ > /v/
    word.sub('β', 'v', description='/β/ > /v/')

    #Final /-er/ > /-re/, /-or/ > /-ro/
    word.sub(r'([eɛoɔ])r$', r'r\1', 'Metathesis of final /Er, Or/ > /rE, rO/')

    return word 

# Define lects
ProtoRomance = Lect(
    name = "Proto-Romance",
    innovations = [VulgarLatin2ProtoRomance]
)