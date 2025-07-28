import os
import re
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from datasets.Romance.transforms.EarlyRomance import (ContinentalRomance,
                                                      ProtoRomance)
from datasets.Romance.transforms.regions import (Alps, Gaul, Iberia, Italy,
                                                 Liguria, Portugal)
from histphon.constants import CONSONANTS
from histphon.reconstruction import Lect
from phonUtils.phonTransforms import degeminate


def ItaloWesternRomance(word, regions=[], **kwargs):

    word.set_stage('Italo-Western Romance')

    # Metaphony: stressed /ɛ, ɔ/ raise to /e, o/ when preceding word-final /ɪ, ʊ/
    if word.in_region(Portugal):
        word.multisub(
            patterns=[
                r'ˈɛ(?=.*[ɪʊu]$)',
                r'ˈɔ(?=.*[ɪʊu]$)',
            ],
            repls=['ˈe', 'ˈo'],
            exception=['[oe](ll|rr)'], # blocked by <ll>, <rr>
            description='Metaphony: stressed /ɛ, ɔ/ raise to /e, o/ when preceding word-final /o/'
        )

    #/β/ > /v/
    word.sub('β', 'v', description='/β/ > /v/')

    #/y/ > /i/
    word.sub('y', 'i', description='/y/ from Greek loanwords > /i/')

    #Velar palatalization before front vowels: /k, ɡ, sk/ > /kʲ, ɡʲ, ʃ/
    word.multisub(
        patterns=['k(?=ˈ?[eɛiɪj])', 'ɡ(?=ˈ?[eɛiɪj])'], #'sk(?=ˈ*[eɛiɪ])',
        repls=['kʲ', 'ɡʲ'], #'ʃ',
        description='Velar palatalization before front vowels: /k, ɡ/ > /kʲ, ɡʲ/'
    )

    #/pl, fl/ > /pʎ, fʎ/ everywhere
    word.sub('(?<=[pf])l', 'ʎ', description='/pl, fl/ > /pʎ, fʎ/')
    #In languages of the Italy region (Gallo-Italic, Venetian, Italo-Romance, but not Rhaeto-Romance) additionally /bl/ > /bʎ/
    if word.in_region(Italy):
        word.sub('(?<=b)l', 'ʎ', description='Italian region: /bl/ > /bʎ/')

    #Palatalization before /j/: /s, z/ > /sʲ, zʲ/
    word.sub(r'([sz])j', r'\1ʲ', description='Palatalization before /j/: /s, z/ > /sʲ, zʲ/')

    #Palatalization: /gj~ɡʲ/ > /j/
    word.sub('(?<![nŋ])[ɡ][jʲ]', 'j', description='Palatalization: /gj~ɡʲ/ > /j/')

    #/kʷ, ɡʷ/ > /kw, ɡw/ before back vowels and word medially before front vowels
    #/kʷ, ɡʷ/ > /k, ɡ/ word initially before front vowels
    word.sub(r'(?<=^)([kɡ])ʷ(?!ˈ?[aoɔuʊ])', r'\1', description='/kʷ, ɡʷ/ > /k, ɡ/ before word-initial front vowels')
    word.multisub(
        patterns=[r'([kɡ])ʷ', r'([kɡ])ʷ(?=ˈ?[aoɔuʊ])'],
        repls=[r'\1w', r'\1w'],
        description='/kʷ, ɡʷ/ > /kw, ɡw/ before back vowels and word medially before front vowels'
    )

    #Palatalization: /dj~dʲ/ > /j/
    word.multisub(
        patterns=['(?<![nŋw])[d][jʲ](?=(ˈ[aeɛəiɪoɔuʊ])|$)', '(?<![nŋ])[d][jʲ]'],
        repls=['ʝ', 'j'],
        description='Palatalization: /dj~dʲ/ > /ʝ~j/'
    )
    word.sub('(?<![nŋ])[d][jʲ]', 'ʝ', description='Palatalization: /dj~dʲ/ > /j/')

    #Loss of intertonic /e/
    word.sub(r'(.+)+([^ˈ])e(?!$)', r'\1\2', exception=[rf'ʲ[{CONSONANTS}]'], description='Loss of intertonic /e/')

    #/s, sʲ/ > /z, zʲ/ intervocalically
    word.sub('(?<=[aeɛiɪoɔuʊwj̯])s(?=ˈ?[ʲaeɛiɪoɔuʊwj])', 'z', description='/s, sʲ/ > /z, zʲ/ intervocalically')

    #/au̯/ reduces to /a/ before consonant clusters/in closed syllables
    word.sub_syl('au̯', 'a', syl_type='CLOSED', description='/au̯/ reduces to /a/ in closed syllables')

    #/u/ > /o/ before /v/
    word.sub('uv', 'ov', description='/u/ > /o/ before /v/')


    return word

