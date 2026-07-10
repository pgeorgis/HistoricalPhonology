from datasets.Romance.transforms.GalloRomance.GalloRomance import GalloRoman
from datasets.Romance.transforms.ItaloWesternRomance import Italy
from datasets.Romance.transforms.regions import Italy, Liguria
from histphon.constants import CONSONANTS, INFINITIVE_TAG, VERB_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


def GalloItalic(word, **kwargs):
    word.set_stage('Gallo-Italic')

    # /sʦʲ/ > /sʲ/
    word.sub('sʦʲ', 'sʲ')

    # /aβ/ in coda > /au̯/
    word.sub_syl('aβ', 'au̯', illegal_onset=['β[lr]'], description='/aβ/ in coda > /au̯/')
    # /β/ > /v/ elsewhere
    word.sub('β', 'v', description='/β/ > /v/')

    #/kʎ, pʎ, bʎ, fʎ/ > /kj, pj, bj, fj/
    word.sub('([pbkɡf])ʎ', r'\1j', description='/pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/')

    # /k, ɡ/ > /ʧ, ʤ/ before front vowels
    word.multisub(
        patterns=['ɡj', 'ɡ(?=ˈ?[eɛi])', 'kj', 'k(?=ˈ?[eɛi])'],
        repls=['ʤ', 'ʤ', 'ʧ', 'ʧ'],
        description='/k, ɡ/ > /ʧ, ʤ/ before front vowels'
    )

    # /b/ > /v/ postvocalically
    word.sub('(?<=[aeɛəioɔujwː])b(?!l)', 'v', description='/b/ > /v/ postvocalically')

    # Loss of post-vocalic /d, ð/
    word.sub(r'([aeɛioɔøuy]ː?)[ðd](?!ˈ)', r'\1', description='Loss of postvocalic /d, ð/')

    # Vowel raising before palatal
    word.multisub(
        patterns=['o(?=.ʲ|ʎɲ)'],
        repls=['u'],
        description='Vowel raising before palatal'
    )

    # Palatal assibilation
    word.multisub(
        patterns=['ʣʲ', 'kʲ'],
        repls=['ʒ', 'ʧ'],
        description='Palatal assibilation: /ʣʲ, ʦʲ, kʲ/ > /ʒ, ʧ/'
    )

    # /au̯, aw/ > /ɔ/
    word.sub('a(u̯|w)', 'ɔ', description='/au̯, aw/ > /ɔ/')

    # /u/ fronted to /y/
    # not before palatals or if it would produce /jy/
    word.sub(r'u(?![ɲʎj̯])', r'y', exception=['jy'], description='/u/ fronted to /y/')

    # /(w)o/ fronted to /u/ when unstressed or before nasals, /r/
    word.sub(r'(?<!ˈ)w?o', r'u', description='Unstressed /o/ raised to /u/')
    word.sub(r'(w(ˈ)?)?o(?=ː?[mnɲŋr])', r'\2u', description='/(w)o/ fronted to /u/ before nasals')

    # Loss of Gallo-Romance vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # /wo, wu/ > /ø/
    word.sub(r"w(ˈ)?[ou]", r"\1ø", description='/wo, wu/ > /ø/')

    return word

def LombardPiedmontese(word, **kwargs):
    word.set_stage('Lombard-Piedmontese')

    # Palatalized labials > /Bj/
    word.sub(r'(?<=[mbpv])ʲ', 'j', description='Palatalized labials become /Cj/ sequences')
    # Loss of remaining palatalization (except /ʦʲ/)
    word.sub('(?<!ʦ)ʲ', '', description='Loss of remaining palatalization')

    #Monophthongization: /je, wo/ > /eː, ø/
    word.multisub(
        patterns=[r'j(ˈ)?e(?![mnɲŋ])', r'w(ˈ)?o(?![mnɲŋ])'],
        repls=[r'\1e', r'\1ø'],
        description='Monophthongization: /je, wo/ > /e, ø/'
    )

    #Degeminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'f', 'v', 's', 'z', 'r', 'l', 'ʎ', 'm', 'n', 'ɲ', 'ʦʲ'], description='Degemination of consonants')

    # /ʎ/ > /j/
    word.sub(r'ʎ', r'j', description='/ʎ/ merged with /j/')

    # /o/ fronted to /u/ before palatals (and nasals?)
    word.sub(r'o(?=[jʎɲʒʃʤʧ])', r'u', description='/o/ fronted to /u/ before palatals')

    word.sub('ʒ', 'z')

    return word

def LdPd2Piedmontese(word, **kwargs):
    word.set_stage('Piedmontese')

    word.sub('ʦʲ', 's')

    # Unstressed vowel reduction
    word.multisub(
        patterns=['(?<!ˈ)[ɔo]', '(?<!ˈ)ɛ'],
        repls=['u', 'e'],
        description='Unstressed vowel reduction'
    )
    # /ar/ > /er/ in polysyllabic words
    word.sub_nsyl('ˈar', 'ˈer', op='>', n_syl=1, description='Stressed /ar/ > /er/ in polysyllabic words')

    # Loss of final /r/ after front vowels
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        word.sub(fr'([{VOWELS}]ː?)r$', r'\1', description='Loss of final /r/ in verbal infinitives')

    # /n/ > /ŋ/
    word.multisub(
        patterns=['ina'],
        repls=['iŋa'],
        description='/n/ > /ŋ/ '
    )
    # /n/ > /ŋ/ in syllable coda, unless preceded by /r/ or followed by labiodental or stressed vowel
    word.sub_syl(r'([^r])n(?![fvˈ])', r'\1ŋ', syl_type='CLOSED', use_context=True, description='/n/ > /ŋ/ in syllable coda')

    # /l/ > /w/ before another consonant in syllable coda
    word.sub_syl(r'(?<=[aɛeiɔouy])l(?=\S)', 'w', syl_type='CLOSED', description='/l/ > /w/ in syllable coda')

    # /ow/ > /o/ before another consonant in syllable coda
    word.sub_syl(r'ow(?=\S)', 'o', syl_type='CLOSED', description='/ow/ > /o/ before another consonant in syllable coda')

    return word

def LdPd2Lombard(word, **kwargs):
    word.set_stage('Lombard')

    word.sub('ʦʦʲ', 's')
    word.sub('ʦʲ', 'ʧ')

    # /ʎ/ > /j/ > /ʤ/ (shared with Ligurian)
    word.sub(rf'([eɛoɔøuy]ː?)j(?=$|(ˈ?[{VOWELS}]))', r'\1ʤ', description='/ʎ/ > /j/ > /ʤ/')

    # /ij/ reduces to /i/
    word.sub('ij', 'i', description='/ij/ reduces to /i/')

    # Loss of final /r/ (except in monosyllabic words)
    word.sub_nsyl('r$', '', n_syl=1, op='>', description='Loss of final /r/')

    # Short stressed vowels lengthen before single consonants (not before nasals, liquids, palatals)
    # /ɔ/ doesn't seem to lengthen: /ˈɔr/ <òr>, /ˈɔka/ <òcca>
    word.sub(rf'(ˈ[aeɛəioøuy])(?=[{CONSONANTS}][aeɛəioɔøuy])', r'\1ː',
             exception=[r'ː[mnɲŋlʎrjʧʤ]'],
             description='Short stressed vowels lengthen before single consonants ')

    # Western Lombard only: development of nasal vowels in closed syllables with compensatory lengthening
    word.multisub(
        patterns=[fr'ˈ([{VOWELS}])ː?[mnŋ](?=.+)', fr'ˈ([{VOWELS}])ː?n',
                  fr'([{VOWELS}])(ː?)[mnŋ](?=.+)', fr'([{VOWELS}])(ː?)n',
                  ],
        repls=[r'ˈ\1̃ː', r'ˈ\1̃ː', r'\1̃\2', r'\1̃\2'],
        syl_type='CLOSED',
        use_context=True,
        description='Western Lombard: development of nasal vowels in closed syllables'
    )

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing')

    # /v/ > /ʋ/
    word.sub('v', 'ʋ')

    return word

def GalloItalic2Emilian(word, **kwargs):
    word.set_stage('Emilian')

    # /n/ > /ŋ/ in syllable coda, unless preceded by /r/ or followed by labiodental or stressed vowel
    word.sub_syl(r'([^r])n(?![fvˈ])', r'\1ŋ', syl_type='CLOSED', use_context=True, description='/n/ > /ŋ/ in syllable coda')

    # Stressed high and mid vowels lengthen before single /r/
    word.sub(r'(ˈ[uieoɔɛ])(?=r([^r]|$))', r'\1ː', description='Stressed high and mid vowels lengthen before /r/')
    word.sub(r'(ˈ[uieo])(?=l)', r'\1ː', description='Stressed high and high-mid vowels lengthen before /l/')

    #Degeminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'f', 'v', 's', 'z', 'r', 'l', 'ʎ', 'm', 'n', 'ɲ', 'ʦʲ'], description='Degemination of consonants')

    # /ʎ/ merged with /j/
    word.sub('ʎ', 'j', description='/ʎ/ merged with /j/')

    # Loss of palatalization
    word.sub('ʲ', '', description='Loss of palatalization')

    # Loss of pretonic /e/ (others?)
    word.sub('(?!^)e(?=.*ˈ)', '', description='Loss of pretonic /e/')

    # /ʦ, ʣ/ > /θ, ð/
    word.multisub(
        patterns=['ʦ', 'ʣ'],
        repls=['θ', 'ð'],
        description='/ʦ, ʣ/ > /θ, ð/'
    )

    # Stressed vowel changes before nasal coda
    # e > æ, i > e, u > o > ʌ
    word.multisub(
        patterns=[r'ˈe(?=ː?[nɲŋ])', r'ˈi(?=ː?[nɲŋ])', r'ˈu(?=ː?[nɲŋ])', rf'ˈo(?=ː?[nɲŋ]([{VOWELS}]|$))'],
        repls=[r'ˈæ', r'ˈe', r'ˈo', r'ˈʌ'],
        description='Stressed vowel changes before nasal'
    )

    # /eː, oː/ diphthongize to  /ˈaj, ˈʌu̯/
    word.sub('eː', 'aj', description='Stressed /ˈe/ > /ˈaj/ before /l, r/')
    word.sub('oː', 'ʌu̯', description='Stressed /ˈo/ > /ˈʌu̯/ before /l, r/')

    # Stressed short /ˈa/ > /ˈɛ/ post-velar and before /r/, unless followed by nasal
    word.sub(r'ˈa(?![ːjmnɲŋ])', 'ˈɛ', description='Stressed /ˈa/ > /ˈɛ/')
    #word.sub(r'(?<=[kɡ])ˈa(?!ː?[mnɲŋ])', 'ˈɛ', description='Stressed /ˈa/ > /ˈɛ/ post-velar')

    # Resolution of illegal consonant clusters
    word.sub(r'r([mn])$', r're\1', description='Resolution of illegal consonant clusters')

    return word

def GalloItalic2Ligurian(word, **kwargs):
    word.set_stage('Ligurian')

    # /zʲ, sʲ/ > /ʒ/
    word.sub('zʲ', 'ʒ')
    word.sub('sʲ', 'ʃ')

    # Intervocalic /j/ strengthened to /ʤ/ (seemingly only after front mid vowels)
    word.sub(rf'([eɛø])j(?=ˈ?[{VOWELS}])', r'\1ʤ', description='Intervocalic /j/ strengthened to /ʤ/')

    # /o/ fronted to /u/ before palatals, not if part of diphthong /wo/
    word.multisub(
        patterns=[r'(?<!w)ˈo(?=ː?[ʎʒʃ])', r'(?<!wˈ)o(?=ː?[ʎʒʃ])'],
        repls=['ˈu', 'u'],
        description='/o/ fronted to /u/ before palatals'
    )

    # Spirantization: /ʤ, ʦʲ/ > /z, s/
    # /ʤ/ > /z/ does not occur before /a/ (seems suspicious..?)
    word.multisub(
        patterns=['ʤ(?!ˈ?a)', 'ʦʲ'],
        repls=['z', 's'],
        description='Spirantization: /ʤ, ʦʲ/ > /z, s/'
    )

    #Monophthongization: /je, wo, aw/ > /eː, ø, ɔː/
    word.multisub(
        patterns=[r'j(ˈ)?e', r'w(ˈ)?o', r'aw'],
        repls=[r'\1eː', r'\1ø', r'ɔː'],
        description='Monophthongization: /je, wo/ > /eː, ø/'
    )

    # /n/ > /ŋ/ instead in this context
    word.sub(r'(ˈ[aeɛəioɔøuy])n([aeɛəioɔøuy])', r'\1ŋ\2', description='/n/ > /ŋ/ intervocalically after short stressed vowels')

    # /n, m/ > /ŋ/ in syllable coda, unless geminated, preceded by /r/, or followed by labiodental or stressed vowel
    word.sub('(?<=[^r])[nm](?=$|[pbtdkɡʤsʃʒlʎ])', 'ŋ', description='/n/ > /ŋ/ in syllable coda')

    # Short stressed vowels lengthen before single consonants (not before nasals or liquids)
    word.sub(rf'(ˈ[aeɛəioɔøuy])([{CONSONANTS}])([aeɛəioɔøuy]|$)', r'\1ː\2\3',
             exception=[r'ː[mnɲŋlʎ]'],
             description='Short stressed vowels lengthen before single consonants ')

    # Most single consonants geminated intervocalically following short stressed vowel (not /z, ʒ, r/)
    # word.sub(r'(ˈ[aeɛəioɔøuy])([pbtdkɡʤsʃlʎmɲ])([aeɛəioɔøuy])', r'\1\2\2\3', description='Most single consonants geminated intervocalically following short stressed vowel')

    # Palatalization of labials: /pj, bj~vj, fj/ > /ʧ, ʤ, ʃ/
    word.multisub(
        patterns=['p[jʲ]', '[bv][jʲ]', 'f[jʲ]'],
        repls=['ʧ', 'ʤ', 'ʃ'],
        description='Palatalization of labials: /pj, bj~vj, fj/ > /ʧ, ʤ, ʃ/'
    )

    # /ʎ/ > /ʤ/ (shared with Lombard)
    word.sub('ʎ', 'ʤ')

    # /js/ > /ʃ/
    word.sub('js', 'ʃ')

    # Loss of /l, r/ in syllable coda (not when geminated)
    # Compensatory lengthening of preceding vowel (if not already long)
    word.sub('ː?[lr](?=$|[tdkɡʤsʃʒ])', 'ː', description='Loss of /l, r/ in syllable coda and compensatory lengthening of preceding vowel')

    # /r/ deletes in word-medial syllable onsets
    word.sub(r'([aeɛəioɔøuy])ː?([^ˈːaeɛəioɔøuy]?)[r](?=ˈ?[aeɛəioɔøuy])', r'\1ː\2', description='/r/ deletes in word-medial syllable onsets')
    #word.sub_syl('(?<!^)r', '', syl_type='ALL', description='/r/ deletes in word-medial syllable onsets')

    # Intervocalic (non-geminate) /l/ becomes a glide /j~w~ɰ/
    word.multisub(
        patterns=[
            r'([aeɛəioɔøuy])ː?([^ˈːaeɛəioɔøuyl]+)l(?=ˈ?[aoɔu])',
            r'([eɛiøy])ː?l(?=ˈ?[aeɛəioɔøuy])',
            ],
        repls=[r'\1ː\2w', r'\1'],
        description='Intervocalic (non-geminate) /l/ becomes a glide /j~w~ɰ/ or is elided'
    )

    #Resolution of hiatus
    word.multisub(
        patterns=[
            r'[uoɔ]ː?ˈ([aeɛi])ː?',
            r'ˈ?aː?ˈ?([eɛ])ː?',
            r'aː?(ˈ)?a',
            r'ˈ?([eɛ])ː?ˈ?[ɛe]ː?',
            r'(?<!ˈ)([eɛ])ː?j?(?=ˈ?[aeɛəioɔøuy])'
            ],
        repls=[r'wˈ\1ː', 'ˈɛː', r'\1aː', r'ˈ\1ː', r'j'],
        description='Resolution of hiatus'
    )

    # Stressed /a/ raises to /ɛ/ and lengthens before /r/ and velars
    word.sub('ˈaː?(?=[kɡr]([^ˈaeɛioɔøuy]|$))', 'ˈɛː', description='Stressed /a/ raises to /ɛ/ and lengthens before /r/ and velars in closed syllables')

    # Degemination
    word.transform(degeminate, phones=list(CONSONANTS), description='Degemination')

    # Vowels shortened before /ŋ/
    word.sub('ːŋ', 'ŋ', description='Vowels shortened before /ŋ/')

    # Final unstressed /o/ reduces to /u/
    # word.sub('(?<!ˈ)o$', 'u', description='Final unstressed /o/ reduces to /u/')

    return word


ProtoGalloItalic = Lect(
    name = "Proto-Gallo-Italic",
    ancestor = GalloRoman,
    innovations = [GalloItalic],
    regions = [Italy]
)

Piedmontese = Lect(
    name = "Piedmontese",
    ancestor = ProtoGalloItalic,
    innovations = [LombardPiedmontese, LdPd2Piedmontese]
)

WestLombard = Lect(
    name = "Western Lombard",
    ancestor = ProtoGalloItalic,
    innovations = [LombardPiedmontese, LdPd2Lombard]
)

EastLombard = Lect(
    name = "Eastern Lombard",
    ancestor = ProtoGalloItalic,
    innovations = [LombardPiedmontese, LdPd2Lombard]
)

Emilian = Lect(
    name = "Emilian",
    ancestor = ProtoGalloItalic,
    innovations = [GalloItalic2Emilian]
)

Romagnol = Lect(
    name = "Romagnol",
    ancestor = ProtoGalloItalic,
    innovations = [GalloItalic2Emilian]
)

Ligurian = Lect(
    name = "Ligurian",
    ancestor = ProtoGalloItalic,
    innovations = [GalloItalic2Ligurian],
    regions = [Liguria]
)
