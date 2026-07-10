from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldCatalan
from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import Iberia
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import degeminate


def IberianRomance(word, **kwargs):

    word.set_stage('Ibero-Romance')

    # Loss of any remaining vowel length
    word.sub('ː', '', description='Loss of remaining vowel length distinctions')

    # /β/ deleted between /i/ and unstressed vowel
    word.sub('(?<=[i])β(?=[aeɛioɔujw])', '', description='/β/ deleted between /i/ and unstressed vowel')

    # /β/ > /v/
    word.sub('β', 'v')

    # Intervocalic /ð/ > /j/ or deleted
    word.multisub(
        patterns=[r'([eɛ])ð(ˈ?)([eɛ])', 'jð', rf'([{VOWELS}])ð(?=ˈ?i)', fr'(?<=[eɛijw̯])ð(?=[{VOWELS}])', fr'(?<=[eɛijw̯])ð'],
        repls=[r'\2\1', 'j', r'\1j', '', 'j'],
        description='Intervocalic /ð/ > /j/ or deleted',
    )
    # Iberian second lenition
    word.multisub(
        patterns=[
            rf'([{VOWELS}][ː̯]*[wjrl]?)b(?=[rljw]?ˈ?[{VOWELS}])',
            rf'([{VOWELS}][ː̯]*[wjr]?)d(?=[rjw]?ˈ?[{VOWELS}])',  # not adjacent to /l/
            rf'([{VOWELS}][ː̯]*[wjrl]?)ɡ(?=[rljw]?ˈ?[{VOWELS}])',
        ],
        repls=[
            r'\1β',
            r'\1ð',
            r'\1ɣ',
        ],
        description='Iberian second lenition: intervocalic /b, d, ɡ/ > /β, ð, ɣ/'
    )

    #Resolution of vowels in hiatus
    word.multisub(
        patterns=[
            r'aj(ˈ?)e',
            r'ajˈi',
            r'[ie]j(ˈ?)[ei]',
            r'([aeɛioɔu])\1',
            r'([ɛe])(ˈ?)([ee])',
            r'ij(?=ˈ?[aeɛioɔu])',
            '(?<!ˈ)ejo',
        ],
        repls=[
            'ˈae',
            'aˈi',
            r'\1ej',
            r'\1',
            r'\2\1',
            r'i',
            'jo'
        ],
        description='Resolution of vowels in hiatus'
    )

    #/rʲ/ > /jr/
    word.sub('rʲ', 'jr', description='/rʲ/ > /jr/')
    # /t/ palatalizes adjacent to /j/: /jt/ > /jtʲ/
    word.sub(rf'jt(?![{CONSONANTS}])', r'jtʲ', description='/t/ palatalizes adjacent to /j/: /jt/ > /jtʲ/')
    # /jð/ > /ð/
    word.sub('jð', 'ð')

    #Metathesis: /re/ > /er/ word-finally after non-continuants, stress also shifts
    #Stress in verbs shifts to penultimate syllable
    if VERB_TAG in word.pos:
        word.sub(r'^(.*)ˈ(.+)(?=[eai]re$)', r'\1\2ˈ', description='Stress in verbs shifts to penultimate syllable')
        word.multisub(
            patterns=[r'^(.*)ˈ([aɔɛ])(.*[^aei])re$', r'^(.*)ˈ([ie])(.*[^aei])re$'],
            repls=[r'\1\2\3ˈer', r'\1\2\3ˈ\2r'],
            description='Metathesis of /-re/ to /-Vr/ in verbal infinitives, with shift in stress'
        )

    # Intertonic /e, o/ raise to /i, u/ adjacent to liquids
    word.multisub(
        patterns=[
            rf'(ˈ[{VOWELS}].*[rl])e(?=.*[{VOWELS}])',
            rf'(ˈ[{VOWELS}].*)e(?=[rl].*[{VOWELS}])',
            rf'([{VOWELS}].*[rl])e(?=.*ˈ[{VOWELS}])',
            rf'([{VOWELS}].*)e(?=[rl].*ˈ[{VOWELS}])',
            rf'(ˈ[{VOWELS}].*[rl])o(?=.*[{VOWELS}])',
            rf'(ˈ[{VOWELS}].*)o(?=[rl].*[{VOWELS}])',
            rf'([{VOWELS}].*[rl])o(?=.*ˈ[{VOWELS}])',
            rf'([{VOWELS}].*)o(?=[rl].*ˈ[{VOWELS}])',
        ],
        repls=[
            r'\1i', r'\1i', r'\1i', r'\1i',
            r'\1u', r'\1u', r'\1u', r'\1u',
        ],
        description='Intertonic /e, o/ raise to /i, u/ adjacent to liquids'
    )

    #/l/ > /j~w/ in clusters (before other consonants besides /t/?)
    word.multisub(
        patterns=[r'l(?=[ptk][^r])', 'l(?=[ptk])'],
        repls=['j', 'w'],
        description='/l/ > /j~w/ in clusters'
    )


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

    # /au̯/ > /ou̯/
    word.sub('a(u̯|w)', 'ou̯', description='/au̯, aw/ > /ou̯/')

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([ptkbdɡ])(?!\1)([ptkbdɡ])', '[pbtd]ʦ', 'dz', 'ŋɡ(?=[^ˈaeɛioɔuwj])', 'rs', 'dl'],
        repls=[r'\2', 'ʦ', 'ʣ', 'ŋ', 's', 'l'],
        description='Simplification of consonant clusters'
    )

    #/ss/ > /ʃ/ except adjacent to a low-mid vowel
    #word.sub('(?=[^ɔɛ])ss', 'ʃ', description='/ss/ > /ʃ/ except adjacent to a low-mid vowel', uncertain=True)

    #/kʎ, pʎ, fʎ/ > /ʎ/
    word.sub('[kpf]ʎ', 'ʎ', description='/kʎ, pʎ, fʎ/ > /ʎ/')

    # Degeminate consonants except /n, l, ʣʲ/
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʤ', 'ʦ', 'ʦʲ', 'f', 'v', 's', 'z', 'ʎ', 'm', 'ɲ'], description='Degemination of most consonants')

    #Lenition of intervocalic /f/ > /v/
    word.sub(fr'(?<=[{VOWELS}])f(?=ˈ?[{VOWELS}])', 'v', description='Lenition of intervocalic /f/ > /v/')

    #/r, l/ are reversed in adjacent syllables
    word.sub(r'r(ˈ?[aeɛioɔu][^ˈaeɛioɔul]?)l(?!l)', r'l\1r', description='/r, l/ are reversed in adjacent syllables')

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
            'ˈo(?=[jɲ][^a]|[mpbβvsz]j)', # apparently not if next vowel is /a/ (PT vergonha/folha vs. cunho/punho)?
            'ˈɔ(?=([mpbβvsz][jʲ])|[jɲ])'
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
        ],
        repls=[
            'ʤ',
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