def WesternRomance(word, regions=[], **kwargs):

    word.set_stage('Western Romance')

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

    def FirstLenition(form):
        #Voiced stops become voiced fricatives (/β/, /ð/, /j/)
        #Voiceless stops become voiced stops (/b/, /d/, /ɡ/)
        for phone, lenited in zip(['b', 'd', 'ɡ', 'p', 't', 'k'], ['β', 'ð', 'ɣ', 'b', 'd', 'ɡ']):
            if phone == 'p':
                form = re.sub(f'(?<=[aeɛioɔu̯]){phone}(?=[ˈaeɛioɔuwr])', lenited, form)
            elif phone == 'd':
                form = re.sub(f'(?<=[aeɛioɔu̯]){phone}(?=[aeɛioɔuwr])', lenited, form)
                form = re.sub(f'(?<=[aeɛioɔu̯]){phone}(?=ˈ?[iu])', lenited, form)
            else:
                form = re.sub(f'(?<=[aeɛioɔu]){phone}(?=[ˈaeɛioɔuwr])', lenited, form)

        return form

    #First lenition
    #post-vocalic lenition of /p, t, k, b, d, ɡ/ > /b, d, ɡ, v, ð, j/
    #/p/ undergoes lenition after /w/ but other stops do not
    # /tsʲ/ (from /k(e,i)/, /tj/) is pronounced as a single sound and voiced to /dzʲ/, but /ttsʲ/ (from /kk(e,i)/, /kj/) is geminate and so is not voiced. Consonants before /r/ are lenited, also, and /pl/ > /bl/. Final /t/ and /d/ when following a vowel are lenited.
    word.transform(FirstLenition, description='First lenition: /p, t, k, b, d, ɡ/ > /b, d, ɡ, β, ð, ɣ/')

    #Palatal assibilation: /kʲ, ɡʲ, tʲ, dʲ/ > /ʦ, ʣ, ʦ, ʣ/
    word.multisub(
        patterns=['ɲkʲj?', 'ɲɡʲj?', 'kʲj?', 'ɡʲj?'],
        repls=['ɲʧ', 'ɲʤ', 'ʦʲ', 'ʣʲ'],
        description='Palatal assibilation: /kʲ, ɡʲ, nkʲ, ɲɡʲ/ > /ʦʲ, ʣʲ, ɲʧ, ɲʤ/'
    )

    #/au̯/ > /aw/
    word.sub('au̯', 'aw', description='/au̯/ > /aw/')

    #First unstressed vowel loss: loss of intertonic (unstressed and in an interior syllable) vowels except /a/ when pretonic
    exception = [r'[^ˈaeɛioɔu̯ːwj]{4,}', r'([ʦʣ]ʲ|[ʧʤ])[^ˈaeɛioɔur]', r'[kɡ]r[mn]', r's[bdɡ]', '.+ʲ[^ˈaeɛioɔu]', r'[vð]n']
    if word.in_region(Iberia) and not word.in_region(Gaul):
        exception.extend([r'rbr'])
    word.multisub(
        patterns=[
            r'(.*ˈ[aeɛioɔu].*)+([eɛioɔu])(.*[aeɛioɔu].*)+',
            r'(.*[aeɛioɔu].*)+([eɛioɔu])(.*ˈ[aeɛioɔu].*)+',
            r'(.*[aeɛioɔu].*)+([wj])[aeɛioɔu][wj](.*ˈ[aeɛioɔu].*)+'],
        repls=[r'\1\3', r'\1\3', r'\1\2\3'],
        description='Loss of intertonic (unstressed, word medial) vowels except /a/',
        #Except where this would create a cluster of >3 consonants or illegal sequences
        exception=exception
    )

    #Post-vocalic velars /k, ɡ/ palatalize to /j/ before other consonants except /r/
    word.sub('(?<=[aeɛioɔu])[kɡ](?![ˈaeɛioɔurwjk]|$)', 'j', description='Post-vocalic velars /k, ɡ/ palatalize to /j/ before other consonants')

    #/jl, jn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['jn(?!ˈ?[^aeɛioɔu])', 'j[lʎ]'],
        repls=['ɲ', 'ʎ'],
        description='Palatalization: /jl, jn/ > /ʎ, ɲ/'
    )

    #Nasal assimilation: /gn, nn, mb, bn/ > /ɲɲ, mm, nn/
    word.multisub(
        patterns=['ŋn', 'nm', 'mb(?![jʲl])', 'bn'],
        repls=['ɲ', 'mm', 'mm', 'nn'],
        description='Nasal assimilation: /gn, nn, mb, bn/ > /ɲɲ, mm, nn/'
    )

    #Additional consonant cluster simplification
    word.multisub(
        patterns=['n[ðd][ʦʣ]ʲ?', r'[ðd][ʦʣ](ʲ)?', 'n[ðd]ɡʲ?', '[ðd]ɡʲ?'],
        repls=['nʣ', r'dz\1', 'nʤ', 'ʤʤ'],
        description='Simplification of consonant clusters: /ðɡ/ > /jɡ/ > /ɡʲ/ > /ʤ/, /ðʦ~ðʣ/ > /dz/'
    )
    word.multisub(
        patterns=[r'([pbtdkɡ])([pbtdʦʣszkɡ]ʲ?)([mn])',
                  r'([pbtdkɡ])([pbtdʦʣszkɡ]ʲ?)([pbtdʦʣszkɡ])',
                  r'([pbtdkɡ])([pbtdʦʣszkɡ]ʲ?)'],
        repls=[r'\2\3', r'\2\3', r'\2\2'],
        description='Simplification of consonant clusters: C1C2C3 > C2C3, C1C2 > C2C2',
        exception=['zʲ?zʲ?'],
    )

    #Final unstressed /e/ > ∅
    word.sub('(?<!ˈ)e$', '', exception=['(ʣ+|dz)ʲ?$'], description='Deletion of final unstressed /e/')

    # Unstressed initial /a, o/ before /sC/ becomes /e/: /asC, osC/ > /esC/
    word.sub('^[ao](?=s[^aeɛioɔuˈ])', 'e', description='Unstressed initial /a, o/ before /sC/ becomes /e/: /asC, osC/ > /esC/')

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


def WRomance2Venetian(word, **kwargs):
    word.set_stage('Venetian')

    # /aw/ > /ɔ/
    word.sub('aw', 'ɔ')

    # /tʲ/ > /ʦ/
    word.sub('tʲ', 'ʦ')

    # /pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/
    word.sub('(?<=[pbfkɡ])ʎ', 'j', description='/pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/')

    # Loss of palatalization elsewhere
    word.sub('ʲ', '', description='Loss of palatalization elsewhere')

    # /ʦ/ > /s/
    word.sub('ʦ', 's')

    # /ɡ/ > /ʤ/ before front vowels
    word.multisub(
        patterns=['ɡj', 'ɡ(?=ˈ?[eɛi])'],
        repls=['ʤ', 'ʤ'],
        description='/ɡ/ > /ʤ/ before front vowels'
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
    innovations = [WRomance2Venetian],
    regions = [Italy]
)

Bellunese = Lect(
    name = "Bellunese",
    ancestor = ProtoWesternRomance,
    innovations = [WRomance2Venetian],
    regions = [Italy]
)