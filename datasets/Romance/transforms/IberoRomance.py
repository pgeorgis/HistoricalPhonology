import os
import re
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import (Brazil, Galicia, Iberia,
                                                 Portugal, WesternIberia)
from histphon.constants import VERB_TAG, VOWELS
from histphon.reconstruction import Dialect, Lect
from phonUtils.phonTransforms import degeminate


def IberianRomance(word, **kwargs):

    word.set_stage('Ibero-Romance')

    word.sub(r'[aeɛioɔu]([jw])ˈ([eɛi])', r'ˈ\2\1', description='/VjˈV/ > /ˈVj/')

    #Intervocalic /j/ strengthens to /ʝ/
    word.sub('(?<=[aeɛioɔu])j(?=ˈ?[aeɛioɔu])', 'ʝ', description='Intervocalic /j/ strengthens to /ʝ/')

    #Intertonic /e, o/ raise to /i, u/
    word.multisub(
        patterns=[r'([aeɛioɔu].*[^ˈ])e([^̯].*[aeɛioɔu])', r'([aeɛioɔu].*[^ˈ])o([^̯].*[aeɛioɔu])'],
        repls=[r'\1i\2', r'\1u\2'],
        description='Intertonic /e, o/ raise to /i, u/'
    )

    #Western Romance /β/ > /v/ in syllable onset
    word.sub_syl('β(?!$)', 'v', syl_type='OPEN', description='Western Romance /β/ > /v/')

    #Second lenition: intervocalic /b, d, ɡ, β, ð, ɣ/ > /β, ð, ɣ, ø/
    word.multisub(
        patterns=[
            #'(?<=[aeɛioɔujw])β(?=[aeɛioɔujw])',
            '(?<=[aeɛioɔujw])ð(?=[aeɛioɔujw]|ˈ[i])',
            '(?<=[bdɡ])ð(?=ˈ?[aeɛioɔujwrl])',
            #'(?<=[aeɛioɔujw])ɣ(?=[aeɛioɔujw])',
            '(?<=[aeɛioɔujwrl])b(?=ˈ?[aeɛioɔujwrl])',
            '(?<=[aeɛioɔujwr])d(?=ˈ?[aeɛioɔujwrl])',
            '(?<=[aeɛioɔujwrl])ɡ(?=ˈ?[aeɛioɔujwrl])',
            '(?<=[aeɛioɔujw])p(?=ˈ?[aeɛioɔujwrl])',
            '(?<=[aeɛioɔujw])tʲ(?=ˈ?[aeɛioɔujwrl])',
            ],
        repls=[#'',
        '', 'j', 'β', 'ð', 'ɣ', 'b', 'dʲ'],
        description='Iberian second lenition: intervocalic /p, b, d, ɡ, β, ð, ɣ/ > /b, β, ð, ɣ, j~ø/'
    )

    #Resolution of identical vowels in hiatus
    word.sub(r'([aeɛioɔu])\1', r'\1', description='Resolution of identical vowels in hiatus')
    word.sub('ij(?=ˈ?[aeɛioɔu])', 'i', description='/ijV/ > /iV/')

    #Second palatal assibilation: /tʲ, dʲ/ > /ʦ, ʣ/
    word.multisub(
        patterns=['tʲ', 'dʲ'],
        repls=['ʦʲ', 'ʣʲ'],
        description='Second palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/'
    )

    #/l/ > /j~w/ in clusters (before other consonants besides /t/?)
    word.multisub(
        patterns=[r'l(?=[ptk][^r])', 'l(?=[ptk])'],
        repls=['j', 'w'],
        description='/l/ > /j~w/ in clusters'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #Metathesis: /rɛ/ > /ɛr/ word-finally after non-continuants, stress also shifts
    #Stress in verbs shifts to penultimate syllable
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)ˈ(.+)(?=[eai]re$)', r'\1\2ˈ', description='Stress in verbs shifts to penultimate syllable')
        word.multisub(
            patterns=[r'^(.*)ˈ([aɔ])(.*[^aei])re$', r'^(.*)ˈ([ieɛ])(.*[^aei])re$'],
            repls=[r'\1\2\3ˈer', r'\1\2\3ˈ\2r'],
            description='Metathesis of /-re/ to /-Vr/ in verbal infinitives, with shift in stress'
        )

    #/kʎ, pʎ, fʎ/ > /ʎ/
    word.sub('[kpf]ʎ', 'ʎ', description='/kʎ, pʎ, fʎ/ > /ʎ/')

    #Word-initial /j/ deleted in unstressed syllables
    word.sub('^j(?!ˈ)', '', description='Word-initial /j/ deleted in unstressed syllables')

    #Word-initial /j/ > /ʒ/ in stressed syllables (supposedly only back vowels?)
    word.sub('^j', 'ʒ', description='Word-initial /j/ > /ʒ/ in stressed syllables')

    #/j/ > /ʣ/ after /n, r/
    word.multisub(
        patterns=['(?<=[nr])j', 'ŋj'],
        repls=['ʣ', 'nʣ'],
        description='/j/ > /ʣ/ after /n, r/'
    )

    #/aw/ > /ow/
    word.sub('aw', 'ow', description='/aw/ > /ow/')

    #/e/ deletes word-finally after /j/ (others?)
    word.sub('(?<=[j])[eɛ]$', '', description='/e, ɛ/ delete word-finally after /j/')

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([ptkbdɡ])(?!\1)([ptkbdɡ])', '[pbtd]ʦ', 'dz', 'ŋɡ(?=[^ˈaeɛioɔuwj])', 'rs'],
        repls=[r'\2', 'ʦ', 'ʣ', 'ŋ', 's'],
        description='Simplification of consonant clusters'
    )

    #/ss/ > /ʃ/ except adjacent to a low-mid vowel
    #word.sub('(?=[^ɔɛ])ss', 'ʃ', description='/ss/ > /ʃ/ except adjacent to a low-mid vowel', uncertain=True)

    #Degeminate consonants except /n, l, s/
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʦʲ', 'ʣ', 'ʣʲ', 'f', 'v', 's', 'z', 'ʎ', 'm', 'ɲ'], description='Degemination of consonants except /n, l/')

    #Lenition of intervocalic /f/ > /v/ (actually /ɸ/ > /β/)
    word.sub('(?<=[aeɛioɔu])f(?=ˈ?[aeɛioɔu])', 'v', description='Lenition of intervocalic /f/ > /v/')

    #Syncope of /ð/ between two /e/'s, subsequent simplification of double vowel
    word.sub(r'([eɛ])ð(ˈ?)\1', r'\2\1', description='Syncope of /ð/ between identical vowels') #aeɛioɔu

    #/rʲ/ > /jr/
    word.sub('rʲ', 'jr', description='/rʲ/ > /jr/')

    #Simplification of double vowels in hiatus
    word.sub(r'([aeɛioɔu])ˈ?\1', r'\1', description='Simplification of double vowels in hiatus')

    #/r, l/ are reversed in adjacent syllables
    word.sub(r'r(ˈ?[aeɛioɔu][^ˈaeɛioɔul]?)l(?!l)', r'l\1r', description='/r, l/ are reversed in adjacent syllables')

    #Loss of palatalization: /ʦʲ > ʦ/ occurs earlier than /ʣʲ/ > /ʣ/
    #word.sub(r'([ʦʣ])ʲ', r'\1', description='Loss of palatalization on affricates: /ʦʲ, ʣʲ/ > /ʦ, ʣ/')
    word.sub(r'ʦʲ', r'ʦ', description='/ʦʲ/ > /ʦ/')

    #Vowel raising before palatals /j, ʎ, ɲ, Cʲ/: /a, ε, ɔ, e, o/ > /ɛ (> e), e, o, i, u/
    word.sub('ˈa(?=j)', 'ˈɛ', description='/aj/ > /ɛj/')
    word.sub('ˈɛ(?=j|.ʲ)', 'ˈe', description='/ɛ/ > /e/ before /j, Cʲ/')
    word.multisub(
        patterns=[
            'ˈo(?=[jɲ][^a]|[mpbβvsz]j)', # apparently not if next vowel is /a/ (PT vergonha/folha vs. cunho/punho)?
            'ˈɔ(?=([mpbβvsz][jʲ])|[jɲʣ])'
        ],
        repls=[
            'ˈu',
            'ˈo'
        ],
        description='Stressed vowels raise before palatals: /a, ε, ɔ, o/ > /e, e, o, u/'
    )

    #Loss of palatalization: /ʦʲ > ʦ/ occurs earlier than /ʣʲ/ > /ʣ/
    word.sub(r'ʣʲ', r'ʣ', description='/ʣʲ/ > /ʣ/')

    # Unstressed initial /e/ raises to /i/ before velars
    # needed for <egual> > <igual>, not sure if valid elsewhere
    word.sub('^[eɛ](?=[kɡɣx])', 'i', description='Unstressed initial /e/ raises to /i/ before velars', uncertain=True)

    return word


def Iberian2Spanish(word, **kwargs):
    #OLD SPANISH
    word.set_stage('Old Spanish')
    
    # Stressed /ɔ/ > /o/ before /ʎ, ɲ/
    word.sub('ˈɔ(?=[ʎɲ])', 'ˈo', description='Stressed /ɔ/ > /o/ before /ʎ, ɲ/')

    #/o/ > /u/ before nasals in closed syllables
    word.sub_syl('ˈo(?=[nɲŋ])', 'ˈu', syl_type='CLOSED', description='/o/ > /u/ before nasals in closed syllables')

    #Resolution of adjacent sibilants
    word.sub(r'([sz])([ʦʣ])', r'\2', description='Resolution of adjacent sibilants')

    #/Nʎ/ > /ɲ/
    word.sub('[nŋ]ʎ', 'ɲ', description='/Nʎ/ > /ɲ/')

    #/v/ deleted between /i/ and unstressed vowel
    word.sub('(?<=[i])v(?=[aeɛioɔujw])', '', description='/v/ deleted between /i/ and unstressed vowel')

    #/v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aeɛioɔujwrl])b'],
        repls=['b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #Nasal place assimilation
    word.multisub(
        patterns=['n(?=[pbm])', 'n(?=[kɡxŋ])'],
        repls=['m', 'ŋ'],
        description='Nasal place assimilation'
    )

    #/eo, ɛɔ/ > /jo/
    word.sub(r'(ˈ?)[eɛ][oɔ]', r'j\1o', description='/eo, ɛɔ/ > /jo/')

    #Word-initial /j/ > /ɟ͡ʝ/
    word.sub('^j', 'ʝ', description='Word-initial /j/ > /ʝ/')

    #/sʲ, zʲ/ merged with /ʃ, z̪/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'z̪'],
        description='/sʲ, zʲ/ merged with /ʃ, z̪/',
        uncertain=True
    )

    #/ss/ > /ʃ/
    #word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    #Loss of palatalization except /lʲ/: /Cʲ/ > /Cj/ or /C/
    word.multisub(
        patterns=['(?<![rl])ʲ', 'rʲ'],
        repls=['j', 'jr'],
        description='/Cʲ/ > /Cj/ except /r/'
    )

    #Post-vocalic /ʎ/ fricativizes to /ɮ/
    word.sub('(?<=[aeɛioɔu])ʎ', 'ɮ', description='Post-vocalic /ʎ/ fricativizes to /ɮ/')
    #Assibilation: /ɮ/ > /ʒ/
    word.sub('ɮ', 'ʒ', description='Assibilation: /ɮ/ > /ʒ/')

    #Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )

    #Nasal dissimilation: /NN/ > /NR/
    word.sub(r'([mnɲŋ])[mnɲŋ]', r'\1ɾ', description='Nasal dissimilation: /NN/ > /Nɾ/')
    #word.sub('ɡn', 'ɡɾ', description='Denasalization in clusters: Cn > Cɾ') #presumably after other consonants too

    #Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['m[rɾ]', 'n[rɾ]', 'ŋ[rɾ]'],
        repls=['mbɾ', 'ndɾ', 'ŋɡɾ'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    #Vowel raising before syllable-final nasal (if not preceded by a stop or affricate): /ɔ, ɛ/ > /o, e/
    word.multisub(
        patterns=[
            r'(?<![ptkbdɡʦʣˈ])ɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣ])ˈɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣˈ])ɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣ])ˈɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))'],
        repls=[r'o', r'ˈo', r'e', r'ˈe'],
        description='Vowel raising before syllable-final nasal: /ɔ, ɛ/ > /o, e/'
    )

    #Stressed /ɛ, ɔ/ > /je, we/
    word.multisub(
        patterns=['j?ˈɛ', 'w?ˈɔ'],
        repls=['jˈe', 'wˈe'],
        description='Stressed /ɛ, ɔ/ > /je, we/'
    )

    #Final /m/ > /n/
    word.sub('m$', 'n', description='Final /m/ > /n/')

    #/f/ > /h/ in prevocalic (+ /j/) position in early Old Spanish
    word.sub_nsyl('^f(?![rw])', 'h', n_syl=1, op='>', description='Initial /f/ > /h/ in polysyllabic words except before /r, w/')

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # ANGEL <angelum>
            "bˈɛlʲlʲãː", # BEAUTIFUL.FEM <bellam>
            "bˈɛlʲlʲʊ̃ː", # BEAUTIFUL.MASC <bellum>
            "fˈaɫsʊ̃ː", # FALSE <falsum>
            "fˈiːnɛ̃ː", # END <fīnem>
            "fˈiːnʊ̃ː", # FINE <fīnum>
            "fɫˈoːrɛ̃ː", # FLOWER <flōrem>
            "frˈuːktʊ̃ː", # FRUIT <frūctum>
            "jˈuːniʊ̃ː", # JUNE <iūnium>
            "mˈɛdiʊ̃ː", # MEDIUM <medium>
            "paɫˈatiʊ̃ː", # PALACE <palatium>
            "pɫˈaŋɡɛrɛ", # WEEP <plangere>
            "pɫˈuːmãː", # FEATHER <plūmam>
            "prˈɛtiʊ̃ː", # PRICE <pretium>
        ],
        patterns=['^j', 'ɡ(?=ˈ?[eiɛɪj])', 'kt', 'll', 'ʊ$', 'tʲ', 'ʲ', rf'([{VOWELS}][ː̯]*)d'],
        repls=['ʒ', 'ʒ', 't', 'ʎ', 'o', 'ʦj', 'j', r'\1ð'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Spanish'
    )

    #Syncope of word-final /e/ after intervocalic coronal continuants + /ʦ/ (but not /ʣ/ nor plosives)
    word.sub('([aeɛioɔu][ʦθðsznrlʎʝ]|[sz]̪)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals')
    #Final /-ono/ > /-on/ (unsure: needed for <don>)
    word.sub('ono$', 'on', description='Final /-ono/ > /-on/', uncertain=True)

    #Word-final /ʎ/ > /l/
    word.sub('ʎ$', 'l', description='Word-final /ʎ/ > /l/')
    #Word-final /ʝ/ > /j/
    word.sub('ʝ$', 'j', description='Word-final /ʝ/ > /j/')

    #Diphthong simplification: /ije, ij/ > /ej, i/
    word.multisub(
        patterns=[r'ij(ˈ?)e', 'ij'],
        repls=[r'\1ej', 'i'],
        description='Diphthong simplification: /ije, ij/ > /ej, i/'
    )

    #/jt/ > /tʲ/ > /ʧ/
    word.multisub(
        patterns=['(?<=[ie])jt(?!ˈ)', '(?<![ie])jt'],
        repls=['tʲ', 'tʲ'],
        description='/jt/ > /tʲ/'
    )
    word.sub('tʲ', 'ʧ', description='/tʲ/ > /ʧ/')

    #MODERN SPANISH
    word.set_stage('Modern Spanish')

    #Unstressed /ej, ɛj/ > /i/
    word.sub('(?<!ˈ)[eɛ]j(?!$|ˈ?[aeɛioɔu])', 'i', description='Unstressed /ej, ɛj/ > /i/')
    #Unstressed /aj/ > /e/
    word.sub('(?<!ˈ)aj(?!$|ˈ?[aeɛioɔu])', 'e', description='Unstressed /aj/ > /e/')

    #Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/'
    )

    #/ɲʒ/ > /nz̪/
    word.sub('[nɲ]ʒ', 'nz̪', description='/ɲʒ/ > /nz̪/')

    #/z, ʒ/ > /s, ʃ/
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/'
    )

    #Sibilant assimilation
    #word.sub(r'(ʃ|s̪?)(ʃ|s̪?)', r'\2', description='Sibilant assimilation: /S1S2/ > /S2/')

    #/s̪/ > /θ/
    word.sub('(s̪)+', 'θ', description='/s̪/ > /θ/')

    #/ʃ/ > /x/, /s/ after /e/
    word.sub(r'(^|[^e])ʃ', r'\1x', description='/ʃ/ > /x/')
    word.sub(r'([^w]ˈ)eʃ', r'\1ex', description='/ʃ/ > /x/')
    word.sub('ʃ', 's', description='/ʃ/ > /s/ elsewhere')

    if VERB_TAG in word.pos:
        #how else to access that the verb would have had /ɛ/ > /je/ in root,
        #since distinction between /ɛ/ and /e/ would have been lost already in unstressed syllables?
        # e.g. llevar, from levare, earlier conjugated forms lievo, lievas, etc. /lj/ > /ʎ/ and influences other forms; later >llevar, llevo, llevas, etc.
        if re.match('ɫˈ?ɛ(?!ɡ)', word.etymon):
            word.sub('^lj?', 'ʎ', description='/l/-initial verbs with /e-je/ root paradigm shift /lj/ > /ʎ/ in all forms')

    #/ow/ > /o/
    word.sub('ow', 'o', description='/ow/ > /o/')

    #/ejr/ > /er/
    word.sub('ejr', 'er', description='/ejr/ > /er/')

    #/je/ > /i/ before /ʎ/ (and syllable-final /s/, example?)
    word.multisub(
        patterns=['je(?=ʎ)', 'jˈe(?=ʎ)'],
        repls=['i', 'ˈi'],
        description='/je/ > /i/ before /ʎ/'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['ɛ', 'ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/f/ > /h/ > ∅
    word.sub('(?<!^)f', '', description='/f/ deleted word-medially')
    word.sub('h', '', description='/h/ > ∅')

    #/rr, r/ > /r, ɾ/
    word.multisub(
        patterns=['rr', '(?<!^)r', 'R'], #temporarily convert double /rr/ to /R/ in order to isolate single /r/
        repls=['R', 'ɾ', 'r'],
        description='/rr, r/ > /r, ɾ/'
    )

    #Word-final /i/ > /e/
    word.sub('i$', 'e', description='Word-final /i/ > /e/')

    #Vowel inversion in certain -er verbs
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

    #Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/
    word.multisub(
        patterns=['^ʝ', '(?<=[mnɲ])ʝ'],
        repls=['ɟ͡ʝ']*2,
        description='Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/'
    )

    #Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/
    word.multisub(
        patterns=['^[ʎʝ]', '(?<=[mnɲ])[ʎʝ]', 'ʎ'],
        repls=['ɟ͡ʝ', 'ɟ͡ʝ', 'ʝ'],
        description='Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/'
    )

    return word


def Iberian2GalicianPortuguese(word, **kwargs):

    word.set_stage('Galician-Portuguese')

    #Unstressed /ej, ɛj/ > /e/
    word.sub('(?<!ˈ)[eɛ]j(?!($|ˈ?[aeɛioɔu]))', 'e', description='Unstressed /ej, ɛj/ > /e/')

    #before another consonant, /jn/ > /n/, e.g. /jnt/ > /nt/
    word.sub('jn(?=[^aeɛioɔu])', 'n', description='Before another consonant, /jn/ > /n/')

    #Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/'
    )

    #Sibilant assimilation
    word.sub(r'([sz]̪?|[ʃʒ])([sz]̪?|[ʃʒ])', r'\1\1', description='Sibilant assimilation')

    #/sʲ, zʲ/ > /ʃ, ʒ/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'ʒ'],
        description='Palatal strengthening: /sʲ, zʲ/ > /ʃ, ʒ/'
    )

    #/ss/ > /ʃ/
    word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    #/ʝ/ > /ʒ/ when pretonic, else /j/
    word.multisub(
        patterns=['ʝ(?=.*ˈ)', 'ʝ'],
        repls=['ʒ', 'j'],
        description='/ʝ/ > /ʒ/ when pretonic, else /j/'
    )

    #Diphthongization before palatal obstruents (other vowels?)
    #word.sub('ɛ(?=[ʃʒ])', 'ɛj', description='Diphthongization before palatal obstruents')

    #/n, ɲ/ > /ŋ/ intervocalically and in syllable coda
    word.multisub(
        patterns=['(?<=[aeɛioɔu])[n](?=[aeɛioɔu])', '[mn]$', '[mnɲ](?!ˈ?[aeɛioɔu])'],
        repls=['ŋ', 'ŋ', 'ŋ'],
        description='/m, n/ > /ŋ/ intervocalically and in syllable coda'
    )

    #Raising of vowels before /ŋ/ plus another consonant
    # word.multisub(
    #     patterns=['ej?ŋ(?!ˈ?[aeɛioɔu]|$)'], #'oj?ŋ(?!ˈ?[aeɛioɔu]|$)'],
    #     repls=['iŋ'], #'uŋ'],
    #     description='Vowel raising before /ŋC/'
    # )

    #Nasalization of vowels before /ŋ, m/
    word.multisub(
        patterns=['a(?=[ŋɲm])', '[eɛ](?=[ŋɲm])', 'ˈi(?=[ŋɲm])', 'i(?=[ŋɲm].*ˈ)', '[oɔ](?=[ŋɲm])', 'u(?=[ŋɲm])'],
        repls=['ã', 'ẽ', 'ˈĩ', r'ĩ', 'õ', 'ũ'],
        description='Nasalization of vowels before /ŋ, m/'
    )

    #/ẽ, õ/ raise to /ĩ, ũ/ before syllable final /ŋ/ + velar
    word.multisub(
        patterns=['ẽŋ(?=[kɡ])', 'õŋ(?=[kɡ])'],
        repls=['ĩŋ', 'ũŋ'],
        description='/ẽ, õ/ raise to /ĩ, ũ/ before syllable final /ŋ/'
    )

    #/að/ > /aj/ in syllable coda
    #word.sub_syl('að$', 'aj', syl_type='CLOSED', description='/að/ > /aj/ in syllable coda')

    #Nasalization of diphthongs in closed syllables preceded by word-initial /m/
    word.sub_syl(r'^m(ˈ?[aɐeɛioɔu])j', r'm\1̃j̃', syl_type='CLOSED', g_open=False, description='Nasalization of diphthongs in closed syllables preceded by word-initial /m/')

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/
    word.multisub(
        patterns=['^[pfk]?ʎ', 'fʎ'],
        repls=['ʧ', 'ʧ'],
        description='/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/'
    )

    #/bl/ > /bɾ/
    word.sub('bl', 'br', description='Rhotacism: /l/ > /r/ after /b/')

    #/β/ strengthens to /v/ after a liquid /r, l/
    word.sub('(?<=[rl])β', 'v', '/β/ strengthens to /v/ after a liquid /r, l/ and before /r/')

    #/β/ assimilates to following /l/
    word.sub('βl', 'll', description='/β/ assimilates to following /l/')

    #/ow/ simplifies to /o/ before /b, β/
    word.sub('ow(?=[bβ])', 'ɔ', description='/ow/ simplifies to /ɔ/ before /b, β/')

    #/r/ > /ɾ/ when not geminate, word-initial or post-nasal
    word.multisub(
        patterns=['(?<=[mnɲŋ])r', '^r', '(?<!r)r(?!r)', 'rr'],
        repls=['rr', 'rr', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial or post-nasal'
    )

    #/js/ > /ʃ/ and raises preceding vowel
    word.multisub(
        patterns=['ɔjs', 'ɛjs', 'ajs', 'js'],
        repls=['oʃ', 'eʃ', 'ɛʃ', 'ʃ'],
        description='/js/ > /ʃ/ and raises preceding vowel'
    )

    #Syncope of word-final /e, o/ after intervocalic coronals
    #word.sub('(?<=[aeɛioɔu][tdðsznrl])[eɛ]$', '', 'Syncope of word-final /e/ after intervocalic coronals')
    word.sub(r'([aeɛioɔu]̃?[ŋnɾlzs]̪?)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals and /ŋ/')

    # Consonant cluster reduction: /str/ > /s/
    word.sub(r'st[rɾ]', r's', description='Consonant cluster reduction')

    return word

def GaPt2Galician(word, **kwargs):

    word.set_stage('Medieval Galician')
    word.set_stage('Modern Galician')

    #Word-final unstressed vowel reduction
    word.multisub(
        patterns=['(?<!ˈ)[ei]$', '(?<!ˈ)[ou]$', '(?<!ˈ)a$'],
        repls=['ɪ', 'ʊ', 'ɐ'],
        description='Word-final unstressed vowel reduction /e~i, o~u, a/ > /ɪ, ʊ, ɐ/'
    )

    #Nasal vowels in denasalize
    word.sub(r'([aeɛioɔu])̃', r'\1', description='Nasal vowels denasalize')

    #Nasal place assimilation
    word.multisub(
        patterns=['ŋ(?=[tdszʃʒn])', 'ŋ(?=[pbm])', 'mn'],
        repls=['n', 'm', 'nn'],
        description='Nasal place assimilation'
    )

    #/a/ > /ɑ/ before /ŋ/
    word.sub('aŋ', 'ɑŋ', description='/a/ > /ɑ/ before /ŋ/')

    #Syncope of word-final /ʊ/ after intervocalic /ŋ/
    word.sub('(?<=[aɑɐeɛiɪoɔuʊ]ŋ)ʊ$', '', description='Syncope of word-final /ʊ/ after intervocalic /ŋ/')

    #/j̃/ undergoes fortition to /ɲ/ after /i/
    word.sub('(?<=i)j̃', 'ɲ', description='/j̃/ undergoes fortition to /ɲ/ after /i/')

    #Deletion of intervocalic /l, n/
    word.sub('(?<=[aɑɐeɛiɪoɔuʊ])[ln](?=[aɑɐeɛiɪoɔuʊ])', '', description='Deletion of intervocalic /l, n/')

    #Subsequent degemination of /l, n/
    word.transform(degeminate, phones=['n', 'l'], description='Degemination of /l, n/')

    #Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
    word.multisub(
        patterns=[r'e([ʃʒ])(?!$)'],
        #r'ɛ([ʎɲ])(?!$)'],
        repls=[r'ej\1'], #, r'ej\1'],
        description='Diphthongization before /ʃ, ʒ/'
    )

    #/v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aɐɑeɛiɪoɔuʊjwrɾl])b'],
        repls=['b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #Voiced sibilants devoice, as in Spanish
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z, ʒ/ > /s, ʃ/'
    )

    #/s̪/ > /θ/
    word.sub('s̪', 'θ', description='/s̪/ > /θ/')

    return word

def GaPt2Portuguese(word, regions=[], **kwargs):
    word.set_stage('Old Portuguese')

    # Verbal infinitives /-ir/ > /-er/ if any preceded by consonant except /n/, or /Cɾ/
    if VERB_TAG in word.pos:
        word.sub(r'([^ɾ][^naeɛioɔu])ˈiɾ$', r'\1ˈeɾ', description='Verbal infinitives: /-ir/ > /-er/')

    #Word-final /ŋ/ undergoes lenition to nasal glides /w̃/ or /j̃/ after non-high vowels
    word.multisub(
            patterns=['(?<=[ao]̃)ŋ$', '(?<=[eɛ]̃)ŋ$'],
            repls=['w̃', 'j̃'],
            description='Word-final /ŋ/ undergoes lenition to nasal glides /w̃/ or /j̃/ after non-high vowels'
    )
    # Then /õw̃/ changes to /ãw̃/
    word.sub('õw̃', 'ãw̃')

    #Deletion of /ŋ/ after nasalized vowels elsewhere
    word.sub('(?<=̃)ŋ', '', description='Deletion of /ŋ/ after nasalized vowels')

    #Resolution of nasal vowels in hiatus
    word.multisub(
        patterns=[
            r"ĩ(?=[aeou])", #nasal glide /j̃/ inserted between /ĩ/ and an oral vowel, e.g. <vinho>
            #r"ũa", # /m/ inserted between /ũ/ and /a/: /ũa/ > /ũma/
            r"ˈ([aeiou])̃\1", #stressed nasal followed by identical oral vowel becomes a single nasal vowel
            r"([aeiou])ˈ\1̃", #stressed nasal following identical oral vowel becomes a single nasal vowel
            r"ã[ou]", #/ão, ãu/ > nasal diphthong /ãw̃/
            r"ã[ei]", #/ãe, ãi/ > nasal diphthong /ãj̃/
            r"õ[ei]", #/õe, õi/ > nasal diphthong /õj̃/
            r'ẽ([oa])', #nasalization lost: /ẽo, ẽa/ > /ejo, eja/
            r"([aeou])̃(ˈ?)a(?!̃)", #Ṽa > Va
            r"ũo", # /ũo/ simplifies to /ũ/
        ],
        repls=[
            r'ĩj̃',
            #r'ũma',
            r"ˈ\1̃",
            r"ˈ\1̃",
            r"ãw̃",
            r"ãj̃",
            r"õj̃",
            r'ej\1',
            r"\1\2a",
            r'ũ',
        ],
        description='Resolution of nasal vowels in hiatus'
    )

    #/ã/ > /ɐ̃/
    word.sub('ã', 'ɐ̃', description='/ã/ > /ɐ̃/')

    #/s̪, z̪/ merged with /s/
    word.multisub(
        patterns=['s̪', 'z̪(?=ˈ)', 'z̪'],
        repls=['s', 'z', 's'],
        description='/s̪, z̪/ merged with /s, z/')

    #Raising and diphthongization before /ʃ, ʒ/
    word.multisub(
        patterns=[r'ˈe(?=[ʃʒ])', r'ˈɛ(?=[ʃʒ])', r'ˈa(?=[ʃʒ])'],
        repls=['ˈej', 'ˈe', 'ˈaj'],
        description='Raising and diphthongization before /ʃ, ʒ/'
    )

    #Spirantization: /ʧ/ > /ʃ/
    word.sub('ʧ', 'ʃ', description='Spirantization: /ʧ/ > /ʃ/')

    #/r/ > /ʁ/
    word.sub('r', 'ʁ', description='/r/ > /ʁ/')

    #Deletion of intervocalic /l, n/
    word.sub('(?<=[aeɛioɔu])[ln](?=ˈ?[aeɛioɔu])', '', description='Deletion of intervocalic /l, n/')

    #Subsequent degemination of /l, n/
    word.transform(degeminate, phones=['n', 'l'], description='Degemination of /l, n/')

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "ɡˈɛɫuː", # ICE <gelū>
            "pɫˈaŋɡɛrɛ", # WEEP <plangere>
        ],
        patterns=['ɡ(?=ˈ?[eiɛɪj])', '[ʊu]$', r'ˈ(.+)ɛrɛ$', 'a[ŋn]', '(?<!ˈ)ã'],
        repls=['ʒ', 'o', r'\1ˈeɾ', 'ã', 'ɐ̃'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Portuguese'
    )

    #/ɔ/ raises to /o/ when preceding word-final /o/ in the next syllable
    #https://estudogeral.sib.uc.pt/bitstream/10316/102606/1/Directions-and-rhythms-of-linguistic-change-Vowel-alternation-and-number-inflexion-in-PortugueseEstudos-de-Linguistica-Galega.pdf
    word.sub(r'ɔ(?=[^ˈaɐeɛioɔuwj̃l]*o$)', 'o', description='/ɔ/ raises to /o/ when preceding word-final /o/ in the next syllable')

    #Final unstressed vowel reduction /a ɛ e ɔ o/ > /ɐ ɨ u/
    word.multisub(
        patterns=['(?<!ˈ)a$', '(?<!ˈ)[ɛe]$', '(?<!ˈ)[ɔou]$'],
        repls=['ɐ', 'ɨ', 'u'],
        description='Final unstressed vowel reduction'
    )

    #Unstressed /ow/ > /ɔ/
    word.sub('(?<!ˈ)ow', 'ɔ', description='Unstressed /ow/ > /ɔ/')

    #Modern Portuguese
    word.set_stage('Modern Portuguese')

    #/ʎ/ nasalized to /j̃/ after nasal vowels
    word.sub('(?<=̃)ʎ', 'j̃', description='/ʎ/ nasalized to /j̃/ after nasal vowels')

    #Resolution of identical vowels in hiatus
    word.sub(r'([aeɛioɔu]̃?)(ˈ)?\1', r'\2\1', description='Resolution of identical vowels in hiatus')

    #Resolution of other vowels in hiatus: /eo/ > /o/
    word.multisub(
        patterns=[r'(?<!ˈ)[ɨie](ˈ)?([ui])', r'[aɐ](ˈ)?([ɛe])', r'u(ˈ)?([oɔ])', r'([ɛe])([aɐ])',],
        repls=[r'\1\2', r'\1\2', r'\1\2', r'\1j\2'],
        description='Resolution of hiatus'
    )
    #word.sub(r'([aɐeɛiɨoɔu]̃?)(ˈ)?([aeɛioɔu]̃?)(?!$)', r'\2\3', description='Resolution of hiatus')

    #Diphthongization: /Vu, Vo/ > /Vw/
    word.sub('(?<=[aeɛɔ])[uo]', 'w', description='Diphthongization: /Vu, Vo/ > /Vw/')

    #/uj/ > /u/
    word.sub('uj(?!.*[ou]$)', 'u', description='/uj/ > /u/')

    #/s/ > /ʃ/ before obstruents
    word.sub('s(?=[ptk])', 'ʃ', description='/s/ > /ʃ/ before obstruents')

    #/s, z/ > /ʃ/ word-finally
    word.multisub(
        patterns=['s$', 'z$'],
        repls=['ʃ', 'ʃ'], #ʒ
        description='/s, z/ > /ʃ/ word-finally'
    )

    #/l/ darkens to /ɫ/ in syllable coda
    word.sub_syl('l$', 'ɫ', syl_type='CLOSED', description='/l/ darkens to /ɫ/ in syllable coda')

    #Diphthongs raise: /ɛj, ɔj/ > /ej, oj/
    word.multisub(
        patterns=['ɔj', 'ɛj'],
        repls=['oj', 'ej'],
        description='Diphthongs raise: /ɛj, ɔj/ > /ej, oj/'
    )

    if not word.in_region(Brazil):
        word.set_stage('European Portuguese')

        #Nasal vowels in open syllables denasalize when following syllable starts with nasal
        word.sub(r'̃(?=([mnɲŋ]|j̃)ˈ?[aɐeɛiɨoɔu])', r'', description='Nasal vowels in open syllables denasalize')
        #/j̃/ undergoes fortition to /ɲ/ after /i/
        word.sub('(?<=[iu])j̃', 'ɲ', description='/j̃/ undergoes fortition to /ɲ/ after /i, u/')

        #Unstressed vowel reduction: /a e i o/ > /ɐ ɨ u/
        word.multisub(
            patterns=['(?<!ˈ)a(?!̃)', '(?<!ˈ)e(?!̃)', '(?<!ˈ)i(?![mnɲŋl̃])', '(?<!ˈ)o(?![w̃])'],
            repls=['ɐ', 'ɨ', 'ɨ', 'u'],
            description='Unstressed vowel reduction: /a, e, i, o/ > /ɐ, ɨ, u/'
        )

        #/uˈV/ > /uˈV/
        word.sub('u(?=ˈ[aeɛioɔ])', 'w', description='Diphthongization: /uˈV/ > /wˈV/')

        #Initial /ɨ/ is fronted to /i/
        word.sub('^ɨ', 'i', description='Initial /ɨ/ is fronted to /i/')

        #Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
        word.multisub(
            patterns=[r'e(̃)?([ʎɲʃʒ])(?!$)', r'ɛ(̃)?([ʎɲ])(?!$)'],
            repls=[r'e\1j\2', r'e\1j\2'],
            description='Diphthongization before /ʎ, ɲ, ʃ, ʒ/'
        )

        #Diphthong shifts
        word.sub(r'e(̃)?j(̃)?', r'ɐ\1j\2', description='Diphthong raising: /ej, ẽj̃/ > /ɐj, ɐ̃j̃/')

    else: #Brazil
        word.set_stage('Brazilian Portuguese')

        #/ɨ/ > /i/
        word.sub('ɨ' ,'i')

        #Unstressed vowel reduction /a ɛ ɔ/ > /ɐ e o/
        word.multisub(
            patterns=[r'(ˈ.+)a', '(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
            repls=[r'\1ɐ', 'e', 'o'],
            description='Unstressed vowel reduction: /a, ɛ, ɔ/ > /ɐ, e, o/'
        )

        #Dark /ɫ/ is vocalized to /w/ in Brazil
        word.sub('ɫ', 'w', description='Dark /ɫ/ is vocalized to /w/')

        #/ɲ/ > /j̃/
        word.sub('ɲ', 'j̃')

        #Lenition of voiced stops is reversed
        word.multisub(
            patterns=['β', 'ð', 'ɣ'],
            repls=['b', 'd', 'ɡ'],
            description='Lenition of voiced stops is reversed'
        )

        #Brazilian palatalization: /t, d/ > /ʧ, ʤ/ before /i/
        word.multisub(
            patterns=['t(?=ˈ?i)', 'd(?=ˈ?i)'],
            repls=['ʧ', 'ʤ'],
            description='Palatalization: /t, d/ > /ʧ, ʤ/ before /i/'
        )

        #/ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/
        word.sub_syl('ɾ$', 'h', syl_type='CLOSED', description='Debuccalization: /ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/')
        word.multisub(
            patterns=['ʁ', 'h(?=[bvdʤzʒɡlʎmnɲŋ])'],
            repls=['h', 'ɦ'],
            description='Debuccalization: /ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/'
        )

        #Insertion of /j/ before word-final sibilants /s, z, ʃ, ʒ/ (unless preceded by a palatal or /i/)
        word.sub('(?<![jĩ])(?=[szʃʒ]$)', 'j', exception=['[ʎɲj]ˈ?[aɐeɛioɔu]̃?j[szʃʒ]$'], description='Insertion of /j/ before word-final sibilants')

    return word



ProtoIberianRomance = Lect(
    name = "Proto-Iberian Romance",
    ancestor = ProtoWesternRomance,
    innovations = [IberianRomance],
    regions = [Iberia]
)

Spanish = Lect(
    name = "Spanish",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2Spanish]
)

Asturian = Lect(
    name = "Asturian",
    ancestor = ProtoIberianRomance,
    innovations = []
)

GalicianPortuguese = Lect(
    name = "Galician-Portuguese",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2GalicianPortuguese],
    regions = [WesternIberia]
)

Galician = Lect(
    name = "Galician",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Galician],
    regions = [Galicia]
)

Portuguese = Lect(
    name = "Portuguese",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Portuguese],
    regions = [Portugal]
)

BrazilianPortuguese = Dialect(
    Portuguese,
    name = "Brazilian Portuguese",
    regions = [Brazil]
)