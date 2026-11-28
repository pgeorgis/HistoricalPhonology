from datasets.Romance.transforms.ItaloDalmatian.ItaloDalmatian import ProtoItaloDalmatian
from datasets.Romance.transforms.regions import Sicily, SouthernItaly
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Reflex


def toSouthernItaloRomance(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Southern Italian')
    
    # /ʝ/ > /j/
    word.sub('ʝ', 'j')

    # Unstressed /ɛ, ɔ/ > /e, o/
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

    # /pj/ > /kj/
    # word.sub('pj', 'kj', description='/pj/ > /kj/')

    # Labial palatalization: /pj, bj, ʤ, mbj/ > /kj, j, j, nʤ/
    word.multisub(
        patterns=['pj', 'mbj', 'bbj', 'bj'],
        repls=['kj', 'nʤ', 'ʎʎ', 'j'],
        description='Labial palatalization: /pj, bj, bbj, mbj/ > /kj, j, ʎʎ, nʤ/'
    )

    # /ʣ/ merged with /ʦ/, except after /n/
    word.sub('(?<!n)ʣ', 'ʦ', description='/ʣ/ merged with /ʦ/, except after /n/')

    # Rhotacism/d-tapping: single intervocalic /d/ > /ɾ/
    word.sub('(?<=[aeɛiɪoɔuʊ])d(?=ˈ?[aeɛiɪoɔuʊ])', 'ɾ', description='Rhotacism: single intervocalic /d/ > /ɾ/')

    # /ulC/ > /uC/
    word.sub(rf'([ʊu])l(?=[{CONSONANTS}])', r'\1', description='/ulC/ > /uC/')
    
    # /nd / > /nn/
    word.sub('nd', 'nn')

    # /sp, sk/ > /ʃp, ʃk/ (not /st/ > /ʃt/)
    word.sub(r's(?=[pk])', 'ʃ', description='/sp, sk/ > /ʃp, ʃk/')
    
    # Certain single consonants following stressed vowel in first syllable in proparoxytones becomes geminate
    # possibly just nasals?
    word.sub_nsyl(rf'^([{CONSONANTS}]*)(ˈ[{VOWELS}])([nm])(?=[{VOWELS}])',
                  r'\1\2\3\3',
                  n_syl=3, op='>=',
                  description='Single consonant following stressed vowel in first syllable in proparoxytones becomes geminate'
    )

    return word

def toNeapolitan(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Neapolitan')

    # Final /ʊ, ɪ/ > /o, e/
    word.multisub(
        patterns=['ʊ$', 'ɪ$'],
        repls=['o', 'e'],
        description='Final /ʊ, ɪ/ > /o, e/'
    )

    # Palatal strengthening: /ɡj, nʤ/ > /j, ɲɲ/
    word.multisub(
        patterns=['(?<![nŋ])ɡj', 'nʤ', 'fj'],
        repls=['j', 'ɲɲ', 'ç'],
        description='Palatal strengthening: /ɡj, nʤ, fj/ > /j, ɲɲ, ç/'
    )
    
    # /ʧ, ç/ > /ʃ/
    word.sub('[ʧç]', 'ʃ')
    
    # /z/ merged with /s/
    word.sub('z', 's', description='/z/ merged with /s/')
    # /ʒ/ merged with /ʃ/
    word.sub('ʒ', 'ʃ', description='/ʒ/ merged with /ʃ/')

    # /m/ always geminated intervocalically
    word.sub('(?<=[aeɛəioɔu])m(?=ˈ?[aeɛəioɔu])', 'mm', description='/m/ always geminated intervocalically')

    # Stressed /ɛ, ɔ/ > /i̯ɛ, u̯ɔ/ in open syllables (blocked by certain surrounding consonants)
    word.multisub(
        patterns=['(?<![ʧʤʎwm])ˈɔ(?![ʎ])', '(?<![ʎwj])ˈɛ(?![rɾʎ])'],
        repls=['u̯ˈɔ', 'i̯ˈɛ'],
        description='Stressed /ɛ, ɔ/ > /i̯ɛ, u̯ɔ/'
    )

    # /au̯/ > /ɔ/ before /r/
    word.sub('au̯(?=r)', 'ɔ', description='/au̯/ > /ɔ/ before /r/')
    
    # Word initial and intervocalic /b/ > /v/
    word.multisub(
        patterns=['^b(?![rwj]|.̯)', rf'([{VOWELS}][̯ː̃]*)b(?=ˈ?[{VOWELS}])'],
        repls=['v', r'\1v'],
        description='Word initial and intervocalic /b/ > /v/'
    )

    # /r/ > /ɾ/ intervocalically
    word.sub('(?<=[aeɛioɔu])r(?=ˈ?[aeɛioɔu])', 'ɾ', description='/r/ > /ɾ/ intervocalically')

    # Posttonic vowels are reduced to /ə/
    # while self.matches('(ˈ.+)[aeɛioɔu](?![wj])'):
    #     word.sub('(ˈ.+)[aeɛioɔu](?![wj])', r'\1ə', description='Posttonic vowels are reduced to /ə/')
    # Vowel reduction:
    # 7 stressed vowels /a, e, ɛ, i, o, ɔ, u/
    # 4 unstressed non-final vowels /a, i, u, ə/
    # 3 unstressed final vowels /i, u, ə/
    # https://en.wikipedia.org/wiki/Vowel_reduction# :~:text=in%20stressed%20syllables.-,Neapolitan,in%20this%20position%20to%20three.
    word.multisub(
        patterns=['(?<=[^ˈ])a$', '(?<=[^ˈ])[eɛoɔ]'],
        repls=['ə', 'ə'],
        description='Unstressed vowel reduction'
    )

    # /kw, ɡw/ > /k, ɡ/ before /ə/ (<cinche>, <sanghe>)
    # word.sub(r'([kɡ])w(?=ˈ?[ə])', r'\1', description='/kw, ɡw/ > /k, ɡ/ before /ə/')
    word.multisub(
        patterns=['(?<!k)kw', r'(?<!a)(ŋ)?ɡw'],
        repls=['k', r'\1ɡ'],
        description='/kw, ɡw/ > /k, ɡ/'
    )

    # Metathesis of /r/: /C(r)VCrV/ > /CrVCV/ (copied from Sardinian, plus schwa)
    word.sub(r'([ptkf])(r?)(ˈ?)([aeɛəioɔu])([ptk])r(ˈ?)([aeɛəioɔu])', r'\1r\3\4\5\6\7', description='Metathesis of /r/: /C(r)VCrV/ > /CrVCV/')

    # Final /ˈVɾə/ > /ˈV/
    if VERB_TAG in word.pos:
        word.sub(r'(ˈ[aeɛəioɔu])ɾə', r'\1', description='Final /ˈVɾə/ > /ˈV/ in verbs')

    return word


def toSicilian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Sicilian')

    # Stressed /e, o/ > /i, u/
    word.multisub(
        patterns=['e', 'o'],
        repls=['i', 'u'],
        description='/e, o/ > /i, u/'
    )

    # /pj, kj, ɡj, ʤ/ palatalize to /cj, ɟj, j/
    word.multisub(
        patterns=[r'kkj', 'kj', 'ɡɡj', 'ɡj', 'ŋ[ɡɟ]j', 'fj', r'([cɟç])j(ˈ)?i'],
        repls=['ccj', 'cj', 'ɟɟj', 'ɟj', 'ɲɲ', 'ç', r'\1\2i'],
        description='/pj, fj, kj, ɡj, ŋɡj/ palatalize to /cj, ç, ɟj, ɲɲ/'
    )

    # /vj/ simplifies to /v/ (<chiova>?)
    word.sub('vj(?=a)', 'v', description='/vj/ simplifies to /v/')

    # /m/ always geminated intervocalically
    word.sub('(?<=[aeɛəioɔu])b(?=ˈ?[aeɛəioɔu])', 'v', description='/b/ > /v/ intervocalically')

    # Spirantization: /ʧ/ > /ɕ/ (but not geminate)
    word.sub('(?<![ʧ])ʧ(?!ʧ)', 'ɕ', description='Spirantization: /ʧ/ > /ɕ/')

    # /l/ > /w/ in syllable coda
    word.sub('l(?=[^ˈaeɛiɪoɔuʊ]{2,})', 'w', description='/l/ > /w/ before consonant clusters')

    # /aw/ > /a/ before palatals
    word.sub('aw(?=[ʎɲcɟɕʃ])', 'a', description='/aw/ > /a/ before palatals')

    # /st, sp, sk/ > /ʃt, ʃt, ʃk/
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

    # /ll/ > /ɭɭ/ > /ɖɖ/
    word.sub('ll', 'ɭɭ')
    word.sub('ɭɭ', 'ɖɖ')
    # /ʎʎ/ > /ɟɟ/
    word.sub('ʎʎ', 'ɟɟ')
    
    # Rhotacism: /lC/ > /rC/
    word.sub(fr'l(?=[{CONSONANTS}])', 'r', exception=['rj'], description='Rhotacism: /lC/ > /rC/')

    # /(t)tr, (d)dr, str, sdr/ > /(ʈ)ʈɹ, (ɖ)ɖɽ, ʂʂɽ, ʐʐɽ/
    word.multisub(
        patterns=['tt[rɽɾ]', '(?<!s)t[rɽɾ]', 'dd[rɽɾ]', '(?<!s)[dɖ][rɽɾ]', '(?<!^)[sʃ][tʈ][rɽɾ]', '(?<!^)[sʃ][dɖ][rɽɾ]'],
        repls=['ʈʈɽ', 'ʈɽ', 'ɖɖɽ', 'ɖɽ', 'ʂʂɽ', 'ʐʐɽ'],
        description='/(t)tr, (d)dr, str, sdr/ > /(ʈ)ʈɽ, (ɖ)ɖɽ, ʂʂɽ, ʐʐɽ/'
    )

    # /n/ > /ɳ/ before retroflex /ʈ, ɖ/
    word.sub('n(?=[ʈɖ])', 'ɳ', description='/n/ > /ɳ/ before retroflex /ʈ, ɖ/')

    # /ŋɡ/ > /ŋŋ/
    word.sub('ŋɡ', 'ŋŋ', description='/ŋɡ/ > /ŋŋ/')

    # Unstressed vowel reduction
    word.multisub(
        patterns=['(?<!ˈ)[ei](?!̯)', '(?<!ˈ)[ou](?!̯)'],
        repls=['ɪ', 'ʊ'],
        description='Unstressed vowel reduction: /i, u/ > /ɪ, ʊ/'
    )

    return word


ProtoSouthernItaloRomance = Lect(
    name = 'Proto-Southern Italo-Romance',
    ancestor=ProtoItaloDalmatian,
    innovations = [toSouthernItaloRomance],
    regions = [SouthernItaly]
)

Sicilian = Lect(
    name = "Sicilian",
    ancestor = ProtoSouthernItaloRomance,
    innovations = [toSicilian],
    regions = [Sicily]
)

Neapolitan = Lect(
    name = "Neapolitan",
    ancestor = ProtoSouthernItaloRomance,
    innovations = [toNeapolitan]
)