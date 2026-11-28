from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldCatalan
from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import Asturias, Castile, Galicia, Iberia, Leon, Portugal, Pyrenees
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate


def IberianSecondLenition(word: Reflex) -> Reflex:
    # Iberian second lenition
    word.multisub(
        patterns=[
            rf'([{VOWELS}][ː̯]*[wjrɾl]?)b(?=[rɾljw]?ˈ?[{VOWELS}]|$)',
            rf'([{VOWELS}][ː̯]*[wjrɾ]?)d(?=[rɾjw]?ˈ?[{VOWELS}]|$)',  # not adjacent to /l/
            rf'([{VOWELS}][ː̯]*[wjrɾl]?)ɡ(?=[rɾljw]?ˈ?[{VOWELS}]|$)',
        ],
        repls=[
            r'\1β',
            r'\1ð',
            r'\1ɣ',
        ],
        description='Iberian second lenition: intervocalic /b, d, ɡ/ > /β, ð, ɣ/'
    )
    return word


def IberianRomance(word: Reflex, **kwargs) -> Reflex:

    word.set_stage('Ibero-Romance')

    # Loss of any remaining vowel length
    word.sub('ː', '', description='Loss of remaining vowel length distinctions')

    # /β/ deleted between /i/ and unstressed vowel
    word.sub(
        '(?<=[i])β(?=[aeɛioɔujw])',
        '',
        # Galician-Portuguese preserves /β/ before unstressed /a/
        exception=['ia'] if word.in_region(Galicia, Portugal) else [],
        description='/β/ deleted between /i/ and unstressed vowel'
    )

    # Intervocalic /ð/ > /j/ or deleted
    word.multisub(
        patterns=[r'([eɛ])ð(ˈ?)([eɛ])', 'jð', rf'([{VOWELS}])ð(?=ˈ?i)', fr'(?<=[eɛijw̯])ð(?=[{VOWELS}])', fr'(?<=[eɛijw̯])ð'],
        repls=[r'\2\1', 'j', r'\1j', '', 'j'],
        description='Intervocalic /ð/ > /j/ or deleted',
    )
    # Other intervocalic /ð/ > /l/
    word.sub(rf'([{VOWELS}])ð(?=[{VOWELS}])', r'\1l', description='Intervocalic /ð/ > /l/')

    #Resolution of vowels in hiatus
    word.multisub(
        patterns=[
            r'aj(ˈ?)e',
            r'ajˈi',
            'eje(?!$)',
            r'[ie]j(ˈ?)[ei]',
            r'([aeɛioɔu])\1',
            r'([ɛe])(ˈ?)([ee])',
            r'ij(?=ˈ?[aeɛioɔu])',
            '(?<!ˈ)ejo',
            r'(ˈ[ɔo])e',
        ],
        repls=[
            'ˈae',
            'aˈi',
            'e',
            r'\1ej',
            r'\1',
            r'\2\1',
            r'i',
            'jo',
            r'\1j',
        ],
        description='Resolution of vowels in hiatus'
    )

    #/rʲ/ > /jr/
    word.sub('rʲ', 'jr', description='/rʲ/ > /jr/')
    # /t/ palatalizes adjacent to /j/: /jt/ > /jtʲ/
    word.sub(rf'jt(?![{CONSONANTS}])', r'jtʲ', description='/t/ palatalizes adjacent to /j/: /jt/ > /jtʲ/')

    #Metathesis: /re/ > /er/ word-finally after non-continuants, stress also shifts
    #Stress in verbs shifts to penultimate syllable
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)ˈ(.+)(?=[eai]re$)', r'\1\2ˈ', description='Stress in verbs shifts to penultimate syllable')
        word.multisub(
            patterns=[
                r'^(.*)ˈ([aɔɛ])(.*[^aei])re$', r'^(.*)ˈ([ie])(.*[^aei])re$',
                '(?<!ˈ)ɛ', '(?<!ˈ)ɔ',
            ],
            repls=[
                r'\1\2\3ˈer', r'\1\2\3ˈ\2r',
                'e', 'o',
            ],
            description='Metathesis of /-re/ to /-Vr/ in verbal infinitives, with shift in stress'
        )

    # Intertonic /e, o/ raise to /i, u/ adjacent to liquids
    # before /l/ in coda
    # between liquid and nasal
    word.multisub(
        patterns=[
            rf'([{VOWELS}][^ˈ]*)o(?=l)',
            rf'([rl])e(?=[mnɲŋ])',
        ],
        repls=[
            r'\1u',
            r'\1i',
        ],
        description='Intertonic /e, o/ raise to /i, u/ adjacent to liquids'
    )

    #/l/ > /j~w/ in clusters (before other consonants besides /t/?)
    word.multisub(
        patterns=[r'l(?=[ptk][^r])', 'l(?=[ptk])'],
        repls=['j', 'w'],
        description='/l/ > /j~w/ in clusters'
    )


    # Word-initial /j/ deleted in unstressed syllables
    # Not in Galician-Portuguese
    if word.in_region(Castile, Asturias, Leon):
        word.sub('^j(?!ˈ)', '', description='Word-initial /j/ deleted in unstressed syllables')
    elif word.in_region(Galicia, Portugal):
        # PT <irmão> / GA <irmán> 'BROTHER' are exceptions and do lose the initial /j/
        word.add_irregularity(
            etyma=[
                "ɡɛrmˈaːnʊ̃ː", # BROTHER
            ],
            patterns=["^j"],
            repls=[""],
            description='Word-initial /j/ deleted'
        )

    # Learned borrowings from Latin
    if word.in_region(Castile, Leon, Asturias):
        word = word.loan_from(
            etyma=[
                "ɡɛɫˈaːrɛ" if not word.in_region(Castile) else "",  # <gelar> 'FREEZE'
                "ɡˈɛɫuː" if not word.in_region(Castile) else "",    # <gelo> 'ICE'
                "ɡˈɛnɛrʊ̃ː" if not word.in_region(Castile) else "",  # <genro> 'SON-IN-LAW'
                "ɡˈɛntɛ̃ː",                                          # <gente> 'PEOPLE'
                "ɡɛntˈiːɫɛ̃ː",                                       # <gentil> 'NICE'
            ],
            patterns=[
                'ɡʲ?(?=ˈ?[ɛeiɪ])',
                '(?<!ˈ)ɛ',
                'ɪ',
                'ʊ',
                rf'(ˈ[{VOWELS}][^{VOWELS}]*)e*([^{VOWELS}]*[{VOWELS}])',
            ],
            repls=[
                'ʒ',
                'e',
                'e',
                'o',
                r'\1\2',
            ],
            source=ProtoRomance,
            description='Learned borrowing from Latin'
        )

    # Word-initial /j/ > /ʤ/ before back vowels
    # Galician-Portuguese and Aragonese: word-initially everywhere
    if word.in_region(Galicia, Portugal, Pyrenees):
        word.sub('^j', 'ʤ', description='Word-initial /j/ > /ʤ/')
    else:
        word.sub('^j(?=ˈ?[aoɔuw])', 'ʤ', description='Word-initial /j/ > /ʤ/ before back vowels')

    # /j/ > /ʤ~ʣ/ after /n, r/
    # Unsure: only currently needed for <argilla> 'CLAY', which might actually be a learned borrowing from Latin 
    if word.in_region(Galicia, Portugal, Pyrenees):
        rnj_target = 'ʤ'
    else:
        rnj_target = 'ʣ'
    word.multisub(
        patterns=['(?<=[nr])j', 'ŋj'],
        repls=[rnj_target, r'n{rnj_target}'],
        description=f'/j/ > /{rnj_target}/ after /n, r/',
        uncertain=True,
    )

    # /au̯/ > /ou̯/
    if word.in_region(Pyrenees):
        word.sub('au̯', 'ou̯', description='/au̯/ > /ou̯/')
    else:
        word.sub('a(u̯|w)', 'ou̯', description='/au̯, aw/ > /ou̯/')

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([ptkbdɡ])(?!\1)([ptkbdɡ])', '[pbtd]ʦ', 'dz', 'ŋɡ(?=[^ˈaeɛioɔuwj])', 'rs', 'dl'],
        repls=[r'\2', 'ʦ', 'ʣ', 'ŋ', 's', 'l'],
        description='Simplification of consonant clusters'
    )

    #/ss/ > /ʃ/ except adjacent to a low-mid vowel
    #word.sub('(?=[^ɔɛ])ss', 'ʃ', description='/ss/ > /ʃ/ except adjacent to a low-mid vowel', uncertain=True)

    # Lenition of intervocalic /f/ > /β/
    word.sub(fr'(?<=[{VOWELS}])f(?=ˈ?[{VOWELS}])', 'β', description='Lenition of intervocalic /f/ > /β/')

    if word.in_region(Pyrenees):
        from datasets.Romance.transforms.IberoRomance.PyreneanMozarabic import NavarroAragoneseLenition
        word = NavarroAragoneseLenition(word)

    # Degeminate consonants except /n, l, ʣʲ/
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʤ', 'ʦ', 'ʦʲ', 'f', 'v', 's', 'z', 'ʎ', 'm', 'ɲ'], description='Degemination of most consonants')

    if word.in_region(Pyrenees):
        # /nʦʲ/ > /nʤ/
        word.sub('nʦʲ', 'nʤ')

        # /sʦʲ/ > /sʲ/
        word.sub('sʦʲ', 'sʲ')

    #Loss of palatalization: /ʦʲ > ʦ/ occurs earlier than /ʣʲ/ > /ʣ/
    #word.sub(r'([ʦʣ])ʲ', r'\1', description='Loss of palatalization on affricates: /ʦʲ, ʣʲ/ > /ʦ, ʣ/')
    word.sub(r'ʦʲ', r'ʦ', description='/ʦʲ/ > /ʦ/')
    #Loss of palatalization: /ʦʲ > ʦ/ occurs earlier than /ʣʲ/ > /ʣ/
    word.sub(r'ʣʲ', r'ʣ', description='/ʣʲ/ > /ʣ/')

    #Vowel raising before palatals /j, ʎ, ɲ, Cʲ/: /a, ε, ɔ, e, o/ > /ɛ (> e), e, o, i, u/
    word.sub('ˈa(?=j)', 'ˈɛ', description='/aj/ > /ɛj/')
    word.sub('ˈɛ(?=j|.ʲ)', 'ˈe', description='/ɛ/ > /e/ before /j, Cʲ/')
    word.multisub(
        patterns=[
            'ˈo(?=[jʝɲ][^a]|[mpbβvsz]j)', # apparently not if next vowel is /a/ (PT vergonha/folha vs. cunho/punho)?
            'ˈɔ(?=([mpbβvsz][jʲ])|[jʝɲ])'
        ],
        repls=[
            'ˈu',
            'ˈo'
        ],
        description='Stressed vowels raise before palatals: /a, ε, ɔ, o/ > /e, e, o, u/'
    )

    # Unstressed initial /e/ raises to /i/ before velars
    # needed for <egual> > <igual>, not sure if valid elsewhere
    word.sub('^[eɛ](?=[kɡɣx])', 'i', description='Unstressed initial /e/ raises to /i/ before velars', uncertain=True)

    # Borrowings from Old Occitan/Catalan
    # NB: unsure if borrowed into Proto-Ibero-Romance or into Old Spanish / Old Galician-Portuguese separately
    word = word.loan_from(
        etyma=[
            "wiˈaːtɪkʊ̃ː", # JOURNEY <viaticum> > Old Catalan/Occitan <viatge>
        ],
        patterns=[
            'ʤʤ',
            'ij',
        ],
        repls=[
            'ʤ',
            'i',
        ],
        source=OldCatalan,
        description='Borrowed from Old Catalan'
    )

    return word


ProtoIberianRomance = Lect(
    name = "Proto-Iberian Romance",
    ancestor = ProtoWesternRomance,
    innovations = [IberianRomance],
    regions = [Iberia]
)

