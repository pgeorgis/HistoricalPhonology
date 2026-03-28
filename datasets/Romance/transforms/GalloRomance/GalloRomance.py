import re

from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance
from datasets.Romance.transforms.regions import Liguria, Occitania
from histphon.constants import CONSONANTS, OBSTRUENTS
from histphon.reconstruction import Lect


def GalloRomance(word, **kwargs):
    word.set_stage('Gallo-Romance')

    #Lengthening of vowels in stressed, open syllables, unless followed by an obstruent + another consonant
    word.sub_syl(rf'ˈ([aeɛioɔu])', r'ˈ\1ː',
                 exception=[rf'ː([{OBSTRUENTS}])(?!\1)[{CONSONANTS}]'],
                 use_context=True,
                 syl_type='OPEN',
                 illegal_onset=[r'[mn][rl]'],
                 coda_glide_as_open=False,
                 description='Lengthening of vowels in stressed, open syllables')

    #Diphthongization of /ɛ/ and /ɔ/ in stressed, open syllables
    if not word.in_region(Occitania):
        word.multisub(
            patterns=['(?<![rj])ˈɛ', '(?<![rvw])ˈɔ'],
            repls=['jˈe', 'wˈo'],
            syl_type='OPEN',
            illegal_onset=['dz'],
            exception=['ʎj'],
            description='Diphthongization: /ɛ, ɔ/ > /je, wo/ in stressed, open syllables'
        )

    #Diphthongization of /ɛ/ and /ɔ/ before palatal consonants in closed syllables
    word.sub_syl('ˈɛ(?=[jʃʒʎ])', 'jˈe', syl_type='CLOSED', coda_glide_as_open=False, description='Diphthongization: /ɛ, ɔ/ > /je, wo/ before palatal consonants in closed syllables')
    word.sub_syl('ˈɔ(?=[jʃʒʎ])', 'wˈo', syl_type='CLOSED', coda_glide_as_open=False, description='Diphthongization: /ɛ, ɔ/ > /je, wo/ before palatal consonants in closed syllables')
    #(lʲ)


    #Word-medial labials are palatalized adjacent to pre-vocalic /j/
    word.sub('(?<=.[mpb])j(?=ˈ?[aeɛəioɔu])', 'ʲ', description='Word-medial labials are palatalized adjacent to pre-vocalic /j/')

    #Several types of consonant cluster simplification
    #Cð > Cj
    #Double sibilants > /ʃ/
    word.multisub(
        patterns=['(?<=[pbtdkɡ])[ðɣ]', 'sʦʲ?'], #r'([szʦʣ])ʲ?([szʦʣ]ʲ?)' #ss
        repls=['j', 'sʲ'], #r'\1ʲ'
        description='Simplification of consonant clusters'
    )

    #Second palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/
    word.multisub(
        patterns=['tʲ', 'dʲ'],
        repls=['ʦʲ', 'ʣʲ'],
        description='Second palatal assibilation: /tʲ, dʲ/ > /ʦʲ, ʣʲ/'
    )

    #Second lenition: intervocalic /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/
    # word.multisub(
    #     patterns=[
    #         #/ð/ > ∅ between vowels, or between a vowel and a glide or liquid
    #         '(?<=[aeɛəioɔuwː])ð(?=ˈ?[aeɛəioɔujwrl])',

    #         #/ð/ > /j/ following obstruents, and followed by a vowel
    #         '(?<=[^lrnmŋɲjw])ð(?=ˈ?[aeɛəioɔu])',

    #         #/ɡ/ > /ɣ/ intervocalically (+ liquids/glides), except before stressed back vowels
    #         '(?<=[aeɛəioɔujwrlː])ɡ(?=[aeɛəioɔujwrl]|ˈ[eɛi])',

    #         #/d/ > /ð/ intervocalically, except before stressed back vowels
    #         '(?<=[aeɛəioɔuwrː])d(?=[aeɛəioɔujwrl]|ˈ[eɛi])',

    #         #/b/ > /β/ intervocalically, except before stressed back vowels
    #         '(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])',
    #     ],
    #     repls=['', 'j', 'ɣ', 'ð', 'β'],
    #     description='Gallo-Romance second lenition: /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/'
    # )

    #/ʦ/ > /ʣ/ intervocalically
    word.sub('(?<=[aeɛəioɔuː])ʦ(?=ʲ?ˈ?[aeɛəioɔujwrl])', 'ʣ', description='/ʦ/ > /ʣ/ intervocalically')

    #Loss of final unstressed vowels except /a/
    #Occurs in all Gallo-Romance EXCEPT Ligurian
    if not word.in_region(Liguria):
        word.sub(r'(?<!ˈ)[eɛioɔu]([st])?$', r'\1', description='Loss of final unstressed vowels except /a/')
    #In Ligurian varieties, final vowels /e, o/ are lost only following /n, l, r/
    else:
        word.sub(r'(?<=[^wnrl])([nlr])[eɛioɔu]$', r'\1', description='Ligurian: final vowels lost after /n, l, r/')


    #Resolve resulting word-final clusters (except double consonants) by inserting /e/
    def ResolveFinalClusters(form):
        #Add schwa after two word-final consonants
        form = re.sub('(?<=[ptkbdɡʦʣʧʤfθsʃβvðzʒ][ptkbdɡʦʣfθsʃβvðzʒrjl])$', 'e', form)
        form = re.sub('(?<=[^ʦʣszr]ʲ)$', 'e', form)
        form = re.sub('(?<=dzʲ)$', 'e', form)
        form = re.sub('(?<=[ʧʤ])$', 'e', form)
        form = re.sub('(?<=[mnɲŋ]r)$', 'e', form)
        form = re.sub(r'([mɲŋl]n+)$', r'\1e', form)

        #Excepted: two of the same consonant
        form = re.sub(rf'((?<![{CONSONANTS}])[ptkbdɡfθsʃβvðzʒrlʎjwmnɲŋ])\1e$', r'\1\1', form)

        #Excepted: /ts, ps, bs/
        form = re.sub(r'([tpb])se$', r'\1s', form)

        return form
    word.transform(ResolveFinalClusters, description='Resolve word-final clusters by inserting /e/')


    #Syllable-final /k/ > /x/
    #word.sub_syl(r'([^k]+)k(?!k)', r'\1x', syl_type='CLOSED', use_context=True, description='Syllable-final /k/ > /x/')
    #word.sub(r'^(.*[^ŋk])k(?![ˈaeɛəioɔuk])', r'\1x', description='Syllable-final /k/ > /x/')

    #Loss of intervocalic /v/ or /β/ adjacent to rounded vowel
    word.multisub(
        patterns=[r'(?<=[oɔuy])(ː)?v(?=[aɛeioɔuyjw])', '(?<=[aɛeioɔuyjw])(ː)?[βv](?=ˈ?[oɔuy])'],
        repls=[r'\1', r'\1'],
        description='Loss of intervocalic /v/ adjacent to rounded vowel'
    )

    # /o, ɔ/ raise to /u, o/ before palatals
    word.multisub(
        patterns=['o(?=[jɲʎʣʦʃʒ]|[td][sz]ʲ)', 'ɔ(?=[jɲʎʣʦʃʒ]|[td][sz]ʲ)'],
        repls=['u', 'o'],
        description='/o, ɔ/ raise to /u, o/ before palatals'
    )
    #/oj/ > /uj/ (unsure, but necessary for ploja > FR pluie / CA pluja, wˈojto > CA vuit)
    #word.sub('oj', 'uj', description='/oj/ > /uj/', uncertain=True)

    #Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['mr', 'nr', 'ŋr'],
        repls=['mbr', 'ndr', 'ŋɡr'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    #Fortition of /j/ > /ʝ/ word initially, or medially when preceded by certain consonants, then > /ʤ/
    word.multisub(
        patterns=['^j', '(?<=[aeɛəioɔu][rlʎjmnɲŋ])j', 'ʝ(?!$)'],
        repls=['ʝ', 'ʝ', 'ʤ'],
        description='Palatal fortition: /j/ > /ʝ/ > /ʤ/'
    )

    #De-geminate obstruents word-finally
    #word.sub(r'([^ln]ʲ?)\1$', r'\1', description='De-geminate consonants word-finally')
    #word.transform(degeminate, phones=['p', 't', 'c', 'k', 'b', 'd', 'ɡ', 'ʦʲ', 'ʣʲ', 'sʲ', 'zʲ'], description='De-geminate consonants')

    # /ɔ/ raises to /o/ when /i/ follows in next syllable (not <dormir> -- presumably max 1 consonant)
    if not word.in_region(Occitania):
        word.sub(fr'ɔ(?=[{CONSONANTS}]ˈ?i)', 'o', description='/ɔ/ raises to /o/ when /i/ follows in next syllable')

    return word


def GalloRhaetian(word, **kwargs):
    word.set_stage('Gallo-Rhaetian')

    #Nasal assimilation: /mn/ > /mm/
    word.sub('mn', 'mm', description='Nasal assimilation: /mn/ > /mm/')

    #/j/ > /ç/ word finally after /i/
    word.sub(r'([ie]ː?)j$', r'\1ç', description='/j/ > /ç/ word finally after /i/')

    # #/b/ > /β/ postvocalically, except before stressed back vowels
    #word.sub('(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])', 'β', description='/b/ > /β/ intervocalically')
    word.sub('(?<=[aeɛəioɔujwː])b(?![lbp])', 'v', description='/b/ > /v/ postvocalically')

    # #Second lenition: intervocalic /b/ > /β/
    # word.multisub(
    #     patterns=[

    #         #/b/ > /β/ intervocalically, except before stressed back vowels
    #         '(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])',
    #     ],
    #     repls=['β'],
    #     description='Gallo-Romance second lenition: /b/ > /β/'
    # )

    # Voiced stops devoice word-finally
    word.multisub(
        patterns=['b+$', 'd+$', 'ɡ+$', 'v+$', 'ð+$', 'z+$', 'ɣ+$', 'ʤ+$'],
        repls=['p', 't', 'k', 'f', 'θ', 's', 'x', 'ʧ'],
        description='Final obstruent devoicing'
    )

    #Final /k/ > /c/
    word.sub('(?<![nŋk])k$', 'c', description='Final /k/ > /c/')

    #Palatalization: /ka, ɡa/ > /ca, ɟa/
    word.multisub(
        patterns=['k+(?=ˈ?a)', '^ɡ+(?=ˈ?a)', 'ɡ+(?=ˈ?a)'],
        repls=['c', 'ɟ', 'j'],
        description='Velar palatalization before /a/: /ka, ɡa/ > /ca, ɟa, ja/'
    )

    return word


GalloRoman = Lect(
    name = "Gallo-Roman",
    ancestor = ProtoWesternRomance,
    innovations = [GalloRomance]
)
