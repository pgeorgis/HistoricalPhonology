from datasets.Romance.transforms.EarlyRomance import (ContinentalRomance,
                                                      ProtoRomance)
from datasets.Romance.transforms.GalloRomance.OilArpitan import OldFrench
from datasets.Romance.transforms.ItaloWesternRomance import ItaloWesternRomance
from datasets.Romance.transforms.regions import Corsica, Italy, SouthernItaly
from histphon.constants import VERB_TAG
from histphon.reconstruction import Lect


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
        "j?ˈer",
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


ProtoItaloDalmatian = Lect(
    name = "Proto-Italo-Dalmatian",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, ItaloWesternRomance, ItaloDalmatian]
)
