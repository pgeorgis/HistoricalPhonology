import os
import re
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)
from phonUtils.phonTransforms import finalDevoicing, degeminate
from histphon.reconstruction import Lect, Region
from histphon.constants import vowels, consonants, obstruents, sonorants
from datasets.Romance.transforms.ItaloWesternRomance import ProtoWesternRomance, Italy

def GalloRomance(word, regions=[], **kwargs):
    word.set_stage('Gallo-Romance')

    #Lengthening of vowels in stressed, open syllables, unless followed by an obstruent + another consonant
    word.sub_syl(rf'ˈ([aeɛioɔu])', r'ˈ\1ː',
                 exception=[rf'ː([{obstruents}])(?!\1)[{consonants}]'],
                 use_context=True,
                 syl_type='OPEN',
                 illegal_onset=[r'[mn][rl]'],
                 g_open=False,
                 description='Lengthening of vowels in stressed, open syllables')

    #Diphthongization of /ɛ/ and /ɔ/ in stressed, open syllables
    word.multisub(
        patterns=['(?<![rj])ˈɛ', '(?<![rvw])ˈɔ'],
        repls=['jˈe', 'wˈo'],
        syl_type='OPEN',
        illegal_onset=['dz'],
        description='Diphthongization: /ɛ, ɔ/ > /je, wo/ in stressed, open syllables'
    )

    #Diphthongization of /ɛ/ and /ɔ/ before palatal consonants in closed syllables
    word.sub_syl('ˈɛ(?=[jʃʒʎ])', 'jˈe', syl_type='CLOSED', g_open=False, description='Diphthongization: /ɛ, ɔ/ > /je, wo/ before palatal consonants in closed syllables')
    word.sub_syl('ˈɔ(?=[jʃʒʎ])', 'wˈo', syl_type='CLOSED', g_open=False, description='Diphthongization: /ɛ, ɔ/ > /je, wo/ before palatal consonants in closed syllables')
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
    if 'Liguria' not in regions:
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
        form = re.sub('(?<=[mɲŋ]n)$', 'e', form)

        #Excepted: two of the same consonant
        form = re.sub(r'([ptkbdɡfθsʃβvðzʒrlʎjwmnɲŋ])\1e$', r'\1\1', form)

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
    if 'Occitania' not in regions:
        word.sub(fr'ɔ(?=[{consonants}]ˈ?i)', 'o', description='/ɔ/ raises to /o/ when /i/ follows in next syllable')

    return word

def OccitanoRomance(word, **kwargs):
    word.set_stage('Occitano-Romance')

    #Palatal fortition: Intervocalic /j/ > /ʝ/
    # word.sub(r'([aeɛəioɔu]ː?)j(?=ˈ?[aeɛəioɔu])', r'\1ʝ', description='Fortition: Intervocalic /j/ > /ʝ/')
    # word.sub('ç', 'ʧ')
    word.multisub(
        patterns=[r'([aeɛəioɔu]ː?)j(?=ˈ?[aeɛəioɔu])', 'ç', 'ʝ'],
        repls=[r'\1ʝ', 'ʧ', 'ʤ'],
        description='Palatal fortition: /ç, ʝ, j/ > /ʧ, ʤ, ʝ/'
    )

    #Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ/
    word.multisub(
        patterns=['(?<!^)jˈe(?!j)', 'wˈo'],
        repls=['ˈɛ', 'ˈɔ'],
        description='Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ/'
    )

    #Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of Gallo-Romance vowel length')

    #Fortition: /ʝ, x, θ/ > /ʤ, k, t/
    word.multisub(
        patterns=['ʝ', 'x', 'θ', 'j$'],
        repls=['ʤ', 'k', 't', 'ʤ'],
        description='Fortition: /ʝ~j, x, θ/ > /ʤ, k, t/'
    )

    #Vowel raising before palatals
    word.multisub(
        patterns=[
            #'ˈ[eɛ](?=[jʎɲʧʤ])',
            'ˈ[oɔ](?=[jʎɲʧʤ])'],
        repls=[
            #'ˈi',
            'ˈu'],
        #description='Stressed mid vowels raise before palatals: /ε~e, ɔ~o/ > /i, u/'
        description='Stressed /ɔ~o/ raise to /u/ before palatals'
    )

    #/ʤ, ʧ/ > /ʃ, ʒ/ in syllable onset
    word.multisub(
        patterns=[r'(^|[^ʧʤ])ʧ(?=[ˈaeɛəioɔu])', r'(^|[^ʧʤ])ʤ(?=[ˈaeɛəioɔu])'],
        repls=[r'\1ʃ', r'\1ʒ'],
        description='Spirantization: /ʧ, ʤ/ > /ʃ, ʒ/ in syllable onset'
    )

    #De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'c', 'k', 'b', 'd', 'ɡ', 'ʤ', 'ʦʲ', 'sʲ', 'zʲ'], description='De-geminate consonants')

    #/jˈe/ > /jˈɛ/
    word.sub('jˈe', 'jˈɛ', description='/jˈe/ > /jˈɛ/')

    #/ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    # Emergence of new geminate consonants from <tm>, <tn>, <tll>
    word.sub(r't([mnʎ])', r'\1\1', description='Emergence of new geminate consonants from <tm>, <tn>, <tll>')

    #/sʲ, zʲ/ > /js, jz/
    word.sub(r'(?<![ptkbdɡβðɣ])([sz])ʲ', r'j\1', description='/sʲ, zʲ/ > /js, jz/')

    #Merger of /ð/ with /ʣ/
    word.sub('ð', 'ʣ', description='Merger of /ð/ with /ʣ/')

    #Palatalized labials become affricates /bʲ, vʲ/ > /ʤ/ word-medially and finally
    word.multisub(
        patterns=['(?<=[aeɛəioɔu])[bv]ʲ(?=ˈ?[aeɛəioɔu]|$)'],
        repls=['ʤ'],
        description='Palatalized labials become affricates /bʲ, vʲ/ > /ʤ/ word-medially and finally'
    )

    #/zʲ/ > /rʲ/ > /jr/
    #word.sub('zʲ', 'jr', description='/zʲ/ > /rʲ/ > /jr/')
    word.sub('(?<![ptkbdɡβðɣ])jz(?!$)', 'jr', description='/jz/ > /jr/')

    #Loss of palatalization elsewhere
    word.multisub(
        patterns=[r'^(.{1})ʲ', 'ʲ$', '(?<![ʦʣsz])ʲ'],
        repls=[r'\1', '', 'j'],
        description='Loss of remaining palatalization'
    )

    #Metathesis of /j/ and vowel before /r/: /Vjr/ > /jVr/
    #word.sub(r'(ˈ?[aeɛəoɔu])(ː)?jr', r'j\1\2r', description='Metathesis of /j/ and vowel before /r/: /Vjr/ > /jVr/')


    #Word-final /v, f/ > /w/
    word.sub('[vf]$', 'w', description='Word-final /v/ > /w/')
    word.sub_syl(r'([ei])[β]$', r'\1w', syl_type='CLOSED', illegal_onset=[r'[βðɣ][rɾ]'], description='/β/ > /w/ in syllable coda following /e, i/')

    #/e/-epenthesis after word-final /Cr/
    word.sub('(?<=[^ˈaeɛəioɔuwr]r)$', 'e', description='/e/-epenthesis after word-final /Cr/ > /Crə/')

    #Word-final /je/ > /i/
    word.sub('je$', 'i', description='Word-final /je/ > /Ci/')

    #/r/ > /ɾ/ when not geminate, word-initial, or after /l, n, s/
    word.multisub(
        patterns=['(?<=[lns])r', '^r', '(?<!r)r(?!r)', 'rr'],
        repls=['rr', 'rr', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial, in coda, or after /l, n, s/'
    )
    #/r/ in coda
    word.sub_syl('(?<=[aeɛəioɔuw])ɾ(?!j)', 'r', syl_type='CLOSED', use_context=True, description='/r/ > /ɾ/ when not geminate, word-initial, in coda, or after /l, n, s/')

    #Voiced stops merged with voiced fricatives
    #Voiced stops: after a pause (word initially in isolation) or nasal
    #Voiced fricatives: elsewhere
    #word.transform(intervocalic_lenition, targets=['b', 'd', 'ɡ'], lenited=['β', 'ð', 'ɣ'], description='Voiced stops merged with voiced fricatives')
    word.multisub(
        patterns=['(?<=[aeɛəioɔuwjlrɾ])b(?=ˈ?[aeɛəioɔuwjrɾl])', '(?<=[aeɛəioɔuwjrɾ])d(?=ˈ?[aeɛəioɔuwjrɾl])', '(?<=[aeɛəioɔuwjlrɾ])ɡ(?=ˈ?[aeɛəioɔuwjrɾl])'],
        repls=['β', 'ð', 'ɣ'],
        description='Voiced stops merged with voiced fricatives intervocalically'
    )

    #Lenition of /ð/ > /j/ before /r/ in syllable coda
    word.sub_syl(r'ð(?=[rɾ])', r'j', syl_type='CLOSED', use_context=True, illegal_onset=['ð[rɾ]'], description='Lenition of /ð/ > /j/ before /r/ in syllable coda')

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing') #'ʤ'

    return word

def OccitanoRomance2Catalan(word, **kwargs):

    word.set_stage('Catalan')

    #/c/ > /k/
    word.sub('c', 'k')

    #Metathesis of /r/: /C(r)VCrV/ > /CrVCV/ (copied from Sardinian, plus schwa)
    word.sub(r'([ptkf])(r)?(ˈ)?([aeɛəioɔu])r([ptkβfvszʃʒɣ])(ˈ?)([aeɛəioɔu])', r'\1ɾ\3\4\5\6\7', description='Metathesis of /r/: /C(ɾ)VrCV/ > /CɾVCV/')

    # Loss of palatalization on sibilants /ʦʲ, ʣʲ, sʲ, zʲ/
    word.sub(r'([ʦʣsz])ʲ', r'\1', description='Loss of palatalization on sibilants /ʦʲ, ʣʲ, sʲ, zʲ/')

    #Vowel raising adjacent to palatal sibilants
    word.multisub(
        patterns=['ˈo(?=[ʦʣʃ])', 'ˈe(?=[ʦʣʃ])', '(?<=[ʦʣʃ])[oɔ](?!$)', '(?<=[ʦʣʃ])[eɛ](?!$)'], #not ɲʎ
        repls=['ˈu', 'ˈi', 'u', 'i'],
        description='Vowel raising adjacent to palatal sibilants')

    #Intertonic /e, o/ raise to /i, u/
    word.multisub(
        patterns=[r'([aeɛioɔu].*[^ˈ])e([^̯].*[aeɛioɔu])', r'([aeɛioɔu].*[^ˈ])o([^̯].*[aeɛioɔu])'],
        repls=[r'\1i\2', r'\1u\2'],
        description='Intertonic /e, o/ raise to /i, u/'
    )

    #Word-initial /w/ > /β/ (e.g. <vuit>)
    word.sub('^w', 'β', description='Word-initial /w/ > /β/')

    #Betacism: /v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aeɛioɔujwrl])b', '^β'],
        repls=['b', 'β', 'b'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #Simplify triphthongs (middle vowel deleted, first glide vocalizes, as in French)
    word.multisub(
        patterns=['jˈɛj', 'wˈuj'],
        repls=['ˈi', 'ˈuj'],
        description='Triphthong simplification: /jɛj, wuj/ > /i, uj/'
    )

    #Deletion of /j/ before /r/
    word.sub(r'j([rɾ])', r'\1', description='Deletion of /j/ before /r/')

    #Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )

    #Nasal place assimilation: /n/ > /ɲ/ before /ʒ/
    word.sub('nʒ', 'ɲʒ', description='Nasal place assimilation: /n/ > /ɲ/ before /ʒ/')

    #Word-initial /l/ > /ʎ/
    word.sub('^l', 'ʎ', description='Word-initial /l/ > /ʎ/')

    #Deletion of certain word-final consonants
    word.multisub(
        patterns=[r'(?<=[aeɛəioɔu])[nr]$', r'([mnŋ])([ptk])$'],
        repls=['', r'\1'],
        description='Deletion of certain word-final consonants'
    )

    #/aw/ > /ɔ/
    word.sub('aw', 'ɔ', description='/aw/ > /ɔ/')

    #/β/ > /w/ before /l/
    word.sub('β(?=l)', 'w', description='/β/ > /w/ before /l/')

    #Geminate /ʣʣ/ > /ʣ/

    #/ʦ, ʣ/ > /w/ in syllable coda, post-vocalically
    word.sub_syl('(?<=[aeɛəioɔu])[ʦʣ](?=$|[^ʦʣ])', 'w', syl_type='CLOSED', use_context=True, description='/ʣ, ʦ/ > /w/ in post-vocalic syllable coda')
    word.sub('ʦ', 's', description='/ʦ/ > /s/ elsewhere')
    #Single /ʣ/ deletes intervocalically
    word.sub('ʣ(?=ˈ)', 'w', description='/ʣ/ > /w/ in stressed syllables')
    word.sub('(?<=[aeɛəioɔu])ʣ(?=ˈ?[aeɛəioɔu])', '', description='/ʣ/ deletes intervocalically')
    word.sub('(?<=[aeɛəioɔu])w(?=ˈ?[aeɛəioɔu])', '', description='/w/ deletes intervocalically')

    #De-geminate /ʣ/
    word.transform(degeminate, phones=['ʣ'], description='De-geminate /ʣ/')

    #Resolution of hiatus
    word.multisub(
        patterns=[r'[eə](ˈ)?u'],
        repls=[r'\1o'],
        description='Resolution of hiatus'
    )

    #Word-final /v/ > /w/
    word.sub('v$', 'w', description='Word-final /v/ > /w/')

    #/uw/ > /ew/ (dissimilation?)
    word.sub('uw', 'ɛw')

    #Chain vowel shift: stressed /e/ > /ə/ (not word initially), /ɛ/ > /e/, stressed /ə/ > /ɛ/
    #preserve /ɛ/ before certain consonants, /l, w, ŋ/, /r/ + vowel or coronal consonant or /m/
    word.sub(r'(.+)ˈe(?!j)', r'\1ˈə', description='Chain vowel shift: /e/ > /ə/')
    word.sub('ɛ(?![lwŋ]|r(ˈ?[aeɛəioɔu]|[tdnszm]))', 'e', description='Chain vowel shift: /ɛ/ > /e/')
    word.sub('ˈə', 'ˈɛ', description='Chain vowel shift: stressed /ə/ > /ɛ/')

    #/ɛ/ raises to /e/ after /ʎ/, unless followed by any of the conditioning contexts for /ɛ/, listed above
    word.sub(r'ʎ(ˈ)?ɛ(?![lwŋ]|r(ˈ?[aeɛəioɔu]|[tdnsz]))', r'ʎ\1e', description='Chain vowel shift: /ɛ/ raises to /e/ after /ʎ/')

    #/js/ > /ʃ/
    word.sub('js', 'ʃ', description='/js/ > /ʃ/')

    #Unstressed vowel reduction
    word.multisub(
        patterns=[r'(?<!ˈ)[aeɛ]', r'(?<!ˈ)[oɔ]'],
        repls=['ə', 'u'],
        description='Unstressed vowel reduction: /a, e, ɛ, o, ɔ/ > /ə, u/'
    )

    return word

def Old2ModernOccitan(word, **kwargs):

    word.set_stage('Occitan')

    #Spirantization: /ʦʲ, ʣʲ, nʣ/ > /s, z, ʒ/ in syllable onset
    word.multisub(
        patterns=['ʦʲ(?=[ˈaeɛəioɔu])', 'nʣʲ?(?=[ˈaeɛəioɔu])', 'ʣʲ(?=[ˈaeɛəioɔu])'],
        repls=['s', 'nʒ', 'z'], #'ʃ', 'ʒ'],
        description='Spirantization: /ʦʲ, ʣʲ, nʣ/ > /s, z, ʒ/ in syllable onset'
    )

    #/zʲ/ merged with /z/
    word.sub('zʲ', 'z', description='/zʲ/ merged with /z/')

    #/ʣ/ merged with /ʦ/, then with /s/ in syllable onset, then \
    word.sub('ʣ', 'ʦ', description='/ʣ/ merged with /ʦ/')
    word.sub_syl('^ʦ', 's', syl_type='ALL', description='/ʦ/ > /s/ in syllable onset')

    #/kwa, ɡwa/ > /ka, ɡa/
    word.sub('(?<=[kɡ])w(?=ˈ?a)', '', description='/kwa, ɡwa/ > /ka, ɡa/')

    #/β/ > /w/ before /l/ and deletes after /w/
    word.sub('β(?=l)', 'w', description='/β/ > /w/ before /l/')
    word.sub('wβ', 'w', description='/β/ deletes after /w/')

    #/jt/ > /ʧ/
    word.sub('jt', 'ʧ', description='/jt/ > /ʧ/')

    #/l/ > /w/ in syllable coda after back vowels
    word.sub_syl(r'(?<=[aoɔu])l(?!l)', 'w', syl_type='CLOSED', use_context=True, description='/l/ > /w/ in syllable coda after back vowels')

    #/ow/ > /o/
    word.sub('ow', 'o', description='/ow/ > /o/')

    #Fronting: /wˈu, u/ > /ɥɛ, y/
    word.multisub([r'w(ˈ)?u', 'u'], [r'ɥ\1ɛ', 'y'], description='Fronting: /wˈu, u/ > /ɥɛ, y/')

    #/o/ > /u/
    word.sub('o', 'u', description='/o/ > /u/')

    #Diphthongization of stressed vowels before certain palatals (not /ɲ/)
    #Back vowels /ɔ, o/ diphthongize everywhere, front vowels /y, i, ɛ/ diphthongize only in closed syllables (seemingly)
    word.sub_syl(r'(?<![wjɥɣjʎʃʒc])ˈ[ɛ](?=[ʎʧʤʃʒc]|.+ʲ)', 'jˈɛ', syl_type='CLOSED', description='Diphthongization of stressed vowels before palatals')
    word.sub(r'(?<![wjɥɣjʎʃʒc])ˈ[ɔouy](?=[jʎʃʒc]|.+ʲ)', 'ɥˈɛ', description='Diphthongization of stressed vowels before palatals')

    #/c/ > /k/
    word.sub('c', 'k')

    #Deletion of certain word-final consonants
    word.multisub(
        patterns=[r'([aeɛioɔuyr])[rn]$', r'([mnŋ])[t]$'],
        repls=[r'\1', r'\1'],
        description='Deletion of certain word-final consonants'
    )

    #Depalatalization of /ʎ/ in syllable coda
    word.sub_syl('(?<!^)ʎ', 'l', syl_type='CLOSED', description='Depalatalization of /ʎ/ in syllable coda')
    word.sub_syl('(?<!^)ɲ(?!$)', 'n', syl_type='CLOSED', use_context=True, description='Depalatalization of /ɲ/ in word-medial syllable coda')

    # Stressed /e/ lowers to /ɛ/ before single, non-dorsal sonorants in closed syllables
    word.sub_syl(rf'ˈe(?=[{sonorants}])', 'ˈɛ',
                 syl_type='CLOSED',
                 exception=[r'ˈɛ[jʎɲŋ]', r'ˈɛll'],
                 description='Stressed /e/ lowers to /ɛ/ before single sonorants')

    #Degemination of /l, n/
    word.transform(degeminate, phones=['l', 'n'], description='Degemination of /l, n/')

    #Unstressed vowel reduction
    word.multisub(
        patterns=[r'(?<!ˈ)ɛ', r'(?<!ˈ)[oɔ]'],
        repls=['e', 'u'],
        description='Unstressed vowel reduction: /e, ɛ, o, ɔ/ > /e, u/'
    )
    word.sub(r'(?<!ˈ)a$', 'ɔ', description='Word-final unstressed /a/ > /ɔ/')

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

def OilArpitan(word, **kwargs):
    word.set_stage('Oïl-Arpitan')

    #Certain personal pronouns lose stress/become unstressed
    if word.pos == 'PRON':
        word.multisub(
            patterns=[
                r'^(.)ˈos$', # <nous>, <vous>
                r'^ʤˈ' # <je>
                ],
            repls=[r'\1os', 'ʤ'],
            description='Certain personal pronouns lose stress'
        )

    # Palatal consonant causes following stressed /e/ in open syllable to raise to /i/
    word.sub_syl(r'([ʣʦʤʧʒʃɲʎ]|.ʲ)ˈ[eɛ]', r'\1ˈi', syl_type='OPEN', description='/e/ raises to /i/ in open syllables after palatal consonant')

    # lenition of final postvocalic coronal stops
    # /t, c/ > /θ, x, ç/ word finally
    word.multisub(
        patterns=[r'([ieɛy]ː?)c$', 'c$', r'([aeɛioɔuyw]ː?)t$'], #[aoɔuw]c$
        repls=[r'\1ç', 'x', r'\1θ'],
        description='Lenition of final postvocalic coronal stops: /t, c/ > /θ, x, ç/'
    )

    #Second lenition: intervocalic /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/
    word.multisub(
        patterns=[
            #/ð/ > ∅ between vowels, or between a vowel and a glide or liquid
            '(?<=[aeɛəioɔuwː])ð(?=ˈ?[aeɛəioɔujwrl])',

            #/ð/ > /j/ following obstruents, and followed by a vowel
            '(?<=[^lrnmŋɲjw])ð(?=ˈ?[aeɛəioɔu])',

            #/ɡ/ > /ɣ/ intervocalically (+ liquids/glides), except before stressed back vowels
            '(?<=[aeɛəioɔujwrlː])ɡ(?=[aeɛəioɔujwrl]|ˈ[eɛi])',

            #/d/ > /ð/ intervocalically, except before stressed /a, o/
            '(?<=[aeɛəioɔuwrː])d(?=[aeɛəioɔujwrl]|ˈ[eɛiu])',

            #/b/ > /β/ intervocalically, except before stressed back vowels
            #'(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])',
        ],
        repls=['', 'j', 'ɣ', 'ð'], #'β'],
        exception=[r'[rl][jɣðβ][rl]'],
        description='Gallo-Romance second lenition: /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/'
    )

    #/ʧr, ʤr/ > /tr, dr/ (e.g. plaindre, naître, tordre, vaincre)
    word.multisub(
        patterns=['ʧr', 'ʤr'],
        repls=['tr', 'dr'],
        description='/ʧr, ʤr/ > /tr, dr/'
    )

    #Fortition: /ʝ/ > /ʤ/
    word.sub('ʝ', 'ʤ', description='Fortition: /ʝ/ > /ʤ/')

    #/ɔ/ raised to /o/ before /β/
    word.sub('ɔ(?=[βv])', 'o', description='/ɔ/ raised to /o/ before /β~v/')

    #/β/ > /w/ in syllable coda
    word.sub_syl('(?<=[aeɛəioɔu])β(?![jr])', 'w', syl_type='CLOSED', illegal_onset=[r'[βðɣ][rl]'], use_context=True, description='/β/ > /w/ in syllable coda')

    #/β/ > /v/, except after /r, l/ (or all consonants?) > /b/
    word.multisub(
        patterns=['(?<=[rl])β', 'β'],
        repls=['b', 'v'],
        description='/β/ > /v/'
    )

    # /c, ɟ/ > /j/ when preceded by a consonant
    # /c/ > /k/ word finally
    # /c, ɟ/ > /ʧ, ʤ/ elsewhere
    #word.sub('(?<=[^aeɛəioɔu])[cɟ]', 'j', description='/c, ɟ/ > /j/ when preceded by a consonant')
    word.multisub(
        patterns=['cc$', 'c$'],
        repls=['kk', 'k'],
        description='/c/ > /k/ word finally'
    )
    word.multisub(
        patterns=['(?<=w)[cɟ]'],
        repls=['j'],
        description='Palatal lenition /c, ɟ/ > /j/ after /w/'
    )
    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['ʧ', 'ʤ'],
        description='Palatal spirantization: /c, ɟ/ > /ʧ, ʤ/'
    )

    #/ŋk/ reduces to /ŋ/
    word.sub('(?<!i)ŋk$', 'ŋ', description='Final /ŋk/ reduces to /ŋ/')

    #/aw/ > /ɔ/ (later lengthened before /v, z/)
    word.sub('aw', 'ɔ', description='/aw/ > /ɔ/')

    #/w/ > /v/ in syllable coda
    word.sub_syl('w$', 'v', syl_type='CLOSED', g_open=False, description='/w/ > /v/ in syllable coda')

    #Palatalization spreading
    #/jC/ > /jCʲ/
    word.sub('(?<=j[ptkbdɡfvθðshvzrlmnŋ])', 'ʲ', description='Palatalization spreading: /jC/ > /jCʲ/')

    #Palatalization spreading: /VCʲ/ > /VjCʲ/
    #/j/ ejected onto end of preceding Gallo-Roman open syllable (marked by long vowel) when preceding a palatalized consonant, unless the preceding syllable onset already has /j/ or another palatal
    word.sub(r'(^|[^j])(ˈ?[aeɛoɔu]ː)(?=.ʲ)', r'\1\2j', exception=[r'[jʎɲʧʤ]ˈ?([aeɛəioɔu]ː?)+j(.ʲ|ʎ)'], description='Palatalization spreading: /VCʲ/ > /VjCʲ/')

    #Single (but not double) /ʦʲ, ʣʲ/ always (not only after long vowels) eject a preceding /j/ (unless preceded by a palatal)
    word.sub(r'([aeɛəioɔu]ː?)([ʦʣ])ʲ(?!\2)', r'\1j\2ʲ', exception=[r'[jʎɲʧʤ]ˈ?[aeɛəioɔu]ː?j[ʦʣ]'], description='Palatalization spreading: /ʦʲ, ʣʲ/ eject /j/ onto preceding syllable')

    #Resulting /jʦʲ/ simplifies to /js/
    word.sub('jʦʲ', 'js', description='/jʦʲ/ simplifies to /js/')

    #Simplify triphthongs (middle vowel deleted, first glide vocalizes)
    word.multisub(
        patterns=['jˈej', 'wˈuj'],
        repls=['ˈi', 'ˈuj'],
        description='Triphthong simplification: /jej, wuj/ > /i, uj/'
    )

    #/ɛj, je/ raised and simplified to /i, iː/ before palatals (unsure - also /je/ ?)
    word.multisub(
        patterns=[r'ɛ(ː?)j(?=[ʦʣʧʤ]|.ʲ)', r'j(ˈ)?e(ː)?(?=[ʦʣʧʤ]|.ʲ)'],
        repls=[r'i\1', r'\1i\2'],
        description='/ɛj, je/ raised and simplified to /i/ before palatals',
        uncertain=True
    )

    #Metathesis of /j/ and /a/ before /rʲ/: /ajrʲ/ > /jarʲ/
    word.sub(r'(ˈ)?a(ː)?jrʲ', r'j\1a\2rʲ', description='Metathesis of /aj/ before /rʲ/: /ajrʲ/ > /jarʲ/')

    #Word medial palatalized labials become affricates
    #/pʲ, fʲ/ > /ʧ/
    #/bʲ, vʲ/ > /ʤ/
    #/mʲ/ > /nʤ/
    word.multisub(
        patterns=['(?<=.)[pf][jʲ](?=.+)', '(?<=.)[bv][jʲ](?=.+)', '(?<=.)m[jʲ](?=.+)'],
        repls=['ʧ', 'ʤ', 'nʤ'],
        description='Word medial palatalized labials become affricates: /pʲ~fʲ, bʲ~vʲ, mʲ/ > /ʧ, ʤ, nʤ/'
    )

    #Bartsch's law: /j/ ejected onto beginning of following late open syllable (indicated by long vowel) with stressed /a/
    word.multisub(
        patterns=[r'([tkdɡʦʣfvθðszr]ʲ)ˈaː', r'([ʧʤ])ˈaː'],
        repls=[r'\1jˈɛː']*2,
        description="Bartsch's law: /Cʲaː/ > /Cʲjæː/ > /Cʲjɛː/"
    )

    #Lenition of velar fricative /ɣ/ > /j/ intervocalically after non-back vowels
    word.multisub(
        patterns=[r'([aeɛəiy]ː?)ɣ(?=[rwl][ˈaeɛəiy])', r'([aeɛəiy]ː?)ɣ(?=ˈ?[aeɛəiy])'],
        repls=[r'\1j', r'\1j'],
        description='Lenition of velar fricative /ɣ/ > /j/ or even elision intervocalically after non-back vowels'
    )
    #/v/ also weakens to /j/ before another obstruent
    word.sub('v(?=[pbtdkɡfvszʃʒh])', 'j', description='/v/ weakens to /j/ before another obstruent', uncertain=True)


    #Other patalized consonants lose palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    #Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of Gallo-Romance vowel length')

    #/ɔ/ lengthened to /ɔː/ before /v, z/ (or all voiced fricatives?)
    word.sub('ɔ(?=[vðzʒɣ])', 'ɔː', description='/ɔ/ lengthened before voiced fricatives')

    #/j/ inserted between /i/ and /a/ in hiatus
    word.sub(r'i(ː)?(ˈ)?a', r'i\1j\2a', description='/j/ inserted between /i/ and /a/ in hiatus', uncertain=True)

    #Second unstressed vowel loss: loss of intertonic (unstressed and in an interior syllable) vowels
    word.sub(r'([aeɛəioɔu].*[^ˈ])([aeɛəioɔu])([^̯].*[aeɛəioɔu])', r'\1\3', exception=[r'[^ˈaeɛioɔu̯ːwj]{4,}'], description='Second intertonic vowel loss')

    #Diphthongization of /e, o, a/ > /ej, ow, ae̯/ in stressed, open syllables, not followed by a palatal sound or glide
    word.multisub(
        patterns=[
            r'ˈeː?(?=[^mnɲŋʎjʃʒʧʤʣʦw][aeɛəioɔur]|$)',
            r'ˈoː?(?=[^mnɲŋʎjʃʒʧʤʣʦwv][aeɛəioɔur]|$)',
            r'ˈaː?(?=[^mnɲŋʎjʃʒʧʤʣʦw][aeɛəioɔur]|$)'
        ],
        repls=[r'ˈej', r'ˈow', r'ˈae̯'],
        syl_type='OPEN',
        use_context=True,
        illegal_onset=[r'[bdɡβðɣmn]r'],
        exception=['jˈej', 'wˈow'], #e.g. pied, œuvre
        description='Diphthongization of /e, o, a/ > /ej, ow, ae̯/ in stressed, open syllables, not followed by a palatal sound or glide'
    )

    #The same diphthongization of /e, o/ > /ej, ow/ occurs in words ending in a single consonant (except nasals, palatals, glides)
    #also not with /os/, which derives from plurals
    word.multisub(
        patterns=[r'(?<!j)ˈe([^mnɲŋʎjʃʒʧʤʣʦwˈaeɛəioɔuy])$', r'(?<!w)ˈo([^smnɲŋʎjʃʒʧʤʣʦwˈaeɛəioɔuy])$'],
        repls=[r'ˈej\1', r'ˈow\1'],
        description='Diphthongization of /e, o/ > /ej, ow/ in words ending in a single consonant'
    )

    #/a/ > /ɑ/ before /s/ in tonic and pretonic syllables
    word.multisub(
        patterns=['ˈas', 'as(?=.*ˈ)'],
        repls=['ˈɑs', 'ɑs'],
        description='/a/ > /ɑ/ before /s/'
    )

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ʒ'], description='Final obstruent devoicing')

    #Loss of unstressed post-tonic /o/ (usually from Latin accusative plural /osː/) (unsure of timing/placement)
    word.sub(r'(ˈ.+)o', r'\1', description='Loss of unstressed post-tonic /o/')

    #/ɲs, ʎs/ > /ɲts, ʎts/ #e.g. yeux
    word.sub('(?<=[ɲʎ])s', 'ʦ', description='/t/ epenthesis between /ɲ, ʎ/ and /s/')

    #/a, e/ > /aj, ej/ before single nasals, unless preceded by palatal or glide
    word.sub(r'(?<![jʎɲʃʒʧʤʣʦw])ˈ([ae)])(?=[mn][^mn]?.*$)', r'ˈ\1j', exception=[r'j[mn][mn]'], description='/a, e/ > /aj, ej/ before single nasals, unless preceded by palatal or glide')

    #/u/ > /uj/ before /nC/
    word.sub('(?<![jʎɲʃʒʧʤʣʦ])ˈu(?=n[^ˈaeɛəioɔuy])', 'uj', description='/u/ > /uj/ before /nC/')

    #/ɲ, ʎ/ depalatalize to /(j)n, l/ in syllable coda
    word.multisub(
        patterns=[r'(^.*jˈ?[aeɛəioɔu].*)ɲ(.*)$', r'(^.*[aeɛəioɔu].*)ɲ(.*)$', r'(^.*[aeɛəioɔu].*)ʎ(.+)$'],
        repls=[r'\1n\2', r'\1jn\2', r'\1l\2'],
        syl_type='CLOSED',
        description='/ɲ, ʎ/ depalatalize to /(j)n, l/ in syllable coda'
    )

    #/u/ > /uj/ before /NC/ (needed for <point> but unsure still)
    word.sub('u(?=[mnɲŋ][^ˈaeɛəioɔuy]($|[ˈaeɛəioɔuy]))', 'uj', description='/u/ > /uj/ before /NC/', uncertain=True)

    #Vowel nasalization (all rules not yet here)
    word.multisub(
        patterns=[
            #/a(G), e(G), o(G)/ > /ã(G), ẽ(G), õ(G)/ before any nasal
            'a(?=[jw]?[mnɲŋ])',
            'e(?=[jw]?[mnɲŋ])',
            'ɛ(?=[mnɲŋ])',
            'o(?=[jw]?[mnɲŋ])',
            'ɔ(?=[mnɲŋ])',

            #/i, u(G), y/ > /ĩ, ũ(G), ỹ/
            'i(?=[mnɲŋ])',
            'u(?=[jw]?[mnɲŋ])',
            'y(?=[jw]?[mnɲŋ])'],
        repls=['ã', 'ẽ', 'ɛ̃', 'õ', 'ɔ̃', 'ĩ', 'ũ', 'ỹ'],
        description='Vowel nasalization'
    )

    #Nasal vowel shifts in stressed, late closed syllables (Vulgar Latin: CˈVCV, Gallo-Romance: CˈVC) unless preceded by palatal sonorant
    word.multisub(
        patterns=[
            r'(?<![jʎɲ])ˈ[eɛ]̃(?=[ptkbdɡʦʣʧʤfvθðszʃʒlʎrmnɲ]($|[^ˈaeɛəioɔuyn]))',
        ],
        repls=[r'ˈã'],
        syl_type='CLOSED',
        use_context=True,
        description='Nasal vowel shifts in stressed, late closed syllables: /Cɛ̃C, CẽC/ > /CãC/'
    )

    #De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʤ', 's', 'z', 'ʃ', 'ʒ', 'f', 'v', 'm', 'n', 'ɲ', 'l'], description='De-geminate consonants')

    #/ae̯/ > /ɛ/
    word.sub('ae̯', 'ɛ', description='/ae̯/ > /ɛ/')

    #Loss of /s, z/ before another consonant (passing first through /h/), lengthens preceding vowel
    #/s, z/ > /h/ > /ː/
    word.sub('(?<=[aɑeɛəioɔuy])[sz](?=[^ˈaɑeɛəioɔuy])', 'h', description='Pre-consonantal /s, z/ debuccalize to /h/')
    word.sub('(?<=[aɑeɛəioɔuy])h(?=[^ˈaɑeɛəioɔuy])', 'ː', description='Loss of pre-consonantal /h/, lengthens preceding vowel')

    return word

def Oil2FrancoProvencal(word, **kwargs):
    word.set_stage('Franco-Provençal')

    # Hiatus resolution
    word.set_rule(
        patterns=[
            r'([eɛ])(ˈ[eɛ])',
            ],
        repls=[r'\2'],
        description='Hiatus resolution'
    )

    # Postvocalic final /r/ deleted
    word.sub(rf'([{vowels}]ː?)r$', r'\1', description='Postvocalic final /r/ deleted')

    # Loss of dental fricatives  /θ, ð/ in intervocalic and final position with compensatory lengthening
    word.multisub(
        patterns=[rf'([{vowels}])[θð]', rf'([jw])[θð]'],
        repls=[r'\1ː', r'\1'],
        description='Loss of postvocalic dental fricatives /θ, ð/ with compensatory lengthening'
    )

    # Cluster reduction
    word.multisub(
        patterns=['[ðθ]?r[ðθ]?'],
        repls=['r'],
        description='Cluster reduction'
    )

    #/ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʧ', 'ʤ'],
        repls=['s', 'z', 'ʃ', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʧ, ʤ/ > /s, z, ʃ, ʒ/'
    ) #dental?

    # Unstressed final /a/ raises to /i/ adjacent to palatal
    word.sub('([ʃʒ])a$', r'\1i', description='Unstressed final /a/ raises to /i/ adjacent to palatal')

    #Denasalization of nasal vowels in open syllables
    word.sub_syl('̃', '', syl_type='OPEN', description='Denasalization of nasal vowels in open syllables')

    #Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub('̃[nmɲŋ]', '̃', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    # /ã/ > /ɑ̃/
    word.sub('ã', 'ɑ̃')

    #/ũ/ > /õ/ > /ɔ̃/
    word.sub('ũ', 'ɔ̃', description='/ũ/ > /õ/ > /ɔ̃/')

    # /ej, ij/ > /eː/
    word.sub(r'[ei]j', 'eː', description='/ej, ij/ > /eː/')

    # Reversal of /e/ and /ɛ/ (similar to Catalan)
    word.multisub(
        patterns=[r'(.+)ˈe(?!j)',
                  'ɛ(?![wŋ])',
                  'ˈə'
                  ],
        repls=[r'\1ˈə', 'e', 'ˈɛ'],
        description='Reversal of /e/ and /ɛ/'
    )

    # Long vowels /eː, iː, uː/ shortened
    word.sub(r'([eiu])ː', r'\1', description='Long vowels /eː, iː, uː/ shortened')

    # Stressed /al/ > /oː/ before another consonant
    word.sub(fr'ˈal(?=[{consonants}])', 'ˈoː', description='Stressed /al/ > /oː/ before another consonant')

    # /ɔ/ > /ø/ before /r/
    word.sub('ˈɔ(?=r)', 'ˈø', description='/ɔ/ > /ø/ before /r/')

    # Intervocalic /r/ > /ð/
    word.sub(rf'([{vowels}]ː?)[rʁ]+(?=ˈ?[{vowels}])', r'\1ʒ', description='Intervocalic /r/ assibilates to /ʒ/')

    # /ʒ/ > /ð/
    word.sub('ʒ', 'ð')

    #/r/ > /ʁ/
    word.sub('r+', 'ʁ', description='/r/ > /ʁ/')

    # Loss of many final consonants
    word.sub('[tp]?s?$', '', description='Loss of many final consonants')

    return word

def Oil2OldFrench(word, **kwargs):

    #EARLY OLD FRENCH
    #word.set_stage('Early Old French')

    #OLD FRENCH, c. 1100
    word.set_stage('Old French')

    #/u/ > /y/ (except before a nasal + consonant)
    word.sub('u(?!̃?j?[mnɲŋ][^ˈaeɛəioɔuymnɲŋ])', 'y', description='/u/ > /y/')

    #/ɡ/ > /ɣ/ between high(-mid) front vowels
    word.sub('(?<=[iyeɛ])ɡ(?=ˈ?[iyeɛ])', 'ɣ', description='/ɡ/ > /ɣ/ between high(-mid) front vowels')

    # /aː/ > /ɛː/ (not before nasals or palatals)
    word.sub('aː(?![mnɲʎj]|.ʲ)', 'ɛː')

    #Lenition of pre-consonantal /ð, ɣ/ > /j/
    word.sub(r'(?<=[aeɛəioɔuy])[ðɣ](?=[^ˈaeɛəioɔuy]([aeɛəioɔuy]|$))', 'j',
             exception=['jˈ?[aeɛəioɔuy]j'], description='Lenition of pre-consonantal /ð, ɣ/ > /j/')

    #Loss of dental fricatives /θ, ð/
    word.multisub(
        patterns=[
            'a(?=[θð][aeɛioɔuy])',  #where this results in /aV/, /a/ > /ə/ (unless the following vowel is itself /ə/)
            'jˈ?e(?=[θð][aeɛəioɔuy])', #/jeV/ resulting from deleted dental > /ejV/ (unsure but seems to work, e.g. soie)
            r'[eɛ][θð](ˈ?[eɛ])',
            '[θð]'], #deleted elsewhere
        repls=['ə', 'ej', r'\1', ''],
        description='Loss of dental fricatives /θ, ð/ and vowel shifts around deletion'
    )

    #Post-tonic /a/ > /ə/ (not nasal /ã/ nor before approximants #diphthong /aw/)
    word.sub(r'(ˈ.+)a(?![̃wjrlʎ])', r'\1ə', description='Unstressed /a/ > /ə/')

    #/ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    #Final /f, p, k/ deleted before coronals /t, ʦ, s/
    word.sub('[fpk](?=[tʦs]$)', '', description='Final /f, p, k/ deleted before coronals /t, ʦ, s/')

    #Loss of remaining palatal and velar fricatives
    word.sub('[ɣxç]', '', description='Loss of velar fricatives /ɣ, x, ç/')

    #Stressed vowel changes before /r/
    word.sub('ˈɛjr', 'jˈɛr', description='Metathesis: /ɛjr/ > /jɛr/') #as with /ajr/ after palatalization spreading
    word.sub_nsyl(r'(?<!j)(ˈ)?ar$', r'\1er', n_syl=1, op='>', description='/ar/ > /er/ in polysyllabic words')

    #/a/ > /ɛ/ after palatals in countertonic (unstressed) open syllables, not immediately followed by another vowel
    word.sub_syl(r'^([ʃʒʧʤ])a(?![ˈaeɛioɔuy])', r'\1ɛ', syl_type='OPEN', use_context=True, illegal_coda=['f', 'v'], description='/a/ > /ɛ/ after palatals in countertonic open syllables')

    #/ɛ/ raised to /e/ before schwa
    word.sub('ɛə', 'eə', description='/ɛ/ raised to /e/ before schwa')

    #/ij/ > /ej/ word medially
    word.sub(r'i(ː)?j', r'e\1j', description='Lowering of /i/ to /e/ before /j/ word medially', uncertain=True)

    #Resulting hiatus of double vowels simplified
    word.sub(r'([aeɛioɔuy])ˈ?\1', r'\1', description='Simplification of double vowels in hiatus')

    #Insertion of /v/ to break hiatus when V1 is (back) rounded (before other vowels too?)
    word.sub(r'([oɔu])(ˈ?[eɛ])', r'\1v\2', description='Insertion of /v/ to break hiatus when first vowel is rounded')

    #/jɛ/ > /ɛ/ in closed syllables (?)
    word.sub_syl(r'jˈɛ(?!̃)', r'ˈɛ', syl_type='CLOSED', description='/jɛ/ > /ɛ/ in closed syllables')

    #/ej, ow, wo/ > /oj, ew, we/
    word.multisub(
        patterns=[
            'ej(?!ʎ)', #not before /ʎ/, e.g. <oreille>
            'ow', #except before labial consonants?
            '(?<=w)o',
            '(?<=wˈ)o'],
        repls=['oj', 'ew', 'e', 'e'],
        description='Diphthong shifts: /ej, ow, wo/ > /oj, ew, we/'
    )

    #Stressed /a/ > /e/ in open syllables not followed by a palatal
    word.sub('ˈa(?=([^̃jʧʤʣʦɲʎ][ˈaeɛəiouy]|$))', 'ˈe', description='Stressed /a/ > /e/ in open syllables not followed by a palatal')

    #/ɛ/ > /e/ in the final syllable of a word and preceding one of the consonants /p, t, ʦ, ʣ, s, z, r/ that will later be deleted word-finally
    word.sub('ɛ(?=[ptszʦʣr]$)', 'e', description='/ɛ/ > /e/ in final syllables preceding certain consonants')

    #Unstressed /e/ > /ə/ (except before a palatal or /r/?)
    word.sub_syl('(?<!ˈ)[eɛ](?![ːʧʤʦʣjʎɲ]|(r[^ˈaɑeɛəioɔuy]))', 'ə', syl_type='ALL', use_context=True, description='Unstressed /e/ > /ə/')

    #LATE OLD FRENCH, c. 1250–1300
    word.set_stage('Late Old French')

    # Verbal infinitives in /-vrə/ lose the /v/ > /-rə/
    if word.pos == 'VERB':
        word.sub('vrə$', 'rə', description='Verbal infinitives in /-vrə/ > /-rə/')

    #/o/ > /u/ (not when in a diphthong)
    word.sub('o(?=$|[^jw])', 'u', description='/o/ > /u/')

    #Rising diphthongs emerge
    word.set_rule(
        patterns=['yj', 'uj', 'ỹj', 'ũj'],
        repls=['ɥi', 'wi', 'ɥĩ', 'wĩ'],
        description='Rising diphthongs emerge: /yj, ỹj, uj, ũj/ > /ɥi, ɥĩ, wi, wĩ/'
    )

    #Word-final /el/ > /ɛw/ (but not /jel/)
    word.multisub(
        patterns=[r'([^j])ˈel', r'(?<=[^ˈj])el'],
        repls=[r'\1ɛw', 'ɛw'],
        syl_type='CLOSED',
        description='Syllable-final /el/ > /ɛw/',
    )

    #/ew, we/ > /œ/ (blocked if vowel is nasal or if part of triphthong /wew/)
    word.multisub(
        patterns=[r'(?<!w)ˈew', r'w(ˈ)?e(?![̃w])'],
        repls=[r'ˈœ', r'\1œ'],
        description='/ew, we/ > /œ/'
    )

    #/kw, ɡw/ > /k, ɡ/
    word.sub('(?<=[kɡ])w', '', description='/kw, ɡw/ > /k, ɡ/')

    #Final /r/ deleted after /e, ɛ/ in polysyllabic words
    word.sub_nsyl('(?<=[eɛ])r$', '', n_syl=1, op='>', description='Final /r/ deleted after /e/ in polysyllabic words')

    #Word final /rm, rn/ > /r/
    word.sub('(?<=r)[mn]$', '', description='Word final /rm, rn/ > /r/')

    word.sub_nsyl(r'(?<!j)(ˈ)?ar$', r'\1ajr', n_syl=1, op='=', description='/ar/ > /ajr/ in monosyllabic words')

    #/e/ > /ɛ/ in other closed syllables (except before /p, t, s, z, ʦ, ʣ, r/)
    word.sub_syl('e(?=[^ptszʦʣrː])', 'ɛ', syl_type='CLOSED', description='/e/ > /ɛ/ in certain closed syllables')

    #/wẽ/ > /wɛ̃/ > /ɔ̃/
    word.multisub(
        patterns=[r'w(ˈ)?ẽ', r'w(ˈ)?ɛ̃'],
        repls=[r'w\1ɛ̃', r'\1ɔ̃'],
        description='/wẽ/ > /wɛ̃/ > /ɔ̃/'
    )

    #/oj, ɔj/ > /wɛ/
    word.multisub(
        patterns=[r'(ˈ)?oj(?!ʎ)', r'(ˈ)?ɔj(?!ʎ)'],
        repls=[r'w\1ɛ', r'w\1ɛ'],
        description='/oj, ɔj/ > /wɛ/'
    )

    #/ɛl/ > /ɛal/ in closed syllables, but not after glides
    word.multisub(
        patterns=['(?<![jw])ˈɛl', '(?<![jwˈ])ɛl'],
        repls=['ɛal', 'ɛal'],
        description='/ɛl/ > /ɛal/ in closed syllables',
        syl_type='CLOSED'
    )

    #/wɛl/ > /wɛw/ in non-final closed syllables, then /wɛw/ dissimilates to /jɛw/
    word.sub_syl(r'(?<=[wj])(ˈ)?ɛl(?!$)', r'\1ɛw', syl_type='CLOSED', description='/wɛl, jɛl/ > /wɛw, jɛw/ in closed syllables')
    word.sub(r'w(ˈ?[ɛe])w', r'j\1w', description='Dissimilation: /wɛw, wew/ > /jɛw, jew/')

    #/l/ > /w/ in certain closed syllables, then deleted after high vowels
    word.sub(r'ɛal$', r'ɛaw', description='/l/ > /ɫ/ > /w/ in syllable coda')
    word.sub_syl(r'al(?!$)', r'aw', syl_type='CLOSED', use_context=True, description='/l/ > /ɫ/ > /w/ in syllable coda')
    word.sub_syl(r'([ɔoiuy])l', r'\1w', syl_type='CLOSED', description='/l/ > /ɫ/ > /w/ in syllable coda')
    word.sub(r'(?<=[iuy])w', r'', description='/w/ deleted after high vowels')

    #/ɔw/ > /u/
    word.sub('ɔw', 'u', description='/ɔw/ > /u/')

    #Apical /s/ > /z/ intervocalically
    word.sub('(?<=[aeɛioɔuy])s(?=[aeɛioɔuy])', 'z', description='/s/ > /z/ intervocalically')

    #syllable final consonant loss: how to represent? example?

    #Simplification of hiatus and double vowels (except when second vowel is schwa, that is deleted later)
    word.multisub(
        patterns=[r'ɛ(ˈ)?a(?!w)', r'([aeɛəioɔuy]{1})(ˈ)?([aeɛioɔuy])̃', r'([aeɛəioɔuy]{1})(ˈ)?([aeɛioɔuy])(?![jw])'],
        repls=[r'ɛj\1a', r'\2\1̃ː', r'\2\3ː'],
        description='Resolution of hiatus and double vowels'
    )
    #word.sub(r'([aeɛəioɔuy]{1})([aeɛioɔuy])(?![jw])', r'\2ː', description='Simplification of hiatus and double vowels: V1V2 > V2ː') #V1V2 > V2ː

    # Cluster simplification
    word.sub(fr'jr(?=[{consonants}])', 'r', 'Cluster simplification')

    #/aj/ > /a/ ~ /ɛ/
    word.sub(r'aj(?=ɲ)', r'a', description='/aj/ > /a/') #montagne
    word.sub(r'a(̃)?(ː)?j(?!ʎ)', r'ɛ\1\2', description='/aj/ > /ɛ/') #chaîne, ail

    #/ɛw/ > /ɛaw/
    word.multisub(
        patterns=['(?<![jw])ˈɛw(?!$)', '(?<![jwˈ])ɛw(?!$)'],
        repls=['ˈɛaw', 'ɛaw'],
        description='/ɛw/ > /ɛaw/'
    )

    #/ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ|dz', 'ʧ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʃ', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/'
    )

    #/ʎ/ lost word finally except after /e, i/
    word.sub(r'(?<![ieɛaœy])ʎ$', r'', description='/ʎ/ lost word finally except after front vowels')

    return word

def Old2MiddleFrench(word, metropolitan=True, **kwargs):

    #MIDDLE FRENCH, c. 1500
    word.set_stage('Middle French')

    #/ɔː/ > /o/
    word.sub('ɔː', 'o', description='/ɔː/ > /o/')

    #/aw, ɛaw/ > /o/
    word.sub('ɛ?(ˈ)?aw', r'\1o', description='/aw, ɛaw/ > /o/')

    #/ũ/ > /õ/ > /ɔ̃/
    word.sub('ũ', 'ɔ̃', description='/ũ/ > /õ/ > /ɔ̃/')

    #Denasalization of nasal vowels in open syllables
    word.sub_syl('̃', '', syl_type='OPEN', description='Denasalization of nasal vowels in open syllables')

    #Loss of distinctive stress
    word.sub('ˈ', '', description='Loss of distinctive stress')

    #/ej/ > /ɛ/ (not in Québec)
    if metropolitan:
        word.multisub(['ej(?!ʎ)', 'ejʎ'], ['ɛ', 'ɛjʎ'], description='Metropolitan: /ej/ > /ɛ/')

    #Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub('̃[nmɲŋ]', '̃', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    #/ẽ, ɛ̃/ > /ɑ̃/ in (early) closed syllables
    #word.sub('[eɛ]̃(?=[ptkbdɡfvszʃʒnmŋlʎrjw])', 'ɑ̃', description='/ẽ, ɛ̃/ > /ɑ̃/ in (early) closed syllables')
    word.sub(r'[eɛ]̃([^ˈaeɛəioɔuy])(?=[ˈaeɛəioɔuy]|$)', r'ɑ̃\1', description='/ẽ, ɛ̃/ > /ɑ̃/ in (early) closed syllables')

    #Apical /s/ <s> and dental/alveolar /s/ <c, ç> merged
    word.sub(r'([sz])̪', r'\1', description='Apical coronals /s, z/ <s, z> and dental coronals /s̪, z̪/ <c, ç, z> merged')

    return word

def Middle2ModernFrench(word, metropolitan=True, **kwargs):

    #EARLY MODERN FRENCH, c. 1700
    word.set_stage('Early Modern French')

    #reintroduced Germanic /h/ elided
    word.sub('h', '', description='Elision of reintroduced Germanic /h/')

    #/wɛ/ > /wa/ (not nasalized)
    word.sub('wɛ(?!̃)', 'wa', description='/wɛ/ > /wa/')

    #Raise /ɛ, œ/ > /e, ø/ word-finally
    word.multisub(
        patterns=['ɛ$', 'œ$'],
        repls=['e', 'ø'],
        description='Raise /ɛ, œ/ > /e, ø/ word-finally'
    )

    #Most remaining final consonants are deleted (not /f, k, l, ʎ, j, w/)
    word.sub('[ptz]?s?$', '', description='Deletion of most final consonants')

    #/ɛw/ > /ø/ in late closed syllables
    word.sub('ɛw(?=($|[ptkbdɡfvszʃʒnmŋlʎrjw]))', 'ø', description='/ɛw/ > /ø/ in late closed syllables')

    #MODERN FRENCH, c. 2000
    word.set_stage('Modern French')

    #/r/ > /ʁ/
    word.sub('r+', 'ʁ', description='/r/ > /ʁ/')

    #/ʁj/ > /ʁij/
    word.sub('ʁj', 'ʁij', description='/i/ inserted to break up /ʁj/')

    #/aʁ/ > /ɛʁ/ (intervening /ajr/ stage at some point?), uvular /ʁ/ causes surrounding vowels to raise
    #word.sub('aʁ', 'ɛʁ', description='/a/ > /ɛ/ before /ʁ/')

    #/(j)ʎ/ > /j/
    word.sub('(?<!^)j?ʎ', 'j', description='Merger of /ʎ/ with /j/')
    # /ʎ/ > /lj/
    word.sub('ʎ', 'lj')

    #Elision of final /ə/ except where a 3-consonant cluster at the end of the word would be produced
    word.sub('(?<![ptkbdɡfθsʃvðzʒʁljwmnɲŋ][ptkbdɡfθsʃvðzʒʁljwmnɲŋ][ptkbdɡfθsʃvðzʒljwmnɲŋ])ə$', '', exception=['^[^aeɛioɔuy]$'], description='Elision of final /ə/ except after illicit consonant clusters')

    #/ɛ/ > /e/ in word-medial open syllables
    word.sub_syl('ɛː?(?=[^̃]+)', 'e', syl_type='OPEN', g_open=False, description='/ɛ/ > /e/ in word-medial open syllables')

    #Loss of long vowels except /ɛː/
    word.sub('(?<!ɛ)ː', '', description='Loss of long vowels except /ɛː/')

    #Nasal vowel lowering
    word.multisub(
        patterns=['ỹ', '[ie]̃'],
        repls=['œ̃', 'ɛ̃'],
        description='Nasal vowel lowering: /ỹ, ĩ~ẽ/ > /œ̃, ɛ̃/'
    )

    #Metropolitan French: not in Belgium, Switzerland, Quebec
    if metropolitan:
        #/ɛː/ > /ɛ/
        word.sub('ɛː', 'ɛ', description='Metropolitan merger of /ɛː/ with /ɛ/')

    #Lower vowels in closed syllables: /e, ø/ > /ɛ, œ/ (not /o/ > /ɔ/)
    word.sub_syl(r'e([^̃])', r'ɛ\1', syl_type='CLOSED', illegal_coda=['k'], g_open=False, description='Vowel lowering in closed syllables: /e, ø/ > /ɛ, œ/')
    word.sub_syl(r'ø([^̃])', r'œ\1', syl_type='CLOSED', illegal_coda=['k'], g_open=False, description='Vowel lowering in closed syllables: /e, ø/ > /ɛ, œ/')

    if metropolitan:
        word.set_stage('Modern Metropolitan French')
        #/œ̃/ > /ɛ̃/
        word.sub('œ̃', 'ɛ̃', description='Metropolitan merger of /œ̃/ with /ɛ̃/')

        #/ɑ/ > /a/ (not /ɑ̃/)
        word.sub('ɑ(?!̃)', 'a', description='Metropolitan merger of /ɑ/ with /a/')

        #/ã/ > /ɑ̃/
        word.sub('ã', 'ɑ̃', description='Metropolitan backing: /ã/ > /ɑ̃/')

        #/ə/ > /ø/
        #word.sub('ə', 'ø', description='')

        #Word final /ɔ/ > /o/
        word.sub('ɔ$', 'o', description='Metropolitan merger of word final /ɔ/ with /o/')

    return word

def RhaetoRomance(word, **kwargs):
    word.set_stage('Rhaeto-Romance')

    #/β/ > /v/
    word.sub('β', 'v')

    #Palatal fortition: Intervocalic /j/ > /ʝ/
    # word.sub(r'([aeɛəioɔu]ː?)j(?=ˈ?[aeɛəioɔu])', r'\1ʝ', description='Fortition: Intervocalic /j/ > /ʝ/')
    # word.sub('ç', 'ʧ')
    word.multisub(
        patterns=[r'([aeɛəioɔu]ː?)j(?=ˈ?[aeɛəioɔu])', 'ç', 'ʝ'],
        repls=[r'\1ʝ', 'ʧ', 'ʤ'],
        description='Palatal fortition: /ç, ʝ, j/ > /ʧ, ʤ, ʝ/'
    )

    # /ɣ/ > /j/
    word.sub('ɣ', 'j')

    #/sʲ/ > /ʃ/
    #word.sub('sʲ', 'ʃ')

    #Fortition: /θ, ð, x/ > /t, d, k/
    word.multisub(
        patterns=['θ', 'x', 'ðˈ', 'β'],
        repls=['t', 'k', 'dˈ', 'b'], # unsure about /β/ > /b/
        description='Fortition: /θ, ð, x/ > /t, d, k/'
    )

    #De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'c', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʦʲ', 'ʣʲ', 's', 'z', 'ʃ', 'f', 'v', 'm', 'n', 'ɲ', 'l', 'r'], description='De-geminate consonants')
    #word.sub('[kc][kc]', 'k', description='De-geminate consonants')

    #Loss of Gallo-Roman vowel length
    #word.sub('ː(?!r)', '', description='Loss of Gallo-Roman vowel length, except preceding /r/')
    word.sub_nsyl('ː(?!r)', '', n_syl=1, op='>', description='Loss of Gallo-Roman vowel length in polysyllabic words, except before /r/')

    # Unstressed /o/ > /u/ before /r/
    word.sub(r'(?<!ˈ)[oɔ](ː)?r', r'u\1r', description='Unstressed /o/ > /u/ before /r/')

    #Stressed vowels lengthened before /r/ in closed syllables
    word.sub_syl('(?<=ˈ[aeɛioɔu])(?=r)', 'ː', syl_type='CLOSED', description='Stressed vowels lengthened before /r/ in closed syllables')

    return word

def Rhaeto2Romansch(word, **kwargs):
    word.set_stage('Romansch')

    # Postvocalic /ð/ > /j/
    word.sub(fr'([{vowels}ː?])ð(?=[^ˈ{vowels}])', r'\1j', description='Postvocalic /ð/ > /j/')

    # /ɔ/ raises to /o/ before sonorants
    word.sub('ˈɔ(?=[mnjrl])', 'ˈo', description='/ɔ/ raises to /o/ before sonorants')
    #Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ/
    word.multisub(
        patterns=['(?<!^)jˈe(?!j)', 'wˈo(?=[mnjrl])', 'wˈ[ou]'],
        repls=['ˈɛ', 'ˈo', 'ˈɔ'],
        description='Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ~o/'
    )

    #/v/ > /w/ in syllable coda
    word.sub_syl('v$', 'w', syl_type='CLOSED', description='/v/ > /w/ in syllable coda')

    #/c, ɟ/ > /ʨ, ʥ/ except after /w/, else /k, ɡ/
    word.multisub(
        patterns=['(?<!w)c', '(?<!w)ɟ'],
        repls=['ʨ', 'ʥ'],
        description='/c, ɟ/ > /ʨ, ʥ/ except after /w/'
    )
    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['k', 'ɡ'],
        description='/c, ɟ/ > /k, ɡ/ after /w/'
    )
    # /bʲ/ > /ʤ/
    word.sub('bʲ', 'ʤ')

    #/ʤ/ > /ʥ/
    word.sub('ʤ', 'ʥ')

    #/jt/ > /tʲ/
    word.sub('jt', 'tʲ', description='Palatalization: /jt/ > /tʲ/')
    
    # /eː/ > /ej/ in syllable coda before /r, l/
    word.sub_syl('eː(?=[rl]$)', 'ej', syl_type='CLOSED', description='/eː/ > /ej/ in syllable coda before /r, l/')
    # /ej/ > /aj/
    word.sub('ej', 'aj')

    #Shortening of vowels which has been lengthened in stressed open syllables
    #word.sub('ː(?!r)', '', description='Loss of Gallo-Romance vowel length except before /r/')
    # Stressed vowels in open syllables are long, unless followed by a voiceless consonant
    # Stressed vowels in closed syllables are short, unless followed by /r/
    word.sub_syl( rf'(ˈ[{vowels}])ː(?!r)', r'\1',
        syl_type='CLOSED',
        description='Stressed vowels in closed syllables are shortened'
    )
    word.sub_syl(rf'(ˈ[{vowels}])(?![ː̯ptkʧʨfθsʃxh])$', r'\1ː',
        syl_type='OPEN',
        use_context=True,
        description='Stressed vowels in open syllables are lengthened'
    )

    #/a/ > /aw/ before nasals
    word.multisub(
        patterns=['ˈa(?=n)', 'ˈe(?=n)'],
        repls=['ˈaw', 'ˈaj'],
        description='Diphthongization of stressed vowels before nasals: /a, e/ > /aw, aj/'
    )

    #/l/ > /ɫ/ > /w/ in syllable coda after /a/
    word.sub_syl(r'(a+.*)l(?!$)', r'\1w', syl_type='CLOSED', use_context=True, description='/l/ > /ɫ/ > /w/ in syllable coda after /a/')
    # After /ɛ/, /l/ deletes in polysyllabic words
    word.sub(rf'([{vowels}].*)ɛl', r'\1ɛ', description='/l/ deletes in syllable coda after /ɛ/')

    #/ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    #/ɔ/ fronts to /ɛ/ before /ʎ/
    word.sub('ɔ(?=ʎ)', 'ɛ', description='/ɔ/ fronts to /ɛ/ before /ʎ/')

    #/u/ > /y/ > /i/
    word.sub('u', 'y', description='/u/ > /y/')
    word.sub('y', 'i', description='/y/ > /i/')

    #/o/ > /u/ before liquids and nasals
    word.sub('o(?=[rlʎmnɲŋ])', 'u', description='/o/ > /u/ before liquids and nasals')
    
    # Stressed /a/ > /ɔ/ before nasals (except ɲ)
    word.sub('ˈa(?=[mnŋ])', 'ˈɔ', description='Stressed /a/ > /ɔ/ before nasals')

    #/l/ palatalizes to /ʎ/ word-initially before /i/
    word.sub('^l(?=ˈ?i)', 'ʎ', description='/l/ palatalizes to /ʎ/ word-initially before /i/')

    # /k/ > /ʨ/ before front vowels
    word.multisub(
        patterns=['k(?=ˈ?[iyeɛj])', 'ɡ(?=ˈ?[iyeɛj])'],
        repls=['ʨ', 'ʥ'],
        description='Velar palatalization before front vowels /k, ɡ/ > /ʨ, ʥ/'
    )
    #/sʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʧ, ʤ, ʨ/
    word.multisub(
        patterns=['sʲ', 'ʦʲ', 'ʣʲ', 'tʲ'],
        repls=['ʃ', 'ʧ', 'ʤ', 'ʨ'],
        description='/sʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʧ, ʤ, ʨ/'
    )
    # /ŋt/ > /nʨ/
    word.sub('ŋt', 'nʨ')

    # Initial /s/ > /ʃ/ before plosives
    word.sub('^s(?=[ptk])', 'ʃ', description='Initial /s/ > /ʃ/ before plosives')

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'ʥ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')

    # Posttonic unstressed vowels are reduced to /ə/
    # Pretonic /a/ also reduced to schwa
    word.multisub(
        patterns=[r'(ˈ.+)[aeɛioɔu]', r'a(?=.*ˈ)'],
        repls=[r'\1ə', 'ə'],
        description='Unstressed vowels are reduced to /ə/'
    )
    # /əw/ (or unstressed /aw/) simplified to /u/
    word.sub('əw', 'u')
    
    # Verbs ending in unstressed vowel/schwa lose this ending
    if word.pos == 'VERB':
        word.multisub(
            patterns=['(?<![tdpbv])rə$', 'rə$'],
            repls=['r', 'ər'],
            description='Verbs ending in schwa lose this ending or undergo metathesis'
        )

    return word

def Rhaeto2Ladin(word, **kwargs):
    word.set_stage('Ladin')

    # Loss of Gallo-Romance vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # /wo/ > /wɛ/
    word.sub(r'w(ˈ)?[ou]j?', r'w\1ɛ', description='/wo, wu/ > /wɛ/')

    # /kw, ɡw/ > /k, ɡ/
    word.sub('(?<=[kɡ])w(?!ˈ?ɛ)', '', description='/kw, ɡw/ > /k, ɡ/')

    # Stressed /o/ > /ow/ before /r/
    word.sub('ˈor', 'ˈowr', description='Stressed /o/ > /ow/ before /r/')

    # Stressed /a/ > /ɛ/ before velars/palatals in closed syllable
    word.sub_syl('ˈa(?=[kɡcr])', 'ˈɛ', syl_type='CLOSED', description='Stressed /a/ > /ɛ/ before velar/palatal in closed syllable')
    # Stressed /a/ > /ɛ/ before /r/
    word.sub('ˈa(?=r)', 'ˈɛ', description='Stressed /a/ > /ɛ/ before /r/')

    # Stressed /e/ > /ej/ before nasal
    # word.sub('ˈe(?=n)', 'ˈej', description='Stressed /e/ > /ej/ before nasals')

    # Final /c/ > /k/
    word.sub('c$', 'k', description='Final /c/ > /k/')
    # /c/ > /ʨ/ elsewhere
    word.sub('(c|ʦʲ)', 'ʨ', description='/c, ʦʲ/ > /ʨ/')
    # /sʲ/ > /ʃ/
    word.sub('sʲ', 'ʃ')
    # /sʨ/ > /ʃʨ/
    word.sub('sʨ', 'ʃʨ')
    # /s/ > /ʃ/ before /p, t/ word-initially
    word.sub('^s(?=[pt])', 'ʃ', description='/s/ > /ʃ/ before /p, t/ word-initially')

    # /ʤ/ > /ʒ/
    word.sub('ʤ', 'ʒ')

    # Postvocalic /d/ > /∅/ in syllable coda
    word.sub(rf'(?<=[{vowels}])d(?!ˈ)', '', description='Postvocalic /d/ > /∅/ in syllable coda')

    word.set_rule(patterns=['ŋ(?=[tdsz])'], repls=['n'], description='Nasal place assimilation')

    # /l/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{vowels}].*)l(?=[{consonants}])', r'\1w',
                 syl_type='CLOSED',
                 use_context=True,
                 description='/l/ > /w/ in syllable coda')

    # Unstressed /ow/ > /u/
    word.sub('(?<!ˈ)ow', 'u', description='Unstressed /ow/ > /u/')

    word.multisub(
        patterns=[
            '(?<=[pbfv])ʎ',
            'iʎ',
            '([^kɡ])[kɡ]?ʎ'
            ],
        repls=['l', 'i', r'\1dl'],
        description='/(C)ʎ/ > /l~dl~∅/'
    )

    return word

def Rhaeto2Friulian(word, **kwargs):
    word.set_stage('Friulian')

    #/n/ palatalizes to /ɲ/ word-initially
    word.sub('^n', 'ɲ', description='/n/ palatalizes to /ɲ/ word-initially')

    #Loss of palatalization word finally (what happens to /sʲ/ and /ʦʲ/ non-finally?)
    word.multisub(
        patterns=['c$', 'sʲ$', 'ʦʲ$'],
        repls=['k', 's', 'ʦ'],
        description='Loss of palatalization word finally'
    )

    #Stressed /ˈaw/ > /oː/
    word.sub_syl('ˈaw', 'ˈoː', syl_type='CLOSED', g_open=True, description='Stressed /ˈaw/ > /oː/')
    word.sub_syl('ˈaw', 'ˈo', syl_type='OPEN', g_open=True, description='Stressed /ˈaw/ > /oː/')

    #/ʦʲ/ > /ʧ/
    word.sub('ʦʲ?', 'ʧ', description='/ʦ, ʦʲ/ > /ʧ/')

    #Diphthongs shift to monophthongs: short before nasals, long elsewhere
    word.multisub(
        patterns=[r'j(ˈ)?eː(?![mnɲŋ])', r'w(ˈ)?oː(?![mnɲŋ])', r'j(ˈ)?eː(?=[mnɲŋ])', r'w(ˈ)?oː(?=[mnɲŋ])'],
        repls=[r'\1iː', r'\1uː', r'\1ɛ', r'\1o'],
        description='Diphthongs shift to monophthongs: short before nasals, long elsewhere'
    )

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɟ', 'ɡ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing')

    #Final /a/ > /e/
    word.sub('a$', 'e', description='Final /a/ > /e/')

    #Loss of final /r/ in verb infinitives
    if word.pos == 'VERB':
        word.sub(r'([aeɛəioɔu]ː?)r$', r'\1', description='Loss of final /r/ in verb infinitives')

    return word

def GalloItalic(word, **kwargs):
    word.set_stage('Gallo-Italic')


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

    # /aw, aβ/ > /ɔ/
    word.multisub(
        patterns=['ˈa[wβ]', 'aw'],
        repls=['ˈɔ', 'ɔ'],
        description='/aw, aβ/ > /ɔ/')

    # /β/ > /v/
    word.sub('β', 'v')

    # /u/ fronted to /y/
    # not before palatals or if it would produce /jy/
    word.sub(r'u(?![ɲʎj])', r'y', exception=['jy'], description='/u/ fronted to /y/')

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɔ', '(?<!ˈ)ɛ'],
        repls=['o', 'e'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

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

    word.sub('ʒ', 's')
    #word.sub('z$', 's', description='Word-final /z/ devoices to /s/')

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
    word.sub('(?<=[eiy])r$', '', description='Loss of final /r/')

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

    word.sub('ʦʲ', 'ʧ')

    # /ʎ/ > /j/ > /ʤ/ (shared with Ligurian)
    word.sub(rf'([eɛoɔøuy]ː?)j(?=$|(ˈ?[{vowels}]))', r'\1ʤ', description='/ʎ/ > /j/ > /ʤ/')

    # /ij/ reduces to /i/
    word.sub('ij', 'i', description='/ij/ reduces to /i/')

    # Loss of final /r/ (except in monosyllabic words)
    word.sub_nsyl('r$', '', n_syl=1, op='>', description='Loss of final /r/')

    # Short stressed vowels lengthen before single consonants (not before nasals, liquids, palatals)
    # /ɔ/ doesn't seem to lengthen: /ˈɔr/ <òr>, /ˈɔka/ <òcca>
    word.sub(rf'(ˈ[aeɛəioøuy])(?=[{consonants}][aeɛəioɔøuy])', r'\1ː',
             exception=[r'ː[mnɲŋlʎrjʧʤ]'],
             description='Short stressed vowels lengthen before single consonants ')

    # Western Lombard only: development of nasal vowels in closed syllables with compensatory lengthening
    word.multisub(
        patterns=[fr'ˈ([{vowels}])ː?[mnŋ](?=.+)', fr'ˈ([{vowels}])ː?n',
                  fr'([{vowels}])(ː?)[mnŋ](?=.+)', fr'([{vowels}])(ː?)n',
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
        patterns=[r'ˈe(?=ː?[nɲŋ])', r'ˈi(?=ː?[nɲŋ])', r'ˈu(?=ː?[nɲŋ])', rf'ˈo(?=ː?[nɲŋ]([{vowels}]|$))'],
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
    word.sub(rf'([eɛø])j(?=ˈ?[{vowels}])', r'\1ʤ', description='Intervocalic /j/ strengthened to /ʤ/')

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
    word.sub(rf'(ˈ[aeɛəioɔøuy])([{consonants}])([aeɛəioɔøuy]|$)', r'\1ː\2\3',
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
    word.sub(r'([aeɛəioɔøuy])ː?([^ˈːaeɛəioɔøuy]*)[r](?=ˈ?[aeɛəioɔøuy])', r'\1ː\2', description='/r/ deletes in word-medial syllable onsets')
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
    word.transform(degeminate, phones=list(consonants), description='Degemination')

    # Vowels shortened before /ŋ/
    word.sub('ːŋ', 'ŋ', description='Vowels shortened before /ŋ/')

    # Final unstressed /o/ reduces to /u/
    # word.sub('(?<!ˈ)o$', 'u', description='Final unstressed /o/ reduces to /u/')

    return word

Liguria = Region(name='Liguria', macroregion=Italy)
Alps = Region(name='Alps')
Occitania = Region(name='Occitania')

GalloRoman = Lect(
    name = "Gallo-Roman",
    ancestor = ProtoWesternRomance,
    innovations = [GalloRomance]
)

OldFrench = Lect(
    name = "Old French",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, OilArpitan, Oil2OldFrench] # TODO: rethink status of Oil
)

MiddleFrench = Lect(
    name = "Middle French",
    ancestor = OldFrench,
    innovations = [Old2MiddleFrench]
)

ModernFrench = Lect(
    name = "Modern French",
    ancestor = MiddleFrench,
    innovations = [Middle2ModernFrench]
)

Quebecois = Lect(
    name = "Québécois French",
    ancestor = MiddleFrench,
    innovations = [Middle2ModernFrench]
)

FrancoProvencal = Lect(
    name = "Franco-Provençal",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, OilArpitan, Oil2FrancoProvencal] # TODO: rethink status of Oil
)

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

Ligurian = Lect(
    name = "Ligurian",
    ancestor = ProtoGalloItalic,
    innovations = [GalloItalic2Ligurian],
    regions = [Liguria]
)

Friulian = Lect(
    name = "Friulian",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, RhaetoRomance, Rhaeto2Friulian],
    regions = [Alps]
)

Ladin = Lect(
    name = "Ladin",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, RhaetoRomance, Rhaeto2Ladin],
    regions = [Alps]
)

Romansch = Lect(
    name = "Romansch",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, RhaetoRomance, Rhaeto2Romansch],
    regions = [Alps]
)

OldOccitan = Lect(
    name = "Old Occitan",
    ancestor = GalloRoman,
    innovations = [OccitanoRomance],
    regions = [Occitania]
)

Occitan = Lect(
    name = "Occitan",
    ancestor = OldOccitan,
    innovations = [Old2ModernOccitan]
)

Catalan = Lect(
    name = "Catalan",
    ancestor = OldOccitan,
    innovations = [OccitanoRomance2Catalan]
)

Valencian = Lect(
    name = "Valencian",
    ancestor = OldOccitan,
    innovations = [OccitanoRomance2Catalan]
)