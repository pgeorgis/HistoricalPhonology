from datasets.Romance.transforms.EarlyRomance import (ContinentalRomance,
                                                      ProtoRomance)
from datasets.Romance.transforms.regions import (Alps, Dalmatia, Francia, Gaul, Italy,
                                                 Liguria, Occitania, Pyrenees, Savoy)
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.loanwords import loanword_source
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate


def ItaloWesternRomance(word: Reflex, **kwargs):
    word.set_stage('Italo-Western Romance')

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɔ', '(?<!ˈ)ɛ'],
        repls=['o', 'e'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/y/ > /i/
    word.sub('y', 'i', description='/y/ from Greek loanwords > /i/')

    # /kj/ > /kkj/
    word.sub('(?<!k)kj', 'kkj', description='/kj/ > /kkj/')

    #Velar palatalization before front vowels: /k, ɡ, sk/ > /kʲ, ɡʲ, ʃ/
    if not word.in_region(Dalmatia):
        word.multisub(
            patterns=['k(?=ˈ?[eɛiɪj])', 'ɡ(?=ˈ?[eɛiɪj])'], #'sk(?=ˈ*[eɛiɪ])',
            repls=['kʲ', 'ɡʲ'], #'ʃ',
            description='Velar palatalization before front vowels: /k, ɡ/ > /kʲ, ɡʲ/'
        )

    #/pl, fl/ > /pʎ, fʎ/ everywhere
    word.sub('(?<=[pf])l', 'ʎ', description='/pl, fl/ > /pʎ, fʎ/')
    #In Franco-Provençal + languages of the Italy region (Gallo-Italic, Venetian, Italo-Romance, but not Rhaeto-Romance) additionally /bl/ > /bʎ/
    if word.in_region(Italy, Savoy) and not word.in_region(Alps):
        word.sub('(?<=b)l', 'ʎ', description='Italian region: /bl/ > /bʎ/')

    #Palatalization before /j/: /s, z/ > /sʲ, zʲ/
    word.sub(r'([sz])j', r'\1ʲ', description='Palatalization before /j/: /s, z/ > /sʲ, zʲ/')

    #/kʷ, ɡʷ/ > /kw, ɡw/ before back vowels and word medially before front vowels
    #/kʷ, ɡʷ/ > /k, ɡ/ word initially before front vowels
    word.sub(r'(?<=^)([kɡ])ʷ(?!ˈ?[aoɔuʊ])', r'\1', description='/kʷ, ɡʷ/ > /k, ɡ/ before word-initial front vowels')
    word.multisub(
        patterns=[r'([kɡ])ʷ', r'([kɡ])ʷ(?=ˈ?[aoɔuʊ])'],
        repls=[r'\1w', r'\1w'],
        description='/kʷ, ɡʷ/ > /kw, ɡw/ before back vowels and word medially before front vowels'
    )

    #Palatalization: /dj~dʲ/ > /ʝ/
    word.sub('(?<![nŋ])[d][jʲ]', 'ʝ', description='Palatalization: /dj~dʲ/ > /ʝ/')

    #/s, sʲ/ > /z, zʲ/ intervocalically
    word.sub('(?<=[aeɛiɪoɔuʊwj̯])s(?=ˈ?[ʲaeɛiɪoɔuʊwj])', 'z', description='/s, sʲ/ > /z, zʲ/ intervocalically')

    #/au̯/ reduces to /a/ before consonant clusters/in closed syllables
    word.sub_syl('au̯', 'a', syl_type='CLOSED', description='/au̯/ reduces to /a/ in closed syllables')

    # /u/ > /o/ before /β/
    word.sub('u(?=β)', 'o', description='/u/ > /o/ before /β/')


    return word

def WesternRomance(word: Reflex, **kwargs):
    word.set_stage('Western Romance')

    #Palatalization: /gj~ɡʲ/ > /j/
    word.sub('(?<![nŋ])[ɡ][jʲ]', 'j', description='Palatalization: /gj~ɡʲ/ > /j/')

    #/kw, ɡw/ > /k, ɡ/
    if not word.in_region(Liguria):
        word.sub(r'([kɡ])w(?!ˈ?[aoɔuʊ])', r'\1', description='/kw, ɡw/ > /k, ɡ/ before front vowels')

    #/ɪ, ʊ/ > /e, o/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['e', 'o'],
        description='Western Romance vowel shift: /ɪ, ʊ/ > /e, o/'
    )

    #/ŋ, l, s/ palatalized when preceding palatalized velar
    word.multisub(
        patterns=['ŋ(?=[kɡ]ʲ)',
        #l(?=[kɡ]ʲ)',
        #'s(?=[kɡ]ʲ)'
        ],
        repls=['ɲ',
        #'ʎ',
        #'sʲ'
        ],
        description='/ŋ, l/ palatalize to /ɲ, ʎ/ when preceding palatalized velar'
    )

    def IntertonicVowelLoss(word, vowels_to_delete, exception=None, description=None, as_rule=False):
        vowels_to_delete = '|'.join(vowels_to_delete)
        if description is None:
            description = 'Loss of intertonic vowels'
        args = {            
            "patterns": [
                rf'(ˈ[{VOWELS}].*)({vowels_to_delete})(?!̯)(?=.*[{VOWELS}])',
                rf'([{VOWELS}].*)({vowels_to_delete})(?!̯)(?=.+ˈ[{VOWELS}])',
                
                # Resolution of illegal consonant clusters
                '[bd]n',
                rf'ʝ([{CONSONANTS}])',
            ],
            "repls": [
                r'\1',
                r'\1',
                'n',
                r'j\1'
            ],
            #Except where this would create a cluster of >3 consonants or illegal sequences
            "exception": exception,
            "description": description
        }
        if as_rule:
            word.set_rule(**args, id=description)
        word.multisub(**args)

    # Palatal assibilation: /kʲ, ɡʲ/ > /ʦ~ʧ, ʣ~ʤ/
    word.multisub(
        patterns=['ɲkʲj?', 'ɲɡʲj?', 'kkʲj?', 'kʲj?'],
        repls=['ɲʧ', 'ɲʤ', 'ʦʦʲ', 'ʦʲ'],
        description='Palatal assibilation: /kʲ, nkʲ, ɲɡʲ/ > /ʦʲ, ʣʲ, ɲʧ, ɲʤ/'
    )

    # Itertonic vowel loss and lenition emerge roughly simultaneously
    # First intertonic /e/ is lost, blocked by some exceptions which then undergo lenition
    # Then other intertonic vowels (except /a/, which is lost later in Gallo-Romance) are lost,
    # including /e/ in some contexts where it was blocked pre-lenition
    # e.g. /r(e)k/, now /r(e)ɡ/, e.g. <vergogne>, <vergüenza>
    itertonic_vowel_deletion_exception = [
        r'[^ˈaeɛioɔu̯ːwjʲ]{4,}',
        r'([ʦʣ]ʲ|[ʧʤ])[^ˈaeɛioɔur]',
        r'[kɡɣ]r[mn]',
        r's[bdðɡ]',
        r'.+ʲ[^ˈaeɛioɔur]',
        r'[vβð]n',
        r'rk',
        r'[tdð]k',
        r'p[dð]',
        'wj',
        '[kɡ]wl',
    ]
    first_lenition_exception = []
    if word.in_region(Gaul, Italy, Alps):
        first_lenition_exception.extend([
            r'[wj]d',
            r'β[lj]',
            rf'([{VOWELS}])ðˈ\1',
        ])
        if word.in_region(Occitania, Alps, Italy): # Gallo-Romance except Oïl-Arpitan
            itertonic_vowel_deletion_exception.extend([
                r'ʦʲ?r',
                'rsk',
                'ʝd',
            ])
        if word.in_region(Alps):  # Rhaeto-Romance
            itertonic_vowel_deletion_exception.extend([
                'd[ʦʣ]',
            ])
    else: # Iberian Romance
        itertonic_vowel_deletion_exception.extend([
            r'rbr',
            r'[ʦʣ]ʲ?r',
            'nr',
            'rsk',
            '[ʝj][td]',
            'bð',
            # TODO this is inelegant
            'jt(?!ˈ)', # /jt/ before stressed vowel (required for <dedo> 'FINGER' in Spanish/Portuguese vs. <mitad/metade>)
        ])
        first_lenition_exception.extend([
            r'[ɣ]', # /ɡ/ does not undergo lenition in Iberian Romance to /ɣ/ until later
        ])
    IntertonicVowelLoss(
        word,
        vowels_to_delete=['e'],
        exception=itertonic_vowel_deletion_exception,
        description='Loss of intertonic /e/',
        as_rule=word.in_region(Francia, Savoy),
    )

    # First Lenition
    # post-vocalic lenition of /p, t, k, b, d, ɡ/ > /b, d, ɡ, v, ð, j/
    # /p/ undergoes lenition after /w/ but other stops do not
    # /tsʲ/ (from /k(e,i)/, /tj/) is pronounced as a single sound and voiced to /dzʲ/
    # but /ttsʲ/ (from /kk(e,i)/, /kj/) is geminate and so is not voiced
    # Consonants before /r/ are lenited, also, and /pl/ > /bl/
    # Final /t/ and /d/ when following a vowel are lenited.
    
    #Voiced stops become voiced fricatives (/β/, /ð/, /j/)
    #Voiceless stops become voiced stops (/b/, /d/, /ɡ/)
    if not word.in_region(Pyrenees): # does not occur in Aragonese
        word.multisub(
            patterns=[
                # b > β
                f'(?<=[aeɛioɔu̯])b(?=[ˈaeɛioɔuwrlj])',
                # d > ð
                f'(?<=[aeɛioɔu̯])d(?=ˈ?[aeɛioɔuwr])',
                # ɡ > ɣ
                f'(?<=[aeɛioɔu])ɡ(?=[ˈaeɛioɔuwr])',
                # p > b
                f'(?<=[aeɛioɔu̯])p(?=[ˈaeɛioɔuwrl])',
                # t > d
                f'(?<=[aeɛioɔuw])t(?=[ˈaeɛioɔuwr]|ʲˈ)',
                # k > ɡ
                f'(?<=[aeɛioɔu])k(?=[ˈaeɛioɔuwr])',
                # ʦʲ > ʣʲ
                f'(?<=[aeɛioɔu])ʦʲ(?=[ˈaeɛioɔuwr])',
            ],
            repls=[
                'β',
                'ð',
                'ɣ',
                'b',
                'd',
                'ɡ',
                'ʣʲ',
            ],
            exception=first_lenition_exception,
            description='First lenition: /p, t, k, b, d, ɡ, ʦʲ/ > /b, d, ɡ, β, ð, ɣ, ʣʲ/'
        )

    # Second palatal assibilation: /tʲ, dʲ/ > /ʦ, ʣ/
    word.multisub(
        patterns=['tʲ', 'dʲ'],
        repls=['ʦʲ', 'ʣʲ'],
        description='Second palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/'
    )

    # Intertonic vowel loss
    IntertonicVowelLoss(
        word,
        vowels_to_delete=['e', 'i', 'o', 'u'],
        exception=itertonic_vowel_deletion_exception
    )

    # /aw/ > /au̯/
    word.sub('aw', 'au̯')

    #Post-vocalic velars /k, ɡ/ palatalize to /j/ before other consonants except /r/
    word.sub('(?<=[aeɛioɔu])[kɡ](?![ˈaeɛioɔurwjk]|$)', 'j', description='Post-vocalic velars /k, ɡ/ palatalize to /j/ before other consonants')

    #/jl, jn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['jn(?!ˈ?[^aeɛioɔu])', 'j[lʎ]'],
        repls=['ɲ', 'ʎ'],
        description='Palatalization: /jl, jn/ > /ʎ, ɲ/'
    )

    if word.in_region(Gaul):
        # Loss of intertonic /a/ in western Gallo-Romance: Oïl-Arpitan and Occitano-Romance, but not Rhaeto-Romance nor Gallo-Italic
        IntertonicVowelLoss(
            word,
            vowels_to_delete=['a'],
            exception=itertonic_vowel_deletion_exception,
            description='Loss of intertonic /a/',
        )

    #Nasal assimilation: /gn, nn, mb, bn/ > /ɲɲ, mm, nn/
    word.multisub(
        patterns=['ŋn', 'nm', 'mb(?![jʲl])', 'bn'],
        repls=['ɲ', 'mm', 'mm', 'nn'],
        description='Nasal assimilation: /gn, nn, mb, bn/ > /ɲɲ, mm, nn/'
    )

    #Additional consonant cluster simplification
    word.multisub(
        patterns=['ndɡʲ?', 'dɡʲ?'],
        repls=['nʤ', 'ʤʤ'],
        description='Simplification of consonant clusters: /dɡ/ > /ɟɟ/ > /(ʤ)ʤ/'
    )
    word.multisub(
        patterns=['nðɡʲ?', 'ðɡʲ?'],
        repls=['nʤ', 'ʤʤ'],
        description='Simplification of consonant clusters: /ðɡ/ > /jɡ/ > /(ɡ)ɡʲ/ > /(ʤ)ʤ/'
    )
    word.multisub(
        patterns=['nd[ʦʣ]ʲ?', r'[ðd][ʦʣ](ʲ)?'],
        repls=['nʣ', r'ʣʣ\1'],
        description='Simplification of consonant clusters: /dʦ, dʣ/ > /(ʣ)ʣ(ʲ)/'
    )
    word.multisub(
        patterns=[r'([pbtdkɡ])([pbtdʦʣszkɡ]ʲ?)([mn])',
                  r'([pbtdkɡ])([pbtdʦʣszkɡ]ʲ?)([pbtdʦʣszkɡ])',
                  r'([pbtdkɡ])([pbtdʦʣszkɡ]ʲ?)'],
        repls=[r'\2\3', r'\2\3', r'\2\2'],
        description='Simplification of consonant clusters: C1C2C3 > C2C3, C1C2 > C2C2',
        exception=['zʲ?zʲ?'],
    )

    # Unstressed initial /a, o/ before /sC/ becomes /e/: /asC, osC/ > /esC/
    word.sub('^[ao](?=s[^aeɛioɔuˈs])', 'e', description='Unstressed initial /a, o/ before /sC/ becomes /e/: /asC, osC/ > /esC/')

    # Sound changes that occurred everywhere except Italy (Gallo-Italic, Friulian, Venetian)
    if not word.in_region(Italy, Alps):
        #Word-initial epenthesis /sC/ > /esC/
        word.sub('^(?=s[ptkf])', 'e', description='Word-initial vowel epenthesis /sC/ > /esC/')

        #Subsequent influence of this epenthetic /e-/ prefix on words beginning with /asC/ and /osC/
        #word.sub('^[ao](?=s[^aeɛioɔuˈ])', 'e', description='Influence of epenthetic /e-/ prefix on words beginning with /asC/ and /osC/')

        # /o/ > /u/ before /ŋ/
        word.sub_syl('o(?=ŋ)', 'u', syl_type='CLOSED', description='/o/ > /u/ before /ŋ/')

        # Then /ŋ/ can assimilate in place to adjacent consonants
        word.multisub(
            patterns=['ŋ(?=[ʦʣʧʤʃʒʎɲ]|.ʲ)', 'ŋ(?=[tdszrln])', 'ŋ(?=[pbfvm])'],
            repls=['ɲ', 'n', 'm'],
            description='/ŋ/ assimilates in place to adjacent consonants'
            )

    return word

@loanword_source
def toVenetian(word: Reflex, **kwargs):
    word.set_stage('Venetian')

    # Intervocalic /ð/ > /j/ or deleted
    word.sub(rf'([{VOWELS}])ð(?=ˈ?[{VOWELS}])', r'\1', description='Intervocalic /ð/ deleted')

    #Metathesis: /rɛ/ > /ɛr/ word-finally after non-continuants, stress also shifts
    #Stress in verbs shifts to penultimate syllable
    if VERB_TAG in word.pos:
        word.multisub(
            patterns=[r'^(.*)ˈ([aɔ])(.*[^aei])re$', r'^(.*)ˈ([ieɛ])(.*[^aei])re$'],
            repls=[r'\1\2\3ˈer', r'\1\2\3ˈ\2r'],
            description='Metathesis of /-re/ to /-Vr/ in verbal infinitives, with shift in stress'
        )

    # /β/ > /v/
    word.sub('β', 'v', description='/β/ > /v/')

    # /au̯, aw/ > /ɔ/
    word.sub('a(w|u̯)', 'ɔ', description='/au̯, aw/ > /ɔ/')

    # /ʦ, ʣ/ > /s, z/
    word.sub('ʦ', 's')
    word.sub('ʣ', 'z')

    # Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')
    
    # Borrowings into Dalmatian
    word.loan_into(
        etyma=[
            "bɫˈaŋkʊ̃ː", # <blanc> 'WHITE'
            "fɫˈoːrɛ̃ː", # <fiaur> 'FLOWER'
            "ɡˈaɫbɪnʊ̃ː", # <zuolno> 'YELLOW'
            "iūnium", # <zugno> 'JUNE'
            "pˈaːkɛ̃ː", # <paṡ> 'PEACE'
            "pˈatrɛ̃ː", # <pare> 'FATHER'
            "pˈʊteʊ̃ː", # <puas> 'WELL'
            "rˈɔtãː", # <rauda> 'WHEEL' (unsure)
            "wɪtˈɛlʲlʲʊ̃ː", # <vedel> 'CALF'
        ],
        target_lects=['Dalmatian']
    )

    # /pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/
    word.sub('(?<=[pbfkɡ])ʎ', 'j', description='/pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/')

    # /k, ɡ/ > /ʧ, ʤ/ before front vowels
    word.multisub(
        patterns=['kj', 'ɡj', 'k(?=ˈ?[eɛi])', 'ɡ(?=ˈ?[eɛi])'],
        repls=['ʧ', 'ʤ', 'ʧ', 'ʤ'],
        description='/k, ɡ/ > /ʧ, ʤ/ before front vowels'
    )

    # Intervocalic /s/ > /z/
    word.sub('(?<=[aeɛioɔu])s(?=ˈ?[aeɛioɔu])', 'z', description='Intervocalic /s/ > /z/')

    # Degeminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 's', 'z', 'm', 'n', 'l', 'r'], description='De-geminate consonants')

    # /b/ > /v/ postvocalically
    word.sub('(?<=[aeɛəioɔujwː])b(?!l)', 'v', description='/b/ > /v/ postvocalically')

    # /ɛ, ɔ/ > /e, o/ in unstressed syllables
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='/ɛ, ɔ/ > /e, o/ in unstressed syllables'
    )

    # Loss of word-final unstressed /e/ after /r, l/
    word.sub('(?<=[rl])e$', '', description='Loss of word-final unstressed /e/ after /r, l/')

    # /n/ > /ŋ/ in syllable coda
    word.sub_syl('(?<=.)n', 'ŋ', syl_type='CLOSED', description='/n/ > /ŋ/ in syllable coda')

    # /l/ between unstressed vowels > /e̯, ∅/
    # retranscribed as /ɰ/ following some conventions elsewhere and to avoid getting segmented as diphthong
    l_reflex = 'ɰ'
    word.multisub(
        patterns=['(?<=[eɛ])l(?=[aeɛioɔu])', '(?<=[aeɛioɔu])l(?=[eɛ])', '(?<=[aeɛioɔu])l(?=[aeɛioɔu])'],
        repls=['', '', l_reflex],
        description=f'/l/ between unstressed vowels > /{l_reflex}, ∅/'
    )

    return word


ProtoWesternRomance = Lect(
    name = "Proto-Western Romance",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, ItaloWesternRomance, WesternRomance]
)

Venetian = Lect(
    name = "Venetian",
    ancestor = ProtoWesternRomance,
    innovations = [toVenetian],
    regions = [Italy]
)

Bellunese = Lect(
    name = "Bellunese",
    ancestor = ProtoWesternRomance,
    innovations = [toVenetian],
    regions = [Italy]
)