from datasets.Romance.transforms.EarlyRomance import (ContinentalRomance,
                                                      ProtoRomance)
from datasets.Romance.transforms.GalloRomance.GalloItalic import ProtoGalloItalic
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldOccitan
from datasets.Romance.transforms.GalloRomance.OilArpitan import EarlyOldFrench
from datasets.Romance.transforms.ItaloWesternRomance import ItaloWesternRomance
from datasets.Romance.transforms.regions import Corsica, Italy, SouthernItaly
from histphon.constants import (NOUN_TAG, NUMERAL_TAG, PLURAL_TAG, PRONOUN_TAG,
                                VERB_TAG, VOWELS)
from histphon.reconstruction import Lect, Reflex


def ItaloDalmatian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Italo-Dalmatian')

    # Plural /-s/ > /-j/
    if word.is_pos(PRONOUN_TAG, NUMERAL_TAG):
        word.sub('j?s$', 'j', description='Plural /-s/ > /-j/')
    elif word.is_pos(NOUN_TAG) and word.is_morph(PLURAL_TAG):
        # NB: disputed whether plural forms derive from Latin nominative plural:
        # -ī > -i
        # or also from accusative (like singular) with:
        # -os > -oh > -oç > -oj 
        word.sub('o?j?s$', 'i', description='Plural /-(o)s/ > /-i/')
    # Verbal endings in /-s/ shift to /-i/
    elif VERB_TAG in word.pos:
        word.sub('[aeɛiɪ]s$', 'i', description='Verbal endings in /-Vs/ shift to /-i/')

    # /β/ > /v/
    word.sub('β', 'v', description='/β/ > /v/')

    # /ŋ/ assimilates in place to adjacent consonants
    word.multisub(
        patterns=['ŋ(?=[ʦʣʧʤʃʒʎ]|.ʲ)', 'ŋ(?=[tdszrl])', 'ŋ(?=[pbfv])'],
        repls=['ɲ', 'n', 'm'],
        description='/ŋ/ assimilates in place to adjacent consonants'
        )

    # Initial /ɪ/ deletes before /sC/ sequence
    word.sub('^ɪs(?=[^ˈaeɛiɪoɔuʊ])', 's', description='Initial /ɪ/ deletes before /sC/ sequence')

    # Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # Divergence of Italo-Romance from Dalmatian Romance
    if not word.in_region(Italy):
        return word
    word.set_stage("Italo-Romance")

    # Palatalized velars /kʲ, ɡʲ/ > /c, ɟ/
    word.multisub(
        patterns=['kkʲj?', 'kʲj?', 'ɡʲj?'],
        repls=['cc', 'c', 'ɟ'],
        description='Palatalized velars /kʲ, ɡʲ/ > /c, ɟ/'
    )
    # Initial /ʝ/ > /ɟ/
    word.sub('^ʝ', 'ɟ', description='Initial /ʝ/ > /ɟ/')

    # Intervocalic and posttonic /ɟ/ > /j/ > ∅ between identical front vowels
    word.sub(r'(ˈ.*)([eɛiɪ])(ː?)ɟ\2', r'\1\2\3', description='Intervocalic and posttonic /ɟ/ > /j/ > ∅ between identical front vowels')
    # Palatal assibilation: /kʲ, skʲ/ > /ʧ, ʃʃ/
    word.multisub(
        patterns=['sc', 'cc', 'c'],
        repls=['ʃʃ', 'ʧʧ', 'ʧ'],
        description='Palatal assibilation: /kʲ, skʲ/ > /ʧ, ʃʃ/'
    )    
    if word.in_region(Corsica):
        # /dʲ/ > /ɟ/
        word.sub('dʲ', 'ɟ')
        # /tʲ/ > /ʦ/
        word.sub('tʲ', 'ʦ')
    else:
        # Italian peninsula and Sicily
        # Palatalized coronals /tʲ, dʲ/ > /ʦ, ʣ/
        word.multisub(
            patterns=['tʲ', 'dʲ'],
            repls=['ʦ', 'ʣ'],
            description='Palatalized coronals /tʲ, dʲ/ > /ʦ, ʣ/'
        )
    # Reflexes of /ɟ/ differ in Standard Italian, Corsican, and Southern Italian 
    if word.in_region(SouthernItaly):
        word.sub('ɟ', 'j')
    elif word.in_region(Corsica):
        # Corsica: /ɟ/ > /ʤ/ only before /i/ and not preceded by nasal, else preserved as /ɟ/
        word.sub(r'(?<![nɲŋ])ɟ(?=ˈ?[iɪ])', 'ʤ', description='/ɟ/ > /ʤ/ before /i/ and not preceded by nasal')
    else: # Standard Italian
        word.sub('ɟ', 'ʤ')
    word.sub('ɲʤ', 'nʤ')

    # Borrowings from Old French
    oldFrenchBorrowingPatterns = [
        "ã",
        "i̯?ˈer",
        "i̯",
        "ij",
    ]
    oldFrenchBorrowingRepls = [
        "a",
        "ˈare",
        "j",
        "j"
    ]
    if word.in_region(Corsica):
        oldFrenchBorrowingPatterns.append("ʤ")
        oldFrenchBorrowingRepls.append("ɟ")
    word = word.loan_from(
        etyma=[
            "ɡˈau̯diãː",  # JOY <joie>
            "manduːkˈaːrɛ",  # EAT <mangier>
        ],
        source=EarlyOldFrench,
        patterns = oldFrenchBorrowingPatterns,
        repls = oldFrenchBorrowingRepls,
        description="Borrowed from Early Old French"
    )
    word = word.loan_from(
        etyma=[
            "wiˈaːtɪkʊ̃ː",  # JOURNEY <viatge>
        ],
        patterns=[
            "β",
            "ij",
            "e$"
        ] + oldFrenchBorrowingPatterns,
        repls=[
            "v",
            "j",
            "ʊ",
        ] + oldFrenchBorrowingRepls,
        source=OldOccitan,
        description="Borrowed from Old Occitan"
    )
    # Borrowings from Gallo-Italic
    word = word.loan_from(
        etyma=[
            "pˈau̯pɛrɛ̃ː",  # POOR
        ],
        source=ProtoGalloItalic,
        description="Borrowed from Gallo-Italic"
    )

    # Loss of posttonic /i, ɪ, e, ɛ/ in medial syllables
    # except in verbs, e.g. IT <scrivere>
    if VERB_TAG not in word.pos:
        word.sub(
            rf'(ˈ.*[{VOWELS}][^ptkbdɡfvszr]*[ptkbdɡfvszr])[iɪeɛ](?=[ptkbdɡfvszr][{VOWELS}])',
            r'\1',
            exception=['[td][kɡ]'],
            description='Loss of post-tonic /i, ɪ, e, ɛ/ between obstruents and /r/ in medial syllables'
        )

    # Lenition in certain consonant clusters
    word.multisub(
        patterns=['pd'],
        repls=['vj'],
        description='Lenition in certain consonant clusters'
    )

    # Consonant clusters become geminates
    word.multisub(
        patterns=['[pk]t', 'ɡd', '[pk][ʦʧ]', 'ks(?=a)', 'ks(?=[oʊ])', 'mn', 'ɡn', 'ŋn'],
        repls=['tt', 'dd', 'ʧʧ', 'ʃʃ', 'ss', 'nn', 'ɲɲ', 'ɲɲ'],
        description='Consonant clusters become geminates'
    )

    # /eji, ej/ > /i, e/
    word.multisub(
        patterns=['e[jʝ][iɪ]', r'[iɪeɛ][jʝ](ˈ?)[iɪeɛ]'],
         # 'ej', 'ije', 'ijˈe', 'iji'],
        repls=['i', r'\1e'],
        # 'e', 'ˈe', 'e'],
        description='Monophthongization: /eji, ije, iji, (e)je/ > /i, e, e, e/'
    )
    
    # /kʎ, pʎ, bʎ, fʎ/ > /(k)kj, (p)pj, (b)bj, (f)fj/ (geminated when not word initial)
    word.sub(r'([pbkɡf])ʎ', r'\1j', description='/pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/')

    # Invervocalic plosives geminated before glides
    word.sub(r'([aeɛiɪoɔuʊ])([pbkɡf])([jw])(?!ˈ)', r'\1\2\2\3', description='Invervocalic plosives geminated before glides')

    # Word medial palatalized labials become affricates (rules modified from French)
    # /vʲ/ > /ʤ/
    # alternatively for pioggia: *pʎowja > pʎoja > pʎoʤa > pjoʤa > pjoʤʤa
    # word.multisub(
    #     patterns=['(?<=[aeɛioɔu])[v]ʲ'],
    #     repls=['ʤ'],
    #     description='Word medial palatalized labials become affricates: /vʲ/ > /ʤ/'
    # )

    # Word-initial /j/ > /ʤ, ʣ/ (not in Sicilian or Neapolitan, or else it is reversed later)
    if not word.in_region(SouthernItaly):
        word.sub('^j', 'ʤ', description='Word-initial /j/ > /ʤ/')
        word.sub('(?<=[aeɛiɪoɔuʊ])ʝ(?=ˈ?[aeɛiɪoɔuʊ])', 'ʣ', description='Intervocalic /ʝ/ > /ʣ/')

    # /zʲ/ > /ʒ/
    word.sub('zʲ', 'ʒ')

    # Depalatalization: /Cʲ/ > /Cj, C/
    word.multisub(
        patterns=['lʲ', 'r?ʲ'],# '(?<!r)ʲ'
        repls=['l', 'j'],
        description='Depalatalization: /Cʲ/ > /Cj, C/'
    )

    # Cluster simplification: /rj/ > /j/
    # word.sub('rj', 'j', description='Cluster simplification: /rj/ > /j/')

    # /ʎ, ɲ, ʃ, ʦ, ʣ/ always geminated intervocalically
    word.multisub(
        patterns=[
            '(?<=[aeɛiɪoɔuʊ])ʎ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ɲ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʃ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʦ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʣ(?=ˈ?[aeɛiɪoɔuʊ])',
            #'(?<=[aeɛiɪoɔuʊ])ʤ(?=ˈ?[aeɛiɪoɔuʊ])'
        ],
        repls=['ʎʎ', 'ɲɲ', 'ʃʃ', 'ʦʦ', 'ʣʣ'], # ʤʤ
        description='/ʎ, ɲ, ʃ, ʦ, ʣ/ always geminated intervocalically'
    )
    
    # Metaphony: /e/ > /i/ when stressed high vowel follows in next syllable
    word.sub(rf'e(?=[^{VOWELS}]*ˈ[iu])', 'i', description='Metaphony: /e/ > /i/ when high vowel follows in next syllable')

    return word


ProtoItaloDalmatian = Lect(
    name = "Proto-Italo-Dalmatian",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, ItaloWesternRomance, ItaloDalmatian]
)
