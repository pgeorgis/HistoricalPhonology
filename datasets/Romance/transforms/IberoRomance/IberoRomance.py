from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import Iberia
from histphon.constants import VERB_TAG
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import degeminate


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


ProtoIberianRomance = Lect(
    name = "Proto-Iberian Romance",
    ancestor = ProtoWesternRomance,
    innovations = [IberianRomance],
    regions = [Iberia]
)

