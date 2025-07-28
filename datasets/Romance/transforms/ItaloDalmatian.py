import os
import re
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from datasets.Romance.transforms.EarlyRomance import (ContinentalRomance,
                                                      ProtoRomance)
from datasets.Romance.transforms.GalloRomance import OldFrench
from datasets.Romance.transforms.ItaloWesternRomance import ItaloWesternRomance
from datasets.Romance.transforms.regions import (Corsica, Italy, Sardinia,
                                                 SouthernItaly)
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonTransforms import degeminate, unstressedVowelReduction


def ItaloDalmatian(word, regions=[], **kwargs):
    word.set_stage('Italo-Dalmatian')

    # /ŋ/ assimilates in place to adjacent consonants
    word.multisub(
        patterns=['ŋ(?=[ʦʣʧʤʃʒʎ]|.ʲ)', 'ŋ(?=[tdszrl])', 'ŋ(?=[pbfv])'],
        repls=['ɲ', 'n', 'm'],
        description='/ŋ/ assimilates in place to adjacent consonants'
        )

    #Verbal endings in /-s/ shift to /-i/
    if VERB_TAG in word.pos:
        word.sub('[aeɛiɪ]s$', 'i', description='Verbal endings in /-Vs/ shift to /-i/')

    #/ŋ[kɡ]/ lengthens preceding vowel
    word.multisub(
        patterns=['(?<=[aeɛiɪoɔuʊ])(?=ŋ[kɡ])', 'ɪː', 'ʊː', 'ɛː', 'ɔː'],
        repls=['ː', 'iː', 'uː', 'eː', 'oː'],
        description='/ŋk, ŋɡ/ lengthens preceding vowel'
    )

    #Initial /ɪ/ deletes before /sC/ sequence
    word.sub('^ɪs(?=[^ˈaeɛiɪoɔuʊ])', 's', description='Initial /ɪ/ deletes before /sC/ sequence')

    #Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # Italian peninsula and Sicily: Palatalized stops become affricates: /tʲ, dʲ, kʲ, ɡʲ/ > /ʦ, ʣ, ʧ, ʤ/
    # Corsica: /ɡʲ, dʲ/ > /ɟ/ instead
    if word.in_region(Corsica):
        word.sub('[ɡd]ʲ', 'ɟ', description='Corsica: /ɡʲ, dʲ/ > /ɟ/')
        word.set_rule(patterns=['[nŋ]ɟ'], repls=['ɲɟ'], description='Nasal place assimilation')
        nxt_descr = 'Assibilation of voiceless palatalized stops: /tʲ, kʲ, skʲ/ > /ʦ, ʧ, ʃ/'
    else:
        nxt_descr = 'Assibilation of palatalized stops: /tʲ, dʲ, kʲ, ɡʲ, skʲ/ > /ʦ, ʣ, ʧ, ʤ, ʃ/'
    word.multisub(
        patterns=['skʲ', 'kʲ', 'ɡʲ', '^tʲ', 'tʲ', '^dʲ', 'dʲ', r'([ʃʧʤʦʣ])j'],
        repls=['ʃ', 'ʧ', 'ʤ', 'ʧ', 'ʦ', 'ʤ', 'ʣ', r'\1\1'],
        description=nxt_descr
    )

    # Borrowings from Old French
    oldFrenchBorrowingPatterns = [
        "ã",
        "ˈer",
    ]
    oldFrenchBorrowingRepls = [
        "a",
        "ˈare",
    ]
    if word.in_region(Corsica):
        oldFrenchBorrowingPatterns.append("ʤ")
        oldFrenchBorrowingRepls.append("ɟ")
    word = word.loan_from(
        etyma=[
            "manduːkˈaːrɛ",  # EAT <mangier>
            "wiˈaːtɪkʊ̃ː",  # JOURNEY <voyage>
        ],
        source=OldFrench,
        patterns = oldFrenchBorrowingPatterns,
        repls = oldFrenchBorrowingRepls,
        description="Borrowed from Old French"
    )

    #Loss of posttonic /i, ɪ, e, ɛ/ in medial syllables
    # except in verbs, e.g. IT <scrivere>
    if VERB_TAG not in word.pos:
        word.sub(r'(ˈ.*[aeɛiɪoɔuʊ][^ptkbdɡfvszr]*[ptkbdɡfvszr])[iɪeɛ](?=[ptkbdɡfvszr][aeɛiɪoɔuʊ])', r'\1', description='Loss of post-tonic /i, ɪ, e, ɛ/ between obstruents and /r/ in medial syllables')

    #Lenition in certain consonant clusters
    word.multisub(
        patterns=['pd'],
        repls=['vj'],
        description='Lenition in certain consonant clusters'
    )

    #Consonant clusters become geminates
    word.multisub(
        patterns=['[pk]t', '[pk][ʦʧ]', 'ks(?=a)', 'ks(?=[oʊ])', 'mn', 'ɡn', 'ŋn'],
        repls=['tt', 'ʧʧ', 'ʃʃ', 'ss', 'nn', 'ɲɲ', 'ɲɲ'],
        description='Consonant clusters become geminates'
    )

    #/j/ > /ʤ/ before stressed /i/
    word.sub('jˈi', 'ʤˈi', description='Fortition: /j/ > /ʤ/ before stressed /i/')

    #/eji, ej/ > /i, e/
    word.multisub(
        patterns=['ej[iɪ]', r'[iɪeɛ]j(ˈ?)[iɪeɛ]'],
         #'ej', 'ije', 'ijˈe', 'iji'],
        repls=['i', r'\1e'],
        #'e', 'ˈe', 'e'],
        description='Monophthongization: /eji, ije, iji, (e)je/ > /i, e, e, e/'
    )

    # Divergence of Italo-Romance from Dalmatian (?)
    if not word.in_region(Italy):
        return word
    word.set_stage("Italo-Romance")
    
    #/kʎ, pʎ, bʎ, fʎ/ > /(k)kj, (p)pj, (b)bj, (f)fj/ (geminated when not word initial)
    word.sub(r'([pbkɡf])ʎ', r'\1j', description='/pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/')

    # Invervocalic plosives geminated before glides
    word.sub(r'([aeɛiɪoɔuʊ])([pbkɡf])([jw])(?!ˈ)', r'\1\2\2\3', description='Invervocalic plosives geminated before glides')

    #Word medial palatalized labials become affricates (rules modified from French)
    #/vʲ/ > /ʤ/
    # alternatively for pioggia: *pʎowja > pʎoja > pʎoʤa > pjoʤa > pjoʤʤa
    # word.multisub(
    #     patterns=['(?<=[aeɛioɔu])[v]ʲ'],
    #     repls=['ʤ'],
    #     description='Word medial palatalized labials become affricates: /vʲ/ > /ʤ/'
    # )

    #Word-initial /j/ > /ʤ, ʣ/ (not in Sicilian or Neapolitan, or else it is reversed later)
    if not word.in_region(SouthernItaly):
        word.sub('^j', 'ʤ', description='Word-initial /j/ > /ʤ/')
        word.sub('(?<=[aeɛiɪoɔuʊ])j(?=ˈ?[aeɛiɪoɔuʊ])', 'ʣ', description='Intervocalic /j/ > /ʣ/')


    #Depalatalization: /Cʲ/ > /Cj, C/
    word.multisub(
        patterns=['lʲ', 'r?ʲ'],#'(?<!r)ʲ'
        repls=['l', 'j'],
        description='Depalatalization: /Cʲ/ > /Cj, C/'
    )

    #Cluster simplification: /rj/ > /j/
    #word.sub('rj', 'j', description='Cluster simplification: /rj/ > /j/')

    #/ʎ, ɲ, ʃ, ʦ, ʣ/ always geminated intervocalically
    word.multisub(
        patterns=[
            '(?<=[aeɛiɪoɔuʊ])ʎ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ɲ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʃ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʦ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʣ(?=ˈ?[aeɛiɪoɔuʊ])'],
        repls=['ʎʎ', 'ɲɲ', 'ʃʃ', 'ʦʦ', 'ʣʣ'],
        description='/ʎ, ɲ, ʃ, ʦ, ʣ/ always geminated intervocalically'
    )
    
    # Pretonic /e/ > /i/
    word.sub('e(?=.*ˈ)', 'i', description='Pretonic /e/ > /i/')

    return word


def ItaloDalmatian2Corsican(word, regions=[], **kwargs):
    word.set_stage('Corsican')

    #/ɪ, ʊ/ > /i, u/
    # except before /r/, /ɪ/ > /e/
    word.multisub(
        patterns=['ɪ(?=r)', 'ɪ', 'ʊ'],
        repls=['e', 'i', 'u'],
        description='Vowel shift: /ɪ, ʊ/ > /i~e, u/'
    )

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    # /kkj/ > /cc/
    word.multisub(
        patterns=['kkj', 'kj'],
        repls=['cc', 'c'],
        description='/kj/ > /c/'
    )
    
    # /zj/ > /ʒ/
    word.sub('zj', 'ʒ')
    
    # Simplification of infinitive suffix
    if VERB_TAG in word.pos:
        word.sub('re$', '', description='Simplification of infinitive suffix')

    # Divergence of Sassarese + Gallurese
    if word.in_region(Sardinia):
        return word

    # Stressed /e/ lowered to /ɛ/ before /r/
    word.sub('ˈer', 'ˈɛr', description='Stressed /e/ lowered to /ɛ/ before /r/')

    # Metaphony: /ɛ, ɔ/ > /e, o/ if /i, u/ follow later in word
    word.multisub(
        patterns=['ɛ(?=.*[iu])', 'ɔ(?=.*[iu])'],
        repls=['e', 'o'],
        exception=['[eo][rnm]'],
        description='Metaphony: /ɛ, ɔ/ > /e, o/ if /i, u/ follow later in word'
    )
    # Metaphony: stressed /e, o/ > /ɛ, ɔ/ if /i, u/ NOT later in word
    word.multisub(
        patterns=['ˈe(?!.*[iu])', 'ˈo(?!.*[iu])'],
        repls=['ˈɛ', 'ˈɔ'],
        exception=['ɔl'],
        description='Metaphony: stressed /e, o/ > /ɛ, ɔ/ if /i, u/ do NOT appear later in word'
    )

    # Degemination of palatal consonants except /ʦ/
    word.transform(degeminate, phones=['ʎ', 'ɲ', 'ʃ', 'ʣ', 'c'], description='Palatal consonants de-geminate')

    return word


def SouthernCorsican(word, regions=[], **kwargs):
    word.set_stage("Southern Corsican")
    # Geminate /ll, ʎʎ/ > /ɖɖ/
    word.sub(r'(ʎʎ)|(ll)', 'ɖɖ', description='Geminate /ll, ʎʎ/ > /ɖɖ/')
    
    # /Nɟ/ > /ɲɲ/
    word.sub('[nɲŋ]ɟ', 'ɲɲ', description='/Nɟ/ > /ɲɲ/')
    
    # Final /e/ reduced to /i/
    word.sub('(?<!ˈ)e$', 'i', description='Final /e/ reduced to /i/')
    
    # /rs/ > /ss/
    word.sub('rs', 'ss')
    
    # Post-vocalic /r/ > /l/
    word.sub(rf'(?<=[{VOWELS}])r(?!r)(?=[{CONSONANTS}])', 'l', description='Post-vocalic /r/ > /l/')

    # Hiatus resolution of identical vowels
    word.set_rule(
        patterns=[rf'ˈ([{VOWELS}])\1(?!̯)'], 
        repls=[r'ˈ\1'],
        id='Hiatus resolution',
        description='Hiatus resolution'
    )

    return word

def toSassarese(word, regions=[], **kwargs):
    word.set_stage("Sassarese")

    # /ɖɖ/ > /dd/
    word.sub('ɖɖ', 'dd')
    
    # Single /ʧ/ > /ʦ/
    word.sub('(?<!ʧ)ʧ(?!ʧ)', 'ʦ')
    
    # /c/ > /ʧ/
    word.sub('c', 'ʧ')
    
    # /lt/ > /ɬt/
    word.sub('lt', 'ɬt')
    # /sk/ > /(i)x(x)/
    word.multisub(
        patterns=['^sk', 'skr', 'sk'],
        repls=['isk', 'xr', 'xx'],
        description='/sk/ > /(i)x(x)/'
    )
    
    # Partial betacism: /v/ merged with /b/ as [β] in intervocalic position
    word.sub(rf'(?<=[{VOWELS}])[vb](?=ˈ?[{VOWELS}])', 'β', description='Partial betacism: /v/ merged with /b/ as [β] in intervocalic position')
    # [β] then lost before unstressed vowels (not after /ɔ~o/ seemingly)
    word.sub('(?<![ɔo])β(?!ˈ)', '', description='[β] elided before unstressed vowels')
    
    return word

def ItaloDalmatian2StandardItalian(word, regions=[], **kwargs):
    word.set_stage('Standard Italian')

    #/ɪ, ʊ/ > /e, o/ in unstressed syllables
    #/ɪ/ > /i/ in posttonic, non-final syllables
    word.multisub(
        patterns=[r'(ˈ.+)ɪ(?=.*[aeɛiɪoɔuʊ])', 'ɪ', 'ʊ'],
        repls=[r'\1i', 'e', 'o'],
        description='Vowel shift: /ɪ, ʊ/ > /e~i, o/'
    )
    
    # /ʝ/ > /ʤ/
    word.sub('ʝ', 'ʤ')

    #Italian Lenition
    def ItalianLenition(form, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}):
        original = form[:]
        #Iterate through word and count syllables and record indices of vowels and stress
        vowels_i = []
        stressed_i = []
        for i in range(len(form)):
            ch = form[i]
            if ch in ['a', 'e', 'ɛ', 'i', 'o', 'ɔ', 'u', 'ˌ']:
                if ch == 'ˌ':
                    vowels_i.append(i-1)
                else:
                    vowels_i.append(i)
            if ch == "ˈ":
                stressed_i.append(i+1)
        try:
            stressed_i = stressed_i[0]
        except IndexError:
            vowel_i = vowels_i[0]
            stressed_i = vowel_i
            print(f'Warning: form /{form}/ has no marked stress: defaulting to first vowel: /{original[:vowel_i]}ˈ{original[vowel_i:]}/')

        for target, reflex in lenition_dict.items():
            # Lenition:
            # - between stressed and unstressed /a/: /p, t, k, b/ > /b, d, ɡ, v/
            form = re.sub(f'(?<!ˈ)a{target}(?=ˈa)', f'a{reflex}', form)
            form = re.sub(f'(?<=ˈ)a{target}(?=a)', f'a{reflex}', form)

        #- after unstressed /a/, before stressed /o/
        #    /k/
        form = re.sub('(?<!ˈ)akˈo', 'aɡˈo', form)

        #- after unstressed/a/, before stressed /e/
        #    /t/
        form = re.sub('(?<!ˈ)atˈe', 'adˈe', form)

        #- after stressed /a/, followed by /r/
        #   /t/
        form = re.sub('(?<=ˈ)atr', 'adr', form)

        #- after stressed /i, e, u/, followed by unstressed /a/
        form = re.sub(r'ˈ([iue])ka', r'ˈ\1ɡa', form)

        #- after stressed vowel (/e/, others?), followed by /r/: /ɡ/ > /j/
        form = re.sub('(?<=ˈ[aeɛioɔu])ɡ(?=r)', 'j', form)

        #Paroxytone rules only
        if len(vowels_i) >= 2:
            if vowels_i[-2] == stressed_i: #stressed vowel index equals index of penultimate vowel
                form = re.sub('ˈako', 'ˈaɡo', form)

            #Proparoxytones rules only
            # elif vowels_i[-3] == stressed_i: #stressed vowel index equals index of antepenultimate vowel


        return form

    word.transform(ItalianLenition, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}, description='Italian sporadic VC(r)V lenition')

    #Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables (not after /ʧ, ʤ/)
    word.sub_syl('(?<![ʧʤ])ˈɔ', 'wˈɔ', syl_type='OPEN', description='Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables')
    word.sub_syl('(?<![ʧʤ])ˈɛ', 'jˈɛ', syl_type='OPEN', description='Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables')

    #/au̯/ > /ɔ/
    word.sub('au̯', 'ɔ', description='/au̯/ > /ɔ/')

    #Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/
    word.multisub(
        patterns=['ˈaw', 'aw'],
        repls=['ˈɔ', 'u'],
        description='Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    #Vowel raising before palatals: /o/ > /u/
    word.multisub(
        patterns=['o(?=[jʎɲ])'],
        repls=['u'],
        description='Vowel raising before palatals: /o/ > /u/'
    )

    return word

def SouthernItalian(word, regions=[], **kwargs):
    word.set_stage('Southern Italian')

    #/au̯/ > /aw/
    word.sub('au̯', 'aw', description='/au̯/ > /aw/')

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    # /ɪ, ʊ/ > /i, u/
    word.multisub(
        patterns=['ɪ(?!$)', 'ʊ(?!$)'],
        repls=['i', 'u'],
        description='/ɪ, ʊ/ > /i, u/'
    )

    #/pj/ > /kj/
    #word.sub('pj', 'kj', description='/pj/ > /kj/')

    #Labial palatalization: /pj, bj, ʤ, mbj/ > /kj, j, j, nʤ/
    word.multisub(
        patterns=['pj', 'mbj', 'bbj', 'bj'],
        repls=['kj', 'nʤ', 'ʎʎ', 'j'],
        description='Labial palatalization: /pj, bj, bbj, mbj/ > /kj, j, ʎʎ, nʤ/'
    )

    #/ʣ/ merged with /ʦ/, except after /n/
    word.sub('(?<!n)ʣ', 'ʦ', description='/ʣ/ merged with /ʦ/, except after /n/')

    #Rhotacism/d-tapping: single intervocalic /d/ > /ɾ/
    word.sub('(?<=[aeɛiɪoɔuʊ])d(?=ˈ?[aeɛiɪoɔuʊ])', 'ɾ', description='Rhotacism: single intervocalic /d/ > /ɾ/')

    # /ulC/ > /uC/
    word.sub(rf'([ʊu])l(?=[{CONSONANTS}])', r'\1', description='/ulC/ > /uC/')
    
    # /nd / > /nn/
    word.sub('nd', 'nn')

    #/sp, sk/ > /ʃp, ʃk/ (not /st/ > /ʃt/)
    word.sub(r's(?=[pk])', 'ʃ', description='/sp, sk/ > /ʃp, ʃk/')
    
    # Certain single consonants following stressed vowel in first syllable in proparoxytones becomes geminate
    # possibly just nasals?
    word.sub_nsyl(rf'^([{CONSONANTS}]*)(ˈ[{VOWELS}])([nm])(?=[{VOWELS}])',
                  r'\1\2\3\3',
                  n_syl=3, op='>=',
                  description='Single consonant following stressed vowel in first syllable in proparoxytones becomes geminate'
    )

    return word

def SouthItalian2Neapolitan(word, regions=[], **kwargs):
    word.set_stage('Neapolitan')

    # Final /ʊ, ɪ/ > /o, e/
    word.multisub(
        patterns=['ʊ$', 'ɪ$'],
        repls=['o', 'e'],
        description='Final /ʊ, ɪ/ > /o, e/'
    )

    #Palatal strengthening: /ɡj, nʤ/ > /j, ɲɲ/
    word.multisub(
        patterns=['(?<![nŋ])ɡj', 'nʤ', 'fj'],
        repls=['j', 'ɲɲ', 'ç'],
        description='Palatal strengthening: /ɡj, nʤ, fj/ > /j, ɲɲ, ç/'
    )
    
    # /ʧ, ç/ > /ʃ/
    word.sub('[ʧç]', 'ʃ')
    
    # /z/ merged with /s/
    word.sub('z', 's', description='/z/ merged with /s/')

    #/m/ always geminated intervocalically
    word.sub('(?<=[aeɛəioɔu])m(?=ˈ?[aeɛəioɔu])', 'mm', description='/m/ always geminated intervocalically')

    #Stressed /ɔ/ > /wɔ/ in open syllables (blocked by certain surrounding consonants)
    word.multisub(
        patterns=['(?<![ʧʤʎwm])ˈɔ(?![ʎ])', '(?<![ʎwj])ˈɛ(?![rɾʎ])'],
        repls=['wˈɔ', 'jˈɛ'],
        description='Stressed /ɛ, ɔ/ > /jɛ, wɔ/'
    )
    
    # Word initial and intervocalic /b/ > /v/
    word.multisub(
        patterns=['^b(?![rwj])', rf'([{VOWELS}][̯ː̃]*)b(?=ˈ?[{VOWELS}])'],
        repls=['v', r'\1v'],
        description='Word initial and intervocalic /b/ > /v/'
    )

    #/r/ > /ɾ/ intervocalically
    word.sub('(?<=[aeɛioɔu])r(?=ˈ?[aeɛioɔu])', 'ɾ', description='/r/ > /ɾ/ intervocalically')

    #Posttonic vowels are reduced to /ə/
    # while re.search('(ˈ.+)[aeɛioɔu](?![wj])', word.form):
    #     word.sub('(ˈ.+)[aeɛioɔu](?![wj])', r'\1ə', description='Posttonic vowels are reduced to /ə/')
    #Vowel reduction:
    # 7 stressed vowels /a, e, ɛ, i, o, ɔ, u/
    # 4 unstressed non-final vowels /a, i, u, ə/
    # 3 unstressed final vowels /i, u, ə/
    #https://en.wikipedia.org/wiki/Vowel_reduction#:~:text=in%20stressed%20syllables.-,Neapolitan,in%20this%20position%20to%20three.
    word.multisub(
        patterns=['(?<=[^ˈ])a$', '(?<=[^ˈ])[eɛoɔ]'],
        repls=['ə', 'ə'],
        description='Unstressed vowel reduction'
    )

    #/kw, ɡw/ > /k, ɡ/ before /ə/ (<cinche>, <sanghe>)
    #word.sub(r'([kɡ])w(?=ˈ?[ə])', r'\1', description='/kw, ɡw/ > /k, ɡ/ before /ə/')
    word.multisub(
        patterns=['(?<!k)kw', r'(?<!a)(ŋ)?ɡw'],
        repls=['k', r'\1ɡ'],
        description='/kw, ɡw/ > /k, ɡ/'
    )

    #Metathesis of /r/: /C(r)VCrV/ > /CrVCV/ (copied from Sardinian, plus schwa)
    word.sub(r'([ptkf])(r?)(ˈ?)([aeɛəioɔu])([ptk])r(ˈ?)([aeɛəioɔu])', r'\1r\3\4\5\6\7', description='Metathesis of /r/: /C(r)VCrV/ > /CrVCV/')

    #Final /ˈVɾə/ > /ˈV/
    if VERB_TAG in word.pos:
        word.sub(r'(ˈ[aeɛəioɔu])ɾə', r'\1', description='Final /ˈVɾə/ > /ˈV/ in verbs')

    return word

def SouthItalian2Sicilian(word, regions=[], **kwargs):

    word.set_stage('Sicilian')

    #/pj, kj, ɡj, ʤ/ palatalize to /cj, ɟj, j/
    word.multisub(
        patterns=[r'kkj', 'kj', 'ɡɡj', 'ɡj', 'ŋ[ɡɟ]j', '(?<!n)ʤ', 'fj'],
        repls=['ccj', 'cj', 'ɟɟj', 'ɟj', 'ɲɲ', 'j', 'ç'],
        description='/pj, fj, kj, ɡj, ŋɡj, ʤ/ palatalize to /cj, ç, ɟj, ɲɲ, j/'
    )

    #/vj/ simplifies to /v/ (<chiova>?)
    word.sub('vj(?=a)', 'v', description='/vj/ simplifies to /v/')

    #/m/ always geminated intervocalically
    word.sub('(?<=[aeɛəioɔu])b(?=ˈ?[aeɛəioɔu])', 'v', description='/b/ > /v/ intervocalically')

    #Spirantization: /ʧ/ > /ɕ/ (but not geminate)
    word.sub('(?<![ʧ])ʧ(?!ʧ)', 'ɕ', description='Spirantization: /ʧ/ > /ɕ/')

    #/l/ > /w/ in syllable coda
    word.sub('l(?=[^ˈaeɛiɪoɔuʊ]{2,})', 'w', description='/l/ > /w/ before consonant clusters')

    #Vowel raising before palatals and sonorants: /e, o/ > /i, u/
    word.multisub(
        patterns=['e(?=[ʎɲcɟɕʃrnl])', 'o(?=[jʎɲcɟɕʃrnl])', r'([cɟç])j(ˈ)?i'],
        repls=['i', 'u', r'\1\2i'],
        description='Vowel raising before palatals and coronal sonorants: /e, o/ > /i, u/'
    )

    #/aw/ > /a/ before palatals
    word.sub('aw(?=[ʎɲcɟɕʃ])', 'a', description='/aw/ > /a/ before palatals')

    #/st, sp, sk/ > /ʃt, ʃt, ʃk/
    word.sub(r's(?=[ptk])', 'ʃ', description='/st, sp, sk/ > /ʃt, ʃt, ʃk/')

    # Prevocalic /r/ > /ɽ/
    word.sub(fr'r(?=r?ˈ?[{VOWELS}])', 'ɽ', description='Prevocalic /r/ > /ɽ/')
    # /ɽɽ/ > /ʐʐ/
    # Word-initial /ɽ/ > /ʐ/
    word.multisub(
        patterns=['rr|ɽɽ', '^r|^ɽ'],
        repls=['ʐʐ', 'ʐ'],
        description='Geminate and word-initial /r~ɽ/ > /ʐ/'
    )

    #/ll/ > /ɭɭ/ > /ɖɖ/
    word.sub('ll', 'ɭɭ')
    word.sub('ɭɭ', 'ɖɖ')
    # /ʎʎ/ > /ɟɟ/
    word.sub('ʎʎ', 'ɟɟ')
    
    # Rhotacism: /lC/ > /rC/
    word.sub(fr'l(?=[{CONSONANTS}])', 'r', description='Rhotacism: /lC/ > /rC/')

    #/(t)tr, (d)dr, str, sdr/ > /(ʈ)ʈɹ, (ɖ)ɖɽ, ʂʂɽ, ʐʐɽ/
    word.multisub(
        patterns=['tt[rɽɾ]', '(?<!s)t[rɽɾ]', 'dd[rɽɾ]', '(?<!s)[dɖ][rɽɾ]', '(?<!^)[sʃ][tʈ][rɽɾ]', '(?<!^)[sʃ][dɖ][rɽɾ]'],
        repls=['ʈʈɽ', 'ʈɽ', 'ɖɖɽ', 'ɖɽ', 'ʂʂɽ', 'ʐʐɽ'],
        description='/(t)tr, (d)dr, str, sdr/ > /(ʈ)ʈɽ, (ɖ)ɖɽ, ʂʂɽ, ʐʐɽ/'
    )

    #/n/ > /ɳ/ before retroflex /ʈ, ɖ/
    word.sub('n(?=[ʈɖ])', 'ɳ', description='/n/ > /ɳ/ before retroflex /ʈ, ɖ/')

    # /ŋɡ/ > /ŋŋ/
    word.sub('ŋɡ', 'ŋŋ', description='/ŋɡ/ > /ŋŋ/')

    # Unstressed vowel reduction
    word.multisub(
        patterns=['(?<!ˈ)[ei]', '(?<!ˈ)[ou]'],
        repls=['ɪ', 'ʊ'],
        description='Unstressed vowel reduction: /e, i, o, u/ > /ɪ, ʊ/'
    )

    return word

def toDalmatian(word, regions=[], **kwargs):
    word.set_stage("Dalmatian")
    
    # /ɪ, ʊ/ merge with /ɛ, ʊ/
    word.sub("ɪ", "ɛ", description="/ɪ/ merges with /ɛ/", uncertain=True)
    word.sub("ʊ", "o", description="/ʊ/ merges with /o/", uncertain=True)
    
    # /au̯/ reanalized as /aw/
    word.sub('au̯', 'aw')

    # /ʎ/ merged with /l/ except intervocalically
    word.sub("ʎ", "l", exception=[rf"[{VOWELS}]lˈ?[{VOWELS}]"], description="/ʎ/ merged with /l/ except intervocalically")
    
    # Stressed /ɛ/ diphthongizes to /je/ except after liquids
    word.sub("(?<![rl])ˈɛ", "jˈe", description="Stressed /ɛ/ diphthongizes to /je/")
    # Stressed /ɔ/ diphthongizes to /wa/ except before nasals
    word.sub("ˈɔ(?![mnɲŋ])", "wˈe", description="Stressed /ɔ/ diphthongizes to /we/")
    
    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')
    
    # Loss of final /e/ 
    word.sub("(?<!ˈ)e$", "", description="Loss of final /e/")
    
    # Stressed /u/ > /oj/
    word.sub("ˈu(?=[mnɲŋ])", "ˈoj", description="Stressed /u/ > /oj/ before nasals")
    # Stressed /a, ɔ/ > /u/ before nasals and /r/
    word.sub("ˈ[aɔ](?=[mnɲŋr])", "ˈu", description="Stressed /a, ɔ/ > /u/ before nasals and /r/")
    # Stressed /a/ > /wa/ before /l/ except following labials
    word.sub("(?<![bfvw])ˈa(?=l)", "wˈa", description="Stressed /a/ > /wa/ before /l/")
    # Stressed /e/ > /ej/ before /n/ in open syllables
    word.sub_syl("ˈe(?=[mnɲŋr].)", "ˈej", 
                 syl_type="OPEN", use_context=True, 
                 description="Stressed /a/ > /u/ before nasals and /r/")
    
    # Stressed /e, ɛ/ > /a/
    word.sub("ˈ[eɛ]", "ˈa", description="Stressed /e, ɛ/ > /a/")
    
    # /j/ epenthesis before stressed initial vowels
    word.sub(rf'^(?=ˈ[{VOWELS}])', 'j', description='/j/ epenthesis before stressed initial vowels')

    # Stressed /o/ diphthongizes to /aw/
    word.sub("ˈo(?!j)", "ˈaw", description="Stressed /o/ diphthongizes to /aw/")

    # Unstressed /aw/ > /o/ or /u/
    word.sub('(?<!ˈ)aw', 'o', description='Unstressed /aw/ > /u/', uncertain=True)
    
    # Stressed /i/ diphthongizes to /aj/
    word.sub("ˈi", "ˈaj", description="Stressed /i/ diphthongizes to /aj/")
    
    # /ʃ/ merges with /s/
    word.sub("ʃ", "s", description="/ʃ/ merges with /s/")
    
    # Degemination of consonants
    word.transform(degeminate, phones=list(CONSONANTS), description='Degemination of consonants')

    # Loss of final /o/ except where it causes illegal final clusters
    word.sub("(?<!ˈ)o$", "",
             exception=[rf"[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}]$",
                        rf"[^{VOWELS}mnŋlrjw][{CONSONANTS}]$"
                        ],
             description="Loss of final /o/")

    
    # /n/ > /ŋ/ word finally
    word.sub('n$', 'ŋ', description='/n/ > /ŋ/ word finally')
    
    return word

ProtoItaloDalmatian = Lect(
    name = "Proto-Italo-Dalmatian",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, ItaloWesternRomance, ItaloDalmatian]
)

Dalmatian = Lect(
    name = "Dalmatian",
    ancestor = ProtoItaloDalmatian,
    innovations = [toDalmatian]
    # not part of Italy region
)

Sicilian = Lect(
    name = "Sicilian",
    ancestor = ProtoItaloDalmatian,
    innovations = [SouthernItalian, SouthItalian2Sicilian], # TODO: could set Southern Italian as a region
    regions = [SouthernItaly]
)

Neapolitan = Lect(
    name = "Neapolitan",
    ancestor = ProtoItaloDalmatian,
    innovations = [SouthernItalian, SouthItalian2Neapolitan], # TODO: could set Southern Italian as a region
    regions = [SouthernItaly]
)

Italian = Lect(
    name = "Italian",
    ancestor = ProtoItaloDalmatian,
    innovations = [ItaloDalmatian2StandardItalian],
    regions = [Italy]
)


Corsican = Lect(
    name = "Corsican",
    ancestor = ProtoItaloDalmatian,
    innovations = [ItaloDalmatian2Corsican],
    regions = [Corsica]
)

Gallurese = Lect(
    name = "Gallurese",
    ancestor = Corsican,
    innovations = [SouthernCorsican],
    regions = [Sardinia]
)
Sassarese = Lect(
    name = "Sassarese",
    ancestor = Corsican,
    innovations = [SouthernCorsican, toSassarese],
    regions = [Sardinia]
)
