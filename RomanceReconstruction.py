from collections import defaultdict
import argparse, os, re
from reconstruction import Word, Lect, Region, load_reconstruction_file, test_forms
from phonUtils.initPhoneData import vowels, consonants, obstruents, sonorants
from phonUtils.phonTransforms import finalDevoicing, degeminate

def VulgarLatin2ProtoRomance(word, pos='', **kwargs):
    word = Word(word, pos=pos)
    word.set_stage('Vulgar Latin/Proto-Romance')

    # Multiword expressions re-analized as single phonological word 
    word.sub('‿', '', description='Multiword expressions re-analized as single phonological word')
    
    # Aspirated stops (borrowed from Greek) merged with unaspirated equivalents (unsure of timing?)
    word.sub('ʰ', '', description='Aspirated stops (borrowed from Greek) merged with unaspirated equivalents')
    
    #Monophthongization: /ae̯, oe̯/ > /ɛː, eː/
    word.multisub(
        patterns = ['ae̯', 'oe̯'],
        repls=['ɛː', 'eː'],
        description='Monophthongization: /ae̯, oe̯/ > /ɛː, eː/'
    )

    #/uɔ/ > /ɔ/ (unsure of timing)
    word.sub(r'u(ˈ)?ɔ', r'\1ɔ', description='/uɔ/ > /ɔ/')

    #Vowel /w/ unstressed vowel sequence simplified: /VwV/ > /Vw/
    #word.sub(r'(?<=[aeɛiɪoɔuʊ])w([aeɛiɪoɔuʊ])(?![̃aeɛiɪoɔuʊ])', r'w',  description='/VwV/ > /Vw/')
    #Unstressed vowel deleted between glide and obstruent
    word.sub(r'([aeɛiɪoɔuʊ]̃?ː?[wj])([aeɛiɪoɔuʊ]̃?ː?)([pbtdkɡfvszh].+)', r'\1\3', description='Intertonic vowel deleted between glide and obstruent')

    #Glide insertion to break up hiatus
    word.multisub(
        patterns=[r'(?<=[aeɛiɪoɔuʊw])(ˈ)?iː?(?=[ˈaeɛiɪoɔuʊ][^̃ː$])', r'(?<=[aeɛiɪoɔuʊw])(ˈ)?uː?(?=[ˈaeɛiɪoɔuʊ][^$])'], 
        repls=[r'\1ij', r'\1uw'], 
        description='Glide insertion to break up word-medial hiatus'
    )

    #Pre-vocalic /w/ > /β/
    word.sub('w(?=[ˈaeɛiɪoɔuʊ])', 'β', description='Pre-vocalic /w/ > /β/')

    #/Vː/ > /V/
    word.sub(r'([aeɛiouy]̃?)ː', r'\1', description='Loss of vowel length distinctions')

    #/h/ > ø
    word.sub('h', '', description='/h/ > ø')

    #Neutralization of /ɫ, lʲ/ > /l/
    word.sub('ɫ|lʲ', 'l', description='Neutralization of /ɫ, lʲ/ > /l/')

    #Diphthongization: /[iɪe]V/ > /jV/
    word.sub('(?<!ˈ)[ɪieɛ](?=ˈ*[aeɛiɪoɔuʊ])', 'j', description='Diphthongization: /IV, EV/ > /jV/')

    #Coronal palatalization: /tj, dj, rj, nj, lj/ > /tʲ, dʲ, rʲ, ɲ, ʎ/
    word.multisub(
        patterns=['(?<=[tdr])j', 'n+j', 'l+j'],
        repls=['ʲ', 'ɲ', 'ʎ'],
        description='Coronal palatalization: /tj, dj, rj, nj, lj/ > /tʲ, dʲ, rʲ, ɲ, ʎ/'
    )

    #Dissimilation: /kʷ, ɡʷ/ > /k, ɡ/ when there is a labialized velar later in the following syllable
    word.sub('ʷ(?=.+ʷ)', '', description='Dissimilation: /kʷ, ɡʷ/ > /k, ɡ/ when there is a labialized velar in the following syllable')

    #/ʊ/ deleted between /k, ɡ, t/ (also /p, f/?) and /l, r/
    word.sub('(?<=[pbtdkɡ])ʊ(?=[lr]ˈ?[aeɛiɪoɔuʊ])', '', description='Unstressed /ʊ/ deleted between plosives and intervocalic /l, r/')
 
    #/tl/ > /kl/
    word.sub('tl', 'kl', description='/tl/ > /kl/')

    #Consonant cluster reduction
    word.sub(r'([nŋ])[kɡ]([td])', r'\1\2', description='Consonant cluster reduction')

    #Loss of final -(u/i/e)s nominative suffix
    #if word.pos != 'VERB':
    #    word.sub('(?<=[ʊɪe])s$', '', description='Loss of nominative -(u/i/e)s suffix')

    #Loss of final /-t/ suffix
    if word.pos == 'VERB':
        word.sub('t$', '', description='Loss of final /-t/ suffix in 3SG verbs')

    #Loss of vowel nasalization
    #/n/ added if followed by a fricative
    #lengthened nasal vowels then shortened
    word.multisub(
        patterns=['̃(?=[fvszh])', '̃', 'ː'],
        repls=['n', '', ''],
        description='Loss of vowel nasalization'
    )
    
    return word


def ContinentalRomance(word, **kwargs):
    word.set_stage('Continental Romance')

    #/kl, ɡl/ > /kʎ, ɡʎ/
    word.sub('(?<=[kɡ])l', 'ʎ', description='/kl, ɡl/ > /kʎ, ɡʎ/')

    #/o, u/ lower to /ɔ/ before /β/
    word.multisub(
        patterns=['[o](?=β)', '[eɪ](?=β)'], 
        repls=['ɔ', 'ɛ'], 
        description='/e, ɪ, o/ lower to /ɛ, ɔ/ before /β/'
    )

    #/β/ > /v/
    word.sub('β', 'v', description='/β/ > /v/')

    #Final /-er/ > /-re/, /-or/ > /-ro/
    word.sub(r'([eɛoɔ])r$', r'r\1', 'Metathesis of final /Er, Or/ > /rE, rO/')

    return word 

def ItaloWesternRomance(word, regions=[], **kwargs):
    
    word.set_stage('Italo-Western Romance')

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
    if 'Italy' in regions:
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

    #Loss of intertonic /e/
    word.sub(r'(.+)+([^ˈ])e(?!$)', r'\1\2', description='Loss of intertonic /e/')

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
    if 'Liguria' not in regions:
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
    if 'Iberia' in regions:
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

    #Palatalization: /dj~dʲ/ > /j/
    word.multisub(
        patterns=['(?<![nŋw])[d][jʲ](?=(ˈ[aeɛəiɪoɔuʊ])|$)', '(?<![nŋ])[d][jʲ]'],
        repls=['ʝ', 'j'],
        description='Palatalization: /dj~dʲ/ > /ʝ~j/'
    )
    word.sub('(?<![nŋ])[d][jʲ]', 'ʝ', description='Palatalization: /dj~dʲ/ > /j/')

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
    if 'Italy' not in regions and 'Alps' not in regions:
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


def GalloRomance(word, regions=[], **kwargs):
    
    word.set_stage('Gallo-Romance')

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

    #Lengthening of vowels in stressed, open syllables, unless followed by an obstruent + another consonant
    word.sub_syl(rf'ˈ([aeɛioɔu])', r'ˈ\1ː', 
                 exception=[rf'ː([{obstruents}])(?!\1)[{consonants}]'], 
                 use_context=True,
                 syl_type='OPEN', 
                 illegal_onset=[r'[mn][rl]'],
                 g_open=False, 
                 description='Lengthening of vowels in stressed, open syllables')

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
    #word.sub('oj', 'uj', description='/oj/ > /uj/')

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
    
    return word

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
    if word.pos == 'VERB':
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

    #/ej, ɛj/ > /e, ej/ word-medially
    word.multisub(
        patterns=['ˈej(?!$)', 'ˈɛj(?!$)'],
        repls=['ˈe', 'ˈej'],
        description='/ej, ɛj/ > /e, ej/ word-medially'
    )

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([ptkbdɡ])(?!\1)([ptkbdɡ])', '[pbtd]ʦ', 'dz', 'ŋɡ(?=[^ˈaeɛioɔuwj])', 'rs'],
        repls=[r'\2', 'ʦ', 'ʣ', 'ŋ', 's'],
        description='Simplification of consonant clusters'
    )

    #/ss/ > /ʃ/ except adjacent to a low-mid vowel (unsure)
    #word.sub('(?=[^ɔɛ])ss', 'ʃ', description='/ss/ > /ʃ/ except adjacent to a low-mid vowel')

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

    #Vowel raising before palatals /j, ʎ, ɲ/: /a, ε, ɔ, e, o/ > /e, e, o, i, u/
    #Mid-low vowels also raise before palatalized /Cʲ/
    word.multisub(
        patterns=[
            #'e(?=.ʲ)', 
            'ˈa(?=j)', #ʎɲ 
            'ˈɛ(?=j|(.ʲ))', #ʎɲ 
            'ˈo(?=[jʎɲ][^a]|[mpbβvsz]j)', # apparently not if next vowel is /a/ (PT vergonha vs. cunho/punho)?
            'ˈɔ(?=([mpbβvsz][jʲ])|[jʎɲʣ])'],
        repls=[
            #'i', 
            'ˈe', 'ˈe', 'ˈu', 'ˈo'],
        description='Stressed vowels raise before palatals: /a, ε, ɔ, o/ > /e, e, o, u/'
    )

    #Loss of palatalization: /ʦʲ > ʦ/ occurs earlier than /ʣʲ/ > /ʣ/
    word.sub(r'ʣʲ', r'ʣ', description='/ʣʲ/ > /ʣ/')

    # Unstressed initial /e/ raises to /i/ before velars (unsure)
    # needed for <egual> > <igual>, not sure if valid elsewhere
    word.sub('^[eɛ](?=[kɡɣx])', 'i', description='Unstressed initial /e/ raises to /i/ before velars')  

    return word


def Iberian2Spanish(word, **kwargs):
    #OLD SPANISH
    word.set_stage('Old Spanish')

    #/o/ > /u/ before nasals in closed syllables
    word.sub_syl('ˈo(?=[nɲŋ])', 'ˈu', syl_type='CLOSED', description='/o/ > /u/ before nasals in closed syllables')

    #Resolution of adjacent sibilants
    word.sub(r'([sz])([ʦʣ])', r'\2', description='Resolution of adjacent sibilants')

    #/Nʎ/ > /ɲ/
    word.sub('[nŋ]ʎ', 'ɲ', description='/Nʎ/ > /ɲ/')

    #/v/ deleted between /i/ and unstressed vowel
    word.sub('(?<=[i])v(?=[aeɛioɔujw])', '', description='/v/ deleted between /i/ and unstressed vowel')
    
    #/v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aeɛioɔujwrl])b'],
        repls=['b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #Nasal place assimilation
    word.multisub(
        patterns=['n(?=[pbm])', 'n(?=[kɡxŋ])'],
        repls=['m', 'ŋ'],
        description='Nasal place assimilation'
    )

    #/eo, ɛɔ/ > /jo/
    word.sub(r'(ˈ?)[eɛ][oɔ]', r'j\1o', description='/eo, ɛɔ/ > /jo/')

    #Word-initial /j/ > /ɟ͡ʝ/
    word.sub('^j', 'ʝ', description='Word-initial /j/ > /ʝ/')

    #/sʲ, zʲ/ merged with /ʃ, z̪/ (unsure)
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'z̪'],
        description='/sʲ, zʲ/ merged with /ʃ, z̪/'
    )

    #/ss/ > /ʃ/
    #word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    #Loss of palatalization except /lʲ/: /Cʲ/ > /Cj/ or /C/
    word.multisub(
        patterns=['(?<![rl])ʲ', 'rʲ'],
        repls=['j', 'jr'],
        description='/Cʲ/ > /Cj/ except /r/'
    )

    #Post-vocalic /ʎ/ fricativizes to /ɮ/
    word.sub('(?<=[aeɛioɔu])ʎ', 'ɮ', description='Post-vocalic /ʎ/ fricativizes to /ɮ/')
    #Assibilation: /ɮ/ > /ʒ/
    word.sub('ɮ', 'ʒ', description='Assibilation: /ɮ/ > /ʒ/')

    #Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'], 
        repls=['ʎ', 'ɲ'], 
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )

    #Nasal dissimilation: /NN/ > /NR/
    word.sub(r'([mnɲŋ])[mnɲŋ]', r'\1ɾ', description='Nasal dissimilation: /NN/ > /Nɾ/')
    #word.sub('ɡn', 'ɡɾ', description='Denasalization in clusters: Cn > Cɾ') #presumably after other consonants too

    #Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['m[rɾ]', 'n[rɾ]', 'ŋ[rɾ]'],
        repls=['mbɾ', 'ndɾ', 'ŋɡɾ'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    #Vowel raising before syllable-final nasal (if not preceded by a stop or affricate): /ɔ, ɛ/ > /o, e/
    word.multisub(
        patterns=[
            r'(?<![ptkbdɡʦʣˈ])ɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))', 
            r'(?<![ptkbdɡʦʣ])ˈɔ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))', 
            r'(?<![ptkbdɡʦʣˈ])ɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))',
            r'(?<![ptkbdɡʦʣ])ˈɛ(?=[mnɲŋ]($|[ptkbdɡβfvθðszʃʒxɣrlʎ]))'],
        repls=[r'o', r'ˈo', r'e', r'ˈe'],
        description='Vowel raising before syllable-final nasal: /ɔ, ɛ/ > /o, e/'
    )

    #Stressed /ɛ, ɔ/ > /je, we/
    word.multisub(
        patterns=['j?ˈɛ', 'w?ˈɔ'],
        repls=['jˈe', 'wˈe'],
        description='Stressed /ɛ, ɔ/ > /je, we/'
    )

    #Final /m/ > /n/
    word.sub('m$', 'n', description='Final /m/ > /n/')

    #Syncope of word-final /e/ after intervocalic coronal continuants + /ʦ/ (but not /ʣ/ nor plosives)
    word.sub('([aeɛioɔu][ʦθðsznrlʎʝ]|[sz]̪)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals')
    #Final /-ono/ > /-on/ (unsure: needed for <don>)
    word.sub('ono$', 'on', description='Final /-ono/ > /-on/')    

    #/f/ > /h/ in prevocalic (+ /j/) position in early Old Spanish
    word.sub_nsyl('^f(?![rw])', 'h', n_syl=1, op='>', description='Initial /f/ > /h/ in polysyllabic words except before /r, w/')

    #Word-final /ʎ/ > /l/
    word.sub('ʎ$', 'l', description='Word-final /ʎ/ > /l/')
    #Word-final /ʝ/ > /j/
    word.sub('ʝ$', 'j', description='Word-final /ʝ/ > /j/')

    #Diphthong simplification: /ije, ij/ > /ej, i/
    word.multisub(
        patterns=[r'ij(ˈ?)e', 'ij'],
        repls=[r'\1ej', 'i'],
        description='Diphthong simplification: /ije, ij/ > /ej, i/'
    )

    #/jt/ > /tʲ/ > /ʧ/
    word.multisub(
        patterns=['(?<=[ie])jt(?!ˈ)', '(?<![ie])jt'], 
        repls=['tʲ', 'tʲ'], 
        description='/jt/ > /tʲ/'
    )
    word.sub('tʲ', 'ʧ', description='/tʲ/ > /ʧ/') 

    #MODERN SPANISH
    word.set_stage('Modern Spanish')

    #Unstressed /ej, ɛj/ > /i/
    word.sub('(?<!ˈ)[eɛ]j(?!$|ˈ?[aeɛioɔu])', 'i', description='Unstressed /ej, ɛj/ > /i/')
    #Unstressed /aj/ > /e/
    word.sub('(?<!ˈ)aj(?!$|ˈ?[aeɛioɔu])', 'e', description='Unstressed /aj/ > /e/')

    #Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/'
    ) 

    #/ɲʒ/ > /nz̪/
    word.sub('[nɲ]ʒ', 'nz̪', description='/ɲʒ/ > /nz̪/')

    #/z, ʒ/ > /s, ʃ/
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/'
    )

    #Sibilant assimilation
    #word.sub(r'(ʃ|s̪?)(ʃ|s̪?)', r'\2', description='Sibilant assimilation: /S1S2/ > /S2/')

    #/s̪/ > /θ/
    word.sub('(s̪)+', 'θ', description='/s̪/ > /θ/')

    #/ʃ/ > /x/, /s/ after /e/
    word.sub(r'(^|[^e])ʃ', r'\1x', description='/ʃ/ > /x/')
    word.sub(r'([^w]ˈ)eʃ', r'\1ex', description='/ʃ/ > /x/')
    word.sub('ʃ', 's', description='/ʃ/ > /s/ elsewhere')

    if word.pos == 'VERB':
        #how else to access that the verb would have had /ɛ/ > /je/ in root,  
        #since distinction between /ɛ/ and /e/ would have been lost already in unstressed syllables?
        # e.g. llevar, from levare, earlier conjugated forms lievo, lievas, etc. /lj/ > /ʎ/ and influences other forms; later >llevar, llevo, llevas, etc.
        if re.match('ɫˈ?ɛ(?!ɡ)', word.etymon):
            word.sub('^lj?', 'ʎ', description='/l/-initial verbs with /e-je/ root paradigm shift /lj/ > /ʎ/ in all forms')

    #/ow/ > /o/
    word.sub('ow', 'o', description='/ow/ > /o/')

    #/ejr/ > /er/
    word.sub('ejr', 'er', description='/ejr/ > /er/')

    #/je/ > /i/ before /ʎ/ (and syllable-final /s/, example?)
    word.multisub(
        patterns=['je(?=ʎ)', 'jˈe(?=ʎ)'],
        repls=['i', 'ˈi'],
        description='/je/ > /i/ before /ʎ/'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['ɛ', 'ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/f/ > /h/ > ∅
    word.sub('(?<!^)f', '', description='/f/ deleted word-medially')
    word.sub('h', '', description='/h/ > ∅')

    #/rr, r/ > /r, ɾ/
    word.multisub(
        patterns=['rr', '(?<!^)r', 'R'], #temporarily convert double /rr/ to /R/ in order to isolate single /r/
        repls=['R', 'ɾ', 'r'],
        description='/rr, r/ > /r, ɾ/'
    )

    #Word-final /i/ > /e/
    word.sub('i$', 'e', description='Word-final /i/ > /e/')

    #Vowel inversion in certain -er verbs
    if word.pos == 'VERB':
        word.sub(r'^(.*)i(.+)ˈeɾ', r'\1e\2ˈiɾ', description='Vowel inversion in certain -er verbs')

    #Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/
    word.multisub(
        patterns=['^ʝ', '(?<=[mnɲ])ʝ'],
        repls=['ɟ͡ʝ']*2, 
        description='Word-initial and post-nasal /ʝ/ > /ɟ͡ʝ/'
    )

    #Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/
    word.multisub(
        patterns=['^[ʎʝ]', '(?<=[mnɲ])[ʎʝ]', 'ʎ'],
        repls=['ɟ͡ʝ', 'ɟ͡ʝ', 'ʝ'],
        description='Yeísmo: /ʎ/ merged with /ʝ~ɟ͡ʝ/'
    )
    
    return word


def Iberian2GalicianPortuguese(word, **kwargs):
    
    word.set_stage('Galician-Portuguese')

    #Unstressed /ej, ɛj/ > /e/
    word.sub('(?<!ˈ)[eɛ]j(?!($|ˈ?[aeɛioɔu]))', 'e', description='Unstressed /ej, ɛj/ > /e/')

    #before another consonant, /jn/ > /n/, e.g. /jnt/ > /nt/
    word.sub('jn(?=[^aeɛioɔu])', 'n', description='Before another consonant, /jn/ > /n/')

    #Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/'
    )

    #Sibilant assimilation
    word.sub(r'([sz]̪?|[ʃʒ])([sz]̪?|[ʃʒ])', r'\1\1', description='Sibilant assimilation')

    #/sʲ, zʲ/ > /ʃ, ʒ/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'ʒ'],
        description='Palatal strengthening: /sʲ, zʲ/ > /ʃ, ʒ/'
    )

    #/ss/ > /ʃ/
    word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    #/ʝ/ > /ʒ/ when pretonic, else /j/
    word.multisub(
        patterns=['ʝ(?=.*ˈ)', 'ʝ'],
        repls=['ʒ', 'j'],
        description='/ʝ/ > /ʒ/ when pretonic, else /j/'
    )

    #Diphthongization before palatal obstruents (other vowels?)
    #word.sub('ɛ(?=[ʃʒ])', 'ɛj', description='Diphthongization before palatal obstruents')

    #/n, ɲ/ > /ŋ/ intervocalically and in syllable coda
    word.multisub(
        patterns=['(?<=[aeɛioɔu])[n](?=[aeɛioɔu])', '[mn]$', '[mnɲ](?!ˈ?[aeɛioɔu])'],
        repls=['ŋ', 'ŋ', 'ŋ'],
        description='/m, n/ > /ŋ/ intervocalically and in syllable coda'
    )

    #Raising of vowels before /ŋ/ plus another consonant
    # word.multisub(
    #     patterns=['ej?ŋ(?!ˈ?[aeɛioɔu]|$)'], #'oj?ŋ(?!ˈ?[aeɛioɔu]|$)'],
    #     repls=['iŋ'], #'uŋ'],
    #     description='Vowel raising before /ŋC/'
    # )

    #Nasalization of vowels before /ŋ, m/
    word.multisub(
        patterns=['a(?=[ŋɲm])', '[eɛ](?=[ŋɲm])', 'ˈi(?=[ŋɲm])', 'i(?=[ŋɲm].*ˈ)', '[oɔ](?=[ŋɲm])', 'u(?=[ŋɲm])'],
        repls=['ã', 'ẽ', 'ˈĩ', r'ĩ', 'õ', 'ũ'],
        description='Nasalization of vowels before /ŋ, m/'
    )

    #/ẽ, õ/ raise to /ĩ, ũ/ before syllable final /ŋ/ + velar
    word.multisub(
        patterns=['ẽŋ(?=[kɡ])', 'õŋ(?=[kɡ])'],
        repls=['ĩŋ', 'ũŋ'],
        description='/ẽ, õ/ raise to /ĩ, ũ/ before syllable final /ŋ/'
    )

    #/að/ > /aj/ in syllable coda
    #word.sub_syl('að$', 'aj', syl_type='CLOSED', description='/að/ > /aj/ in syllable coda')

    #Nasalization of diphthongs in closed syllables preceded by word-initial /m/
    word.sub_syl(r'^m(ˈ?[aɐeɛioɔu])j', r'm\1̃j̃', syl_type='CLOSED', g_open=False, description='Nasalization of diphthongs in closed syllables preceded by word-initial /m/')

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/
    word.multisub(
        patterns=['^[pfk]?ʎ', 'fʎ'],
        repls=['ʧ', 'ʧ'],
        description='/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/'
    )

    #/bl/ > /bɾ/
    word.sub('bl', 'br', description='Rhotacism: /l/ > /r/ after /b/')

    #/β/ strengthens to /v/ after a liquid /r, l/
    word.sub('(?<=[rl])β', 'v', '/β/ strengthens to /v/ after a liquid /r, l/ and before /r/')

    #/β/ assimilates to following /l/
    word.sub('βl', 'll', description='/β/ assimilates to following /l/')

    #/ow/ simplifies to /o/ before /b, β/
    word.sub('ow(?=[bβ])', 'ɔ', description='/ow/ simplifies to /ɔ/ before /b, β/')

    #/r/ > /ɾ/ when not geminate, word-initial or post-nasal
    word.multisub(
        patterns=['(?<=[mnɲŋ])r', '^r', '(?<!r)r(?!r)', 'rr'],
        repls=['rr', 'rr', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial or post-nasal'
    )

    #/js/ > /ʃ/ and raises preceding vowel
    word.multisub(
        patterns=['ɔjs', 'ɛjs', 'ajs', 'js'],
        repls=['oʃ', 'eʃ', 'ɛʃ', 'ʃ'],
        description='/js/ > /ʃ/ and raises preceding vowel'
    )

    #Syncope of word-final /e, o/ after intervocalic coronals
    #word.sub('(?<=[aeɛioɔu][tdðsznrl])[eɛ]$', '', 'Syncope of word-final /e/ after intervocalic coronals')
    word.sub(r'([aeɛioɔu]̃?[ŋnɾlzs]̪?)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals and /ŋ/')

    # Consonant cluster reduction: /str/ > /s/
    word.sub(r'st[rɾ]', r's', description='Consonant cluster reduction')

    return word

def GaPt2Galician(word, **kwargs):
    
    word.set_stage('Medieval Galician')
    word.set_stage('Modern Galician')

    #Word-final unstressed vowel reduction
    word.multisub(
        patterns=['(?<!ˈ)[ei]$', '(?<!ˈ)[ou]$', '(?<!ˈ)a$'],
        repls=['ɪ', 'ʊ', 'ɐ'],
        description='Word-final unstressed vowel reduction /e~i, o~u, a/ > /ɪ, ʊ, ɐ/'
    )
    
    #Nasal vowels in denasalize 
    word.sub(r'([aeɛioɔu])̃', r'\1', description='Nasal vowels denasalize')

    #Nasal place assimilation
    word.multisub(
        patterns=['ŋ(?=[tdszʃʒn])', 'ŋ(?=[pbm])', 'mn'],
        repls=['n', 'm', 'nn'],
        description='Nasal place assimilation'
    )

    #/a/ > /ɑ/ before /ŋ/
    word.sub('aŋ', 'ɑŋ', description='/a/ > /ɑ/ before /ŋ/')

    #Syncope of word-final /ʊ/ after intervocalic /ŋ/
    word.sub('(?<=[aɑɐeɛiɪoɔuʊ]ŋ)ʊ$', '', description='Syncope of word-final /ʊ/ after intervocalic /ŋ/')

    #/j̃/ undergoes fortition to /ɲ/ after /i/
    word.sub('(?<=i)j̃', 'ɲ', description='/j̃/ undergoes fortition to /ɲ/ after /i/')

    #Deletion of intervocalic /l, n/
    word.sub('(?<=[aɑɐeɛiɪoɔuʊ])[ln](?=[aɑɐeɛiɪoɔuʊ])', '', description='Deletion of intervocalic /l, n/')

    #Subsequent degemination of /l, n/
    word.transform(degeminate, phones=['n', 'l'], description='Degemination of /l, n/')

    #Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
    word.multisub(
        patterns=[r'e([ʃʒ])(?!$)'],
        #r'ɛ([ʎɲ])(?!$)'],
        repls=[r'ej\1'], #, r'ej\1'], 
        description='Diphthongization before /ʃ, ʒ/'
    )

    #/v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aɐɑeɛiɪoɔuʊjwrɾl])b'],
        repls=['b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    #Voiced sibilants devoice, as in Spanish
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z, ʒ/ > /s, ʃ/'
    )

    #/s̪/ > /θ/
    word.sub('s̪', 'θ', description='/s̪/ > /θ/')

    return word

def GaPt2Portuguese(word, regions=[], **kwargs):
    word.set_stage('Old Portuguese')
    
    # Verbal infinitives /-ir/ > /-er/ if any preceded by consonant except /n/, or /Cɾ/
    if word.pos == 'VERB':
        word.sub(r'([^ɾ][^naeɛioɔu])ˈiɾ$', r'\1ˈeɾ', description='Verbal infinitives: /-ir/ > /-er/')

    #Word-final /ŋ/ undergoes lenition to nasal glides /w̃/ or /j̃/ after non-high vowels
    word.multisub(
            patterns=['(?<=[ao]̃)ŋ$', '(?<=[eɛ]̃)ŋ$'], 
            repls=['w̃', 'j̃'], 
            description='Word-final /ŋ/ undergoes lenition to nasal glides /w̃/ or /j̃/ after non-high vowels'
    )
    # Then /õw̃/ changes to /ãw̃/
    word.sub('õw̃', 'ãw̃')

    #Deletion of /ŋ/ after nasalized vowels elsewhere
    word.sub('(?<=̃)ŋ', '', description='Deletion of /ŋ/ after nasalized vowels')
    
    #Resolution of nasal vowels in hiatus
    word.multisub(
        patterns=[
            r"ĩ(?=[aeou])", #nasal glide /j̃/ inserted between /ĩ/ and an oral vowel, e.g. <vinho>
            #r"ũa", # /m/ inserted between /ũ/ and /a/: /ũa/ > /ũma/
            r"ˈ([aeiou])̃\1", #stressed nasal followed by identical oral vowel becomes a single nasal vowel
            r"([aeiou])ˈ\1̃", #stressed nasal following identical oral vowel becomes a single nasal vowel
            r"ã[ou]", #/ão, ãu/ > nasal diphthong /ãw̃/
            r"ã[ei]", #/ãe, ãi/ > nasal diphthong /ãj̃/
            r"õ[ei]", #/õe, õi/ > nasal diphthong /õj̃/
            r'ẽ([oa])', #nasalization lost: /ẽo, ẽa/ > /ejo, eja/
            r"([aeou])̃(ˈ?)a(?!̃)", #Ṽa > Va 
            r"ũo", # /ũo/ simplifies to /ũ/
        ],
        repls=[
            r'ĩj̃',
            #r'ũma',
            r"ˈ\1̃",
            r"ˈ\1̃",
            r"ãw̃",
            r"ãj̃",
            r"õj̃",
            r'ej\1',
            r"\1\2a",
            r'ũ',
        ],
        description='Resolution of nasal vowels in hiatus'
    )

    #/ã/ > /ɐ̃/
    word.sub('ã', 'ɐ̃', description='/ã/ > /ɐ̃/')

    #/s̪, z̪/ merged with /s/
    word.multisub(
        patterns=['s̪', 'z̪(?=ˈ)', 'z̪'], 
        repls=['s', 'z', 's'], 
        description='/s̪, z̪/ merged with /s, z/')

    #Raising and diphthongization before /ʃ, ʒ/
    word.multisub(
        patterns=[r'ˈe(?=[ʃʒ])', r'ˈɛ(?=[ʃʒ])', r'ˈa(?=[ʃʒ])'],
        repls=['ˈej', 'ˈe', 'ˈaj'],
        description='Raising and diphthongization before /ʃ, ʒ/'
    )
    
    #Spirantization: /ʧ/ > /ʃ/
    word.sub('ʧ', 'ʃ', description='Spirantization: /ʧ/ > /ʃ/')

    #/r/ > /ʁ/
    word.sub('r', 'ʁ', description='/r/ > /ʁ/')

    #Deletion of intervocalic /l, n/
    word.sub('(?<=[aeɛioɔu])[ln](?=ˈ?[aeɛioɔu])', '', description='Deletion of intervocalic /l, n/')

    #Subsequent degemination of /l, n/
    word.transform(degeminate, phones=['n', 'l'], description='Degemination of /l, n/')

    #/ɔ/ raises to /o/ when preceding word-final /o/ in the next syllable
    #https://estudogeral.sib.uc.pt/bitstream/10316/102606/1/Directions-and-rhythms-of-linguistic-change-Vowel-alternation-and-number-inflexion-in-PortugueseEstudos-de-Linguistica-Galega.pdf
    word.sub(r'ɔ(?=[^ˈaɐeɛioɔuwj̃l]*o$)', 'o', description='/ɔ/ raises to /o/ when preceding word-final /o/ in the next syllable')

    #Final unstressed vowel reduction /a ɛ e ɔ o/ > /ɐ ɨ u/
    word.multisub(
        patterns=['(?<!ˈ)a$', '(?<!ˈ)[ɛe]$', '(?<!ˈ)[ɔou]$'],
        repls=['ɐ', 'ɨ', 'u'],
        description='Final unstressed vowel reduction'
    )

    #Unstressed /ow/ > /ɔ/
    word.sub('(?<!ˈ)ow', 'ɔ', description='Unstressed /ow/ > /ɔ/')

    #Modern Portuguese
    word.set_stage('Modern Portuguese')

    #/ʎ/ nasalized to /j̃/ after nasal vowels
    word.sub('(?<=̃)ʎ', 'j̃', description='/ʎ/ nasalized to /j̃/ after nasal vowels')
    
    #Resolution of identical vowels in hiatus
    word.sub(r'([aeɛioɔu]̃?)(ˈ)?\1', r'\2\1', description='Resolution of identical vowels in hiatus')

    #Resolution of other vowels in hiatus: /eo/ > /o/
    word.multisub(
        patterns=[r'(?<!ˈ)[ɨie](ˈ)?([ui])', r'[aɐ](ˈ)?([ɛe])', r'u(ˈ)?([oɔ])', r'([ɛe])([aɐ])',],
        repls=[r'\1\2', r'\1\2', r'\1\2', r'\1j\2'],
        description='Resolution of hiatus'
    )
    #word.sub(r'([aɐeɛiɨoɔu]̃?)(ˈ)?([aeɛioɔu]̃?)(?!$)', r'\2\3', description='Resolution of hiatus')

    #Diphthongization: /Vu, Vo/ > /Vw/
    word.sub('(?<=[aeɛɔ])[uo]', 'w', description='Diphthongization: /Vu, Vo/ > /Vw/')

    #/uj/ > /u/
    word.sub('uj', 'u', description='/uj/ > /u/')

    #/s/ > /ʃ/ before obstruents
    word.sub('s(?=[ptk])', 'ʃ', description='/s/ > /ʃ/ before obstruents')

    #/s, z/ > /ʃ/ word-finally
    word.multisub(
        patterns=['s$', 'z$'],
        repls=['ʃ', 'ʃ'], #ʒ
        description='/s, z/ > /ʃ/ word-finally'
    )

    #/l/ darkens to /ɫ/ in syllable coda
    word.sub_syl('l$', 'ɫ', syl_type='CLOSED', description='/l/ darkens to /ɫ/ in syllable coda') 
 
    #Diphthongs raise: /ɛj, ɔj/ > /ej, oj/
    word.multisub(
        patterns=['ɔj', 'ɛj'],
        repls=['oj', 'ej'],
        description='Diphthongs raise: /ɛj, ɔj/ > /ej, oj/'
    )

    if 'Brazil' not in regions:
        word.set_stage('European Portuguese')

        #Nasal vowels in open syllables denasalize when following syllable starts with nasal
        word.sub(r'̃(?=([mnɲŋ]|j̃)ˈ?[aɐeɛiɨoɔu])', r'', description='Nasal vowels in open syllables denasalize')
        #/j̃/ undergoes fortition to /ɲ/ after /i/
        word.sub('(?<=[iu])j̃', 'ɲ', description='/j̃/ undergoes fortition to /ɲ/ after /i, u/')

        #Unstressed vowel reduction: /a e i o/ > /ɐ ɨ u/
        word.multisub(
            patterns=['(?<!ˈ)a(?!̃)', '(?<!ˈ)e(?!̃)', '(?<!ˈ)i(?![mnɲŋl̃])', '(?<!ˈ)o(?![w̃])'],
            repls=['ɐ', 'ɨ', 'ɨ', 'u'],
            description='Unstressed vowel reduction: /a, e, i, o/ > /ɐ, ɨ, u/'
        )

        #/uˈV/ > /uˈV/
        word.sub('u(?=ˈ[aeɛioɔ])', 'w', description='Diphthongization: /uˈV/ > /wˈV/')

        #Initial /ɨ/ is fronted to /i/
        word.sub('^ɨ', 'i', description='Initial /ɨ/ is fronted to /i/')
    
        #Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
        word.multisub(
            patterns=[r'e(̃)?([ʎɲʃʒ])(?!$)', r'ɛ(̃)?([ʎɲ])(?!$)'],
            repls=[r'e\1j\2', r'e\1j\2'], 
            description='Diphthongization before /ʎ, ɲ, ʃ, ʒ/'
        )

        #Diphthong shifts
        word.sub(r'e(̃)?j(̃)?', r'ɐ\1j\2', description='Diphthong raising: /ej, ẽj̃/ > /ɐj, ɐ̃j̃/')
    
    else: #Brazil
        word.set_stage('Brazilian Portuguese')

        #/ɨ/ > /i/
        word.sub('ɨ' ,'i')
    
        #Unstressed vowel reduction /a ɛ ɔ/ > /ɐ e o/
        word.multisub(
            patterns=[r'(ˈ.+)a', '(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
            repls=[r'\1ɐ', 'e', 'o'],
            description='Unstressed vowel reduction: /a, ɛ, ɔ/ > /ɐ, e, o/'
        )

        #Dark /ɫ/ is vocalized to /w/ in Brazil
        word.sub('ɫ', 'w', description='Dark /ɫ/ is vocalized to /w/')

        #/ɲ/ > /j̃/
        word.sub('ɲ', 'j̃')

        #Lenition of voiced stops is reversed
        word.multisub(
            patterns=['β', 'ð', 'ɣ'],
            repls=['b', 'd', 'ɡ'],
            description='Lenition of voiced stops is reversed'
        )

        #Brazilian palatalization: /t, d/ > /ʧ, ʤ/ before /i/
        word.multisub(
            patterns=['t(?=ˈ?i)', 'd(?=ˈ?i)'],
            repls=['ʧ', 'ʤ'],
            description='Palatalization: /t, d/ > /ʧ, ʤ/ before /i/'
        )

        #/ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/
        word.sub_syl('ɾ$', 'h', syl_type='CLOSED', description='Debuccalization: /ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/')
        word.multisub(
            patterns=['ʁ', 'h(?=[bvdʤzʒɡlʎmnɲŋ])'],
            repls=['h', 'ɦ'],
            description='Debuccalization: /ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/'
        )

        #Insertion of /j/ before word-final sibilants /s, z, ʃ, ʒ/ (unless preceded by a palatal or /i/)
        word.sub('(?<![jĩ])(?=[szʃʒ]$)', 'j', exception=['[ʎɲj]ˈ?[aɐeɛioɔu]̃?j[szʃʒ]$'], description='Insertion of /j/ before word-final sibilants')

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
    
    #/o/ > /u/ before /r/ and palatals
    #word.sub(r'o(?=[rjʎʦʣʧʤʃʒ])', 'u', description='/o/ > /u/ before /r/ and palatals')
    #/o/ > /u/ except before nasals
    word.sub('o(?![mnɲŋ])', 'u', description='/o/ > /u/ except before nasals')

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
    word.sub('(?<=[aeɛəioɔujwː])b(?!l)', 'v', description='/b/ > /v/ postvocalically')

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
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ'], description='Voiced stops devoice word-finally')

    #Final /k/ > /c/
    word.sub('(?<![nŋk])k$', 'c', description='Final /k/ > /c/')

    #Palatalization: /ka, ɡa/ > /ca, ɟa/ 
    word.multisub(
        patterns=['k+(?=ˈ?a)', '^ɡ+(?=ˈ?a)', 'ɡ+(?=ˈ?a)'], 
        repls=['c', 'ɟ', 'j'], 
        description='Velar palatalization before /a/: /ka, ɡa/ > /ca, ɟa, ja/'
    )

    return word

def Oil(word, **kwargs):
    word.set_stage('Oïl')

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
        description='/ɛj, je/ raised and simplified to /i/ before palatals'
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
    #/v/ also weakens to /j/ before another obstruent (unsure)
    word.sub('v(?=[pbtdkɡfvszʃʒh])', 'j', description='/v/ weakens to /j/ before another obstruent')

    # /aː/ > /ɛː/ (not before nasals or palatals)
    word.sub('aː(?![mnɲʎj]|.ʲ)', 'ɛː')

    #Other patalized consonants lose palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    #Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of Gallo-Romance vowel length')

    #/ɔ/ lengthened to /ɔː/ before /v, z/ (or all voiced fricatives?)
    word.sub('ɔ(?=[vðzʒɣ])', 'ɔː', description='/ɔ/ lengthened before voiced fricatives')

    #/j/ inserted between /i/ and /a/ in hiatus (unsure)
    word.sub(r'i(ː)?(ˈ)?a', r'i\1j\2a', description='/j/ inserted between /i/ and /a/ in hiatus')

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

    #/u/ > /y/ (except before a nasal + consonant)
    word.sub('u(?!j?[mnɲŋ][^ˈaeɛəioɔuymnɲŋ])', 'y', description='/u/ > /y/')

    #/ɡ/ > /ɣ/ between high(-mid) front vowels
    word.sub('(?<=[iyeɛ])ɡ(?=ˈ?[iyeɛ])', 'ɣ', description='/ɡ/ > /ɣ/ between high(-mid) front vowels')

    #/u/ > /uj/ before /NC/ (needed for <point> but unsure still)
    word.sub('u(?=[mnɲŋ][^ˈaeɛəioɔuy]($|[ˈaeɛəioɔuy]))', 'uj', description='/u/ > /uj/ before /NC/')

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

    return word

def Oil2FrancoProvencal(word, **kwargs):
    word.set_stage('Franco-Provençal')

    #/ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʧ', 'ʤ'],
        repls=['s', 'z', 'ʃ', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʧ, ʤ/ > /s, z, ʃ, ʒ/'
    ) #dental?

    #Denasalization of nasal vowels in open syllables
    word.sub_syl('̃', '', syl_type='OPEN', description='Denasalization of nasal vowels in open syllables')

    #Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub('̃[nmɲŋ]', '̃', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    # /ã/ > /ɑ̃/
    word.sub('ã', 'ɑ̃')

    # /ɔ/ > /ø/ before /r/
    word.sub('ˈɔ(?=r)', 'ˈø', description='/ɔ/ > /ø/ before /r/')

    #/r/ > /ʁ/
    word.sub('r+', 'ʁ', description='/r/ > /ʁ/')

    # loss of final /t/ (which others?)
    word.sub('t$', '', description='Loss of final /t/')

    return word

def Oil2OldFrench(word, **kwargs):

    #EARLY OLD FRENCH
    #word.set_stage('Early Old French')

    #OLD FRENCH, c. 1100
    word.set_stage('Old French')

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

    #/ij/ > /ej/ word medially (unsure)
    word.sub(r'i(ː)?j', r'e\1j', description='Lowering of /i/ to /e/ before /j/ word medially')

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

    #Loss of /s, z/ before another consonant (passing first through /h/), lengthens preceding vowel
    #/s, z/ > /h/ > /ː/
    word.sub('(?<=[aɑeɛəioɔuy])[sz](?=[^ˈaɑeɛəioɔuy])', 'h', description='Pre-consonantal /s, z/ debuccalize to /h/')
    word.sub('(?<=[aɑeɛəioɔuy])h(?=[^ˈaɑeɛəioɔuy])', 'ː', description='Loss of pre-consonantal /h/, lengthens preceding vowel')

    #Unstressed /e/ > /ə/ (except before a palatal or /r/?)
    word.sub_syl('(?<!ˈ)[eɛ](?![ːʧʤʦʣjʎɲ]|(r[^ˈaɑeɛəioɔuy]))', 'ə', syl_type='ALL', use_context=True, description='Unstressed /e/ > /ə/')

    #LATE OLD FRENCH, c. 1250–1300
    word.set_stage('Late Old French')

    # Verbal infinitives in /-vrə/ lose the /v/ > /-rə/
    if word.pos == 'VERB':
        word.sub('vrə$', 'rə', description='Verbal infinitives in /-vrə/ > /-rə/')

    #/o/ > /u/ (not when in a diphthong)
    word.sub('o(?=$|[^jw])', 'u', description='/o/ > /u/')

    #/ew, we/ > /œ/ (blocked if vowel is nasal or if part of triphthong /wew/)
    word.multisub(
        patterns=[r'(?<!w)ˈew', r'w(ˈ)?e(?![̃w])'],
        repls=[r'ˈœ', r'\1œ'],
        description='/ew, we/ > /œ/'
    )

    #/kw, ɡw/ > /k, ɡ/
    word.sub('(?<=[kɡ])w', '', description='/kw, ɡw/ > /k, ɡ/')

    #Rising diphthongs emerge
    word.set_rule(
        patterns=['yj', 'uj', 'ỹj', 'ũj'],
        repls=['ɥi', 'wi', 'ɥĩ', 'wĩ'],
        description='Rising diphthongs emerge: /yj, ỹj, uj, ũj/ > /ɥi, ɥĩ, wi, wĩ/'
    )

    #Word-final /el/ > /ɛw/ (but not /jel/)
    word.multisub(
        patterns=[r'([^j])ˈel$', r'(?<=[^ˈj])el$'],
        repls=[r'\1ɛw', 'ɛw'],
        description='Word-final /el/ > /ɛw/'
    )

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

    # Voiced stops devoice word-finally
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'v', 'ð', 'z', 'ɣ', 'ʤ'], description='Voiced obstruents devoice word-finally')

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

    #Stressed vowels lengthened before /r/ in closed syllables
    word.sub_syl('(?<=ˈ[aeɛioɔu])(?=r)', 'ː', syl_type='CLOSED', description='Stressed vowels lengthened before /r/ in closed syllables')

    return word

def Rhaeto2Romansch(word, **kwargs):
    word.set_stage('Romansch')

    #Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ/
    word.multisub(
        patterns=['(?<!^)jˈe(?!j)', 'wˈo'],
        repls=['ˈɛ', 'ˈɔ'],
        description='Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ/'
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

    #/ʤ/ > /ʥ/
    word.sub('ʤ', 'ʥ')

    #/jt/ > /tʲ/
    word.sub('jt', 'tʲ', description='Palatalization: /jt/ > /tʲ/')

    #Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː(?!r)', '', description='Loss of Gallo-Romance vowel length except before /r/')

    #/a/ > /aw/ before nasals
    word.multisub(
        patterns=['ˈa(?=n)', 'ˈe(?=n)'],
        repls=['ˈaw', 'ˈaj'],
        description='Diphthongization of stressed vowels before nasals: /a, e/ > /aw, aj/'
    )

    #/l/ > /ɫ/ > /w/ in syllable coda'
    word.sub_syl(r'([aeɛioɔuy]+.*)l(?!$)', r'\1w', syl_type='CLOSED', use_context=True, description='/l/ > /ɫ/ > /w/ in syllable coda')

    #/ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    #/ɔ/ fronts to /ɛ/ before /ʎ/
    word.sub('ɔ(?=ʎ)', 'ɛ', description='/ɔ/ fronts to /ɛ/ before /ʎ/')

    #/u/ > /y/ > /i/
    word.sub('u', 'y', description='/u/ > /y/')
    word.sub('y', 'i', description='/y/ > /i/')

    #/o/ > /u/ before palatals /ɲ, ʎ/
    word.sub('o(?=[ʎɲ])', 'u', description='/o/ > /u/ before palatals /ɲ, ʎ/')

    #/l/ palatalizes to /ʎ/ word-initially before /i/
    word.sub('^l(?=ˈ?i)', 'ʎ', description='/l/ palatalizes to /ʎ/ word-initially before /i/')

    #/sʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʧ, ʤ, ʨ/
    word.multisub(
        patterns=['sʲ', 'ʦʲ', 'ʣʲ', 'tʲ'],
        repls=['ʃ', 'ʧ', 'ʤ', 'ʨ'],
        description='/sʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʧ, ʤ, ʨ/'
    )
    
    # Initial /s/ > /ʃ/ before plosives
    word.sub('^s(?=[ptk])', 'ʃ', description='Initial /s/ > /ʃ/ before plosives')

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'ʥ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')

    #Unstressed vowels are reduced to /ə/
    word.sub('(?<!ˈ)[aeɛioɔu]', 'ə', description='Unstressed vowels are reduced to /ə/')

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

def ItaloDalmatian(word, **kwargs):
    
    word.set_stage('Italo-Dalmatian')

    # /ŋ/ assimilates in place to adjacent consonants
    word.multisub(
        patterns=['ŋ(?=[ʦʣʧʤʃʒʎ]|.ʲ)', 'ŋ(?=[tdszrl])', 'ŋ(?=[pbfv])'],
        repls=['ɲ', 'n', 'm'],
        description='/ŋ/ assimilates in place to adjacent consonants'
        )

    #Verbal endings in /-s/ shift to /-i/
    if word.pos == 'VERB':
        word.sub('[aeɛiɪ]s$', 'i', description='Verbal endings in /-Vs/ shift to /-i/')

    #/ŋ[kɡ]/ lengthens preceding vowel
    word.multisub(
        patterns=['(?<=[aeɛiɪoɔuʊ])(?=ŋ[kɡ])', 'ɪː', 'ʊː', 'ɛː', 'ɔː'],
        repls=['ː', 'iː', 'uː', 'eː', 'oː'],
        description='/ŋk, ŋɡ/ lengthens preceding vowel'
    )
    
    #Initial /ɪ/ deletes before /sC/ sequence
    word.sub('^ɪs(?=[^ˈaeɛiɪoɔuʊ])', 's', description='Initial /ɪ/ deletes before /sC/ sequence')

    #Loss of vowel length
    word.sub('ː', '', description='Loss of vowel length')

    #Palatalized stops become affricates: /tʲ, dʲ, kʲ, ɡʲ/ > /ʦ, ʣ, ʧ, ʤ/
    word.multisub(
        patterns=['skʲ', 'kʲ', 'ɡʲ', '^tʲ', 'tʲ', '^dʲ', 'dʲ', r'([ʃʧʤʦʣ])j'],
        repls=['ʃ', 'ʧ', 'ʤ', 'ʧ', 'ʦ', 'ʤ', 'ʣ', r'\1\1'],
        description='Assibilation of palatalized stops: /tʲ, dʲ, kʲ, ɡʲ, skʲ/ > /ʦ, ʣ, ʧ, ʤ, ʃ/'
    )

    #Loss of posttonic /i, ɪ, e, ɛ/ in medial syllables
    # except in verbs, e.g. IT <scrivere>
    if word.pos != 'VERB':
        word.sub(r'(ˈ.*[aeɛiɪoɔuʊ][^ptkbdɡfvszr]*[ptkbdɡfvszr])[iɪeɛ](?=[ptkbdɡfvszr][aeɛiɪoɔuʊ])', r'\1', description='Loss of post-tonic /i, ɪ, e, ɛ/ between obstruents and /r/ in medial syllables')

    #Lenition in certain consonant clusters
    word.multisub(
        patterns=['pd'],
        repls=['vj'],
        description='Lenition in certain consonant clusters'
    )

    #Consonant clusters become geminates
    word.multisub(
        patterns=['[pk]t', '[pk][ʦʧ]', 'ks(?=a)', 'ks(?=[oʊ])', 'mn', 'ɡn', 'ŋn'],
        repls=['tt', 'ʧʧ', 'ʃʃ', 'ss', 'nn', 'ɲɲ', 'ɲɲ'],
        description='Consonant clusters become geminates'
    )

    #/j/ > /ʤ/ before stressed vowels
    word.sub('jˈi', 'ʤˈi', description='Fortition: /j/ > /ʤ/ before stressed /i/')

    #/kʎ, pʎ, bʎ, fʎ/ > /(k)kj, (p)pj, (b)bj, (f)fj/ (geminated when not word initial)
    word.sub(r'([pbkɡf])ʎ', r'\1j', description='/pʎ, bʎ, fʎ, kʎ, ɡʎ/ > /pj, bj, fj, kj, ɡj/')

    # Invervocalic plosives geminated before glides
    word.sub(r'([aeɛiɪoɔuʊ])([pbkɡf])([jw])(?!ˈ)', r'\1\2\2\3', description='Invervocalic plosives geminated before glides')

    #Word medial palatalized labials become affricates (rules modified from French)
    #/vʲ/ > /ʤ/
    # alternatively for pioggia: *pʎowja > pʎoja > pʎoʤa > pjoʤa > pjoʤʤa
    # word.multisub(
    #     patterns=['(?<=[aeɛioɔu])[v]ʲ'],
    #     repls=['ʤ'],
    #     description='Word medial palatalized labials become affricates: /vʲ/ > /ʤ/'
    # )

    #/eji, ej/ > /i, e/
    word.multisub(
        patterns=['ej[iɪ]', r'[iɪeɛ]j(ˈ?)[iɪeɛ]'],
         #'ej', 'ije', 'ijˈe', 'iji'],
        repls=['i', r'\1e'],
        #'e', 'ˈe', 'e'],
        description='Monophthongization: /eji, ije, iji, (e)je/ > /i, e, e, e/'
    )

    #Word-initial /j/ > /ʤ, ʣ/
    word.sub('^j', 'ʤ', description='Word-initial /j/ > /ʤ/')
    word.sub('(?<=[aeɛiɪoɔuʊ])j(?=ˈ?[aeɛiɪoɔuʊ])', 'ʣ', description='Intervocalic /j/ > /ʣ/')


    #Depalatalization: /Cʲ/ > /Cj, C/
    word.multisub(
        patterns=['lʲ', 'r?ʲ'],#'(?<!r)ʲ'
        repls=['l', 'j'],
        description='Depalatalization: /Cʲ/ > /Cj, C/'
    )

    #Cluster simplification: /rj/ > /j/
    #word.sub('rj', 'j', description='Cluster simplification: /rj/ > /j/')

    #/ʎ, ɲ, ʃ, ʦ, ʣ, ʤ/ always geminated intervocalically
    word.multisub(
        patterns=[
            '(?<=[aeɛiɪoɔuʊ])ʎ(?=ˈ?[aeɛiɪoɔuʊ])', 
            '(?<=[aeɛiɪoɔuʊ])ɲ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʃ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʦ(?=ˈ?[aeɛiɪoɔuʊ])',
            '(?<=[aeɛiɪoɔuʊ])ʣ(?=ˈ?[aeɛiɪoɔuʊ])'],
        repls=['ʎʎ', 'ɲɲ', 'ʃʃ', 'ʦʦ', 'ʣʣ'],
        description='/ʎ, ɲ, ʃ, ʦ, ʣ/ always geminated intervocalically'
    )

    return word


def ItaloDalmatian2Corsican(word, **kwargs):
    word.set_stage('Corsican')
    
    return word 


def ItaloDalmatian2Italian(word, **kwargs):
    word.set_stage('Italian')

    #/ɪ, ʊ/ > /e, o/ in unstressed syllables
    #/ɪ/ > /i/ in posttonic, non-final syllables
    word.multisub(
        patterns=[r'(ˈ.+)ɪ(?=.*[aeɛiɪoɔuʊ])', 'ɪ', 'ʊ'],
        repls=[r'\1i', 'e', 'o'],
        description='Vowel shift: /ɪ, ʊ/ > /e~i, o/'
    )

    #Italian Lenition 
    def ItalianLenition(form, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}):
        original = form[:]
        #Iterate through word and count syllables and record indices of vowels and stress
        vowels_i = []
        stressed_i = []
        for i in range(len(form)):
            ch = form[i]
            if ch in ['a', 'e', 'ɛ', 'i', 'o', 'ɔ', 'u', 'ˌ']:
                if ch == 'ˌ':
                    vowels_i.append(i-1)
                else:
                    vowels_i.append(i)
            if ch == "ˈ":
                stressed_i.append(i+1)
        try:
            stressed_i = stressed_i[0]
        except IndexError:
            vowel_i = vowels_i[0]
            stressed_i = vowel_i
            print(f'Warning: form /{form}/ has no marked stress: defaulting to first vowel: /{original[:vowel_i]}ˈ{original[vowel_i:]}/')

        for target, reflex in lenition_dict.items(): 
            # Lenition:
            # - between stressed and unstressed /a/: /p, t, k, b/ > /b, d, ɡ, v/
            form = re.sub(f'(?<!ˈ)a{target}(?=ˈa)', f'a{reflex}', form)
            form = re.sub(f'(?<=ˈ)a{target}(?=a)', f'a{reflex}', form)
            
        #- after unstressed /a/, before stressed /o/
        #    /k/
        form = re.sub('(?<!ˈ)akˈo', 'aɡˈo', form)

        #- after unstressed/a/, before stressed /e/
        #    /t/
        form = re.sub('(?<!ˈ)atˈe', 'adˈe', form)

        #- after stressed /a/, followed by /r/
        #   /t/
        form = re.sub('(?<=ˈ)atr', 'adr', form)

        #- after stressed /i, e, u/, followed by unstressed /a/
        form = re.sub(r'ˈ([iue])ka', r'ˈ\1ɡa', form)

        #- after stressed vowel (/e/, others?), followed by /r/: /ɡ/ > /j/
        form = re.sub('(?<=ˈ[aeɛioɔu])ɡ(?=r)', 'j', form) 

        #Paroxytone rules only
        if len(vowels_i) >= 2:
            if vowels_i[-2] == stressed_i: #stressed vowel index equals index of penultimate vowel
                form = re.sub('ˈako', 'ˈaɡo', form)

            #Proparoxytones rules only
            # elif vowels_i[-3] == stressed_i: #stressed vowel index equals index of antepenultimate vowel


        return form

    word.transform(ItalianLenition, lenition_dict={'b':'v', 'p':'b', 't':'d', 'k':'ɡ'}, description='Italian sporadic VC(r)V lenition')

    #Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables (not after /ʧ, ʤ/)
    word.sub_syl('(?<![ʧʤ])ˈɔ', 'wˈɔ', syl_type='OPEN', description='Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables')
    word.sub_syl('(?<![ʧʤ])ˈɛ', 'jˈɛ', syl_type='OPEN', description='Stressed /ɔ, ɛ/ > /wɔ, jɛ/ in open syllables')

    #/au̯/ > /ɔ/
    word.sub('au̯', 'ɔ', description='/au̯/ > /ɔ/')

    #Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/
    word.multisub(
        patterns=['ˈaw', 'aw'],
        repls=['ˈɔ', 'u'],
        description='Stressed /ˈaw/ > /ɔ/, unstressed /aw/ > /u/'
    )

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #Vowel raising before palatals: /o/ > /u/
    word.multisub(
        patterns=['o(?=[jʎɲ])'],
        repls=['u'],
        description='Vowel raising before palatals: /o/ > /u/'
    )

    return word

def SouthernItalian(word, **kwargs):
    word.set_stage('Southern Italian')

    #/au̯/ > /aw/
    word.sub('au̯', 'aw', description='/au̯/ > /aw/')

    #Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    #/pj/ > /kj/
    #word.sub('pj', 'kj', description='/pj/ > /kj/')

    #Labial palatalization: /pj, bj, ʤ, mbj/ > /kj, j, j, nʤ/
    word.multisub(
        patterns=['pj', 'mbj', 'bj'],
        repls=['kj', 'nʤ', 'j'], 
        description='Labial palatalization: /pj, bj, mbj/ > /kj, j, nʤ/'
    )

    #/ʣ/ merged with /ʦ/, except after /n/
    word.sub('(?<!n)ʣ', 'ʦ', description='/ʣ/ merged with /ʦ/, except after /n/')

    #Rhotacism/d-tapping: single intervocalic /d/ > /ɾ/
    word.sub('(?<=[aeɛiɪoɔuʊ])d(?=ˈ?[aeɛiɪoɔuʊ])', 'ɾ', description='Rhotacism: single intervocalic /d/ > /ɾ/')

    return word

def SouthItalian2Neapolitan(word, **kwargs):
    word.set_stage('Neapolitan')

    #/ɪ, ʊ/ > /e, o/ in unstressed syllables
    #/ɪ/ > /i/ in posttonic, non-final syllables
    word.multisub(
        patterns=[r'(ˈ.+)ɪ(?=.*[aeɛiɪoɔuʊ])', 'ɪ', 'ʊ'],
        repls=[r'\1i', 'e', 'o'],
        description='Central Italian vowel shift: /ɪ, ʊ/ > /e~i, o/'
    )

    #Palatal strengthening: /ɡj, nʤ/ > /j, ɲɲ/
    word.multisub(
        patterns=['(?<![nŋ])ɡj', 'nʤ'],
        repls=['j', 'ɲɲ'],
        description='Palatal strengthening: /ɡj, nʤ/ > /j, ɲɲ/'
    )

    #/m/ always geminated intervocalically
    word.sub('(?<=[aeɛəioɔu])m(?=ˈ?[aeɛəioɔu])', 'mm', description='/m/ always geminated intervocalically')

    #Stressed /ɔ/ > /wɔ/ in open syllables (not after /ʧ, ʤ/)
    word.sub_syl('(?<![ʧʤ])ˈɔ', 'wˈɔ', syl_type='OPEN', description='Stressed /ɔ/ > /wɔ/ in open syllables')

    #/r/ > /ɾ/ intervocalically
    word.sub('(?<=[aeɛioɔu])r(?=ˈ?[aeɛioɔu])', 'ɾ', description='/r/ > /ɾ/ intervocalically')

    #Posttonic vowels are reduced to /ə/
    # while re.search('(ˈ.+)[aeɛioɔu](?![wj])', word.form):
    #     word.sub('(ˈ.+)[aeɛioɔu](?![wj])', r'\1ə', description='Posttonic vowels are reduced to /ə/')
    #Vowel reduction: 
    # 7 stressed vowels /a, e, ɛ, i, o, ɔ, u/
    # 4 unstressed non-final vowels /a, i, u, ə/
    # 3 unstressed final vowels /i, u, ə/
    #https://en.wikipedia.org/wiki/Vowel_reduction#:~:text=in%20stressed%20syllables.-,Neapolitan,in%20this%20position%20to%20three.
    word.multisub(
        patterns=['(?<=[^ˈ])a$', '(?<=[^ˈ])[eɛoɔ]'],
        repls=['ə', 'ə'],
        description='Unstressed vowel reduction'
    )

    #/kw, ɡw/ > /k, ɡ/ before /ə/ (<cinche>, <sanghe>)
    #word.sub(r'([kɡ])w(?=ˈ?[ə])', r'\1', description='/kw, ɡw/ > /k, ɡ/ before /ə/')
    word.multisub(
        patterns=['(?<!k)kw', r'(?<!a)(ŋ)?ɡw'], 
        repls=['k', r'\1ɡ'],
        description='/kw, ɡw/ > /k, ɡ/'
    )

    #Metathesis of /r/: /C(r)VCrV/ > /CrVCV/ (copied from Sardinian, plus schwa)
    word.sub(r'([ptkf])(r?)(ˈ?)([aeɛəioɔu])([ptk])r(ˈ?)([aeɛəioɔu])', r'\1r\3\4\5\6\7', description='Metathesis of /r/: /C(r)VCrV/ > /CrVCV/')

    #Final /ˈVɾə/ > /ˈV/
    if word.pos == 'VERB':
        word.sub(r'(ˈ[aeɛəioɔu])ɾə', r'\1', description='Final /ˈVɾə/ > /ˈV/ in verbs')

    return word

def SouthItalian2Sicilian(word, **kwargs):
    
    word.set_stage('Sicilian')

    # /ɪ, ʊ/ > /i, u/
    word.multisub(
        patterns=['ɪ(?!$)', 'ʊ(?!$)'],
        repls=['i', 'u'],
        description='/ɪ, ʊ/ > /i, u/'
    )

    #/pj, kj, ɡj, ʤ/ palatalize to /cj, ɟj, j/
    word.multisub(
        patterns=[r'kkj', 'kj', 'ɡɡj', 'ɡj', 'ŋ[ɡɟ]j', '(?<!n)ʤ', 'fj'],
        repls=['ccj', 'cj', 'ɟɟj', 'ɟj', 'ɲɲ', 'j', 'ç'],
        description='/pj, fj, kj, ɡj, ŋɡj, ʤ/ palatalize to /cj, ç, ɟj, ɲɲ, j/'
    )

    #/vj/ simplifies to /v/ (<chiova>?)
    word.sub('vj(?=a)', 'v', description='/vj/ simplifies to /v/')

    #/m/ always geminated intervocalically
    word.sub('(?<=[aeɛəioɔu])b(?=ˈ?[aeɛəioɔu])', 'v', description='/b/ > /v/ intervocalically')

    #Spirantization: /ʧ/ > /ɕ/ (but not geminate)
    word.sub('(?<![ʧ])ʧ(?!ʧ)', 'ɕ', description='Spirantization: /ʧ/ > /ɕ/')

    #/l/ > /w/ in syllable coda
    word.sub('l(?=[^ˈaeɛiɪoɔuʊ]{2,})', 'w', description='/l/ > /w/ before consonant clusters')

    #Vowel raising before palatals and sonorants: /e, o/ > /i, u/
    word.multisub(
        patterns=['e(?=[ʎɲcɟɕʃrnl])', 'o(?=[jʎɲcɟɕʃrnl])', r'([cɟç])j(ˈ)?i'],
        repls=['i', 'u', r'\1\2i'],
        description='Vowel raising before palatals and coronal sonorants: /e, o/ > /i, u/'
    )

    #/aw/ > /a/ before palatals
    word.sub('aw(?=[ʎɲcɟɕʃ])', 'a', description='/aw/ > /a/ before palatals')

    #/ll/ > /ɭɭ/ > /ɖɖ/
    word.sub('ll', 'ɭɭ')
    word.sub('ɭɭ', 'ɖɖ')

    #/(t)tr, (d)dr, str, sdr/ > /(ʈ)ʈɹ, (ɖ)ɖɽ, ʂʂɽ, ʐʐɽ/
    word.multisub(
        patterns=['ttr', '(?<!s)tr', 'ddr', '(?<!s)dr', '(?<!^)str', '(?<!^)sdr'],
        repls=['ʈʈɽ', 'ʈɽ', 'ɖɖɽ', 'ɖɽ', 'ʂʂɽ', 'ʐʐɽ'],
        description='/(t)tr, (d)dr, str, sdr/ > /(ʈ)ʈɹ, (ɖ)ɖɽ, ʂʂɽ, ʐʐɽ/'
    )

    #/n/ > /ɳ/ before retroflex /ʈ, ɖ/
    word.sub('n(?=[ʈɖ])', 'ɳ', description='/n/ > /ɳ/ before retroflex /ʈ, ɖ/')

    #/st, sp, sk/ > /ʃt, ʃt, ʃk/
    word.sub(r's(?=[ptk])', 'ʃ', description='/st, sp, sk/ > /ʃt, ʃt, ʃk/')

    #/rr/ > /ʐʐ/
    #Word-initial /r/ > /ʐ/
    word.multisub(
        patterns=['rr', '^r'],
        repls=['ʐʐ', 'ʐ'],
        description='Geminate and word-initial /r/ > /ʐ/'
    )

    #Final vowel reduction
    word.multisub(
        patterns=['[ei]$', '[ou]$'],
        repls=['ɪ', 'ʊ'],
        description='Final vowel reduction: /e, i, o, u/ > /ɪ, ʊ/'
    )

    return word

def EasternRomance(word, **kwargs):
    
    word.set_stage('Eastern Romance')

    #Initial /j/ > /ʤ/
    word.sub('^j', 'ʤ', description='Initial /j/ > /ʤ/')

    #Raising of pretonic mid vowels before nasals
    word.multisub(
        patterns=['[ɪeɛ](?=[nɲŋ])', '[ʊeɔ](?=[nɲŋ])'],
        repls=['i', 'u'],
        description='Raising of mid vowels before nasals'
    )

    #Diphthongization of stressed /ɛ/ > /je/
    word.sub('ˈɛ', 'jˈe', description='Diphthongization of stressed /ɛ/ > /je/')

    #/ɪ, ɛ, ɔ, ʊ/ > /e, e, o, u/
    word.multisub(
        patterns=['ɪ', 'ɛ', 'ɔ', 'ʊ'],
        repls=['e', 'e', 'o', 'u'],
        description='Eastern Romance vowel shift: /ɪ, ɛ, ɔ, ʊ/ > /e, e, o, u/'
    )

    #Labialization lost before front vowels
    word.sub('ʷ(?=ˈ?[ieɛ])', '', description='Labialization lost before front vowels')
    
    #/kʷ, ɡʷ/ > /p, b/
    word.multisub(
        patterns=['kʷ', 'ɡʷ'], 
        repls=['p', 'b'], 
        description='Labialized velars /kʷ, ɡʷ/ become labial stops /p, b/'
    )

    #/kt, ɡn, ŋn, ks, sk/ > /pt, mn, mn, ps, ʃt/
    word.multisub(
        patterns=['kt', '[ɡŋ]n', 'ks', 'sk'],
        repls=['pt', 'mn', 'ps', 'ʃt'],
        description='/kt, ɡn, ŋn, ks, sk/ > /pt, mn, mn, ps, ʃt/'
    )

    #Velar palatalization
    word.multisub(
        patterns=['kj?(?=ˈ?[eɛiy])', 'ɡj?(?=ˈ?[eɛiy])'],
        repls=['ʧ', 'ʤ'],
        description='Velar palatalization before front vowels: /k, ɡ/ > /ʧ, ʤ/'
    )

    #Coronal palatalization
    word.multisub(
        patterns=[r't[jʲ]', r't(ˈ)?i', r'd[jʲ]', r'd(ˈ)?i', r's[jʲ]', r's(ˈ)?i'],
        repls=['ʦ', r'ʦ\1i', r'ʣ', r'ʣ\1i', r'ʃ', r'ʃ\1i'],
        description='Coronal palatalization before /i, j/: /t, d, s/ > /ʦ, ʣ, ʃ/'
    )

    #Nasal place assimilation
    word.multisub(
        patterns=['[mnɲŋ](?=[pbvfm])', '[mnɲŋ](?=[tdʦʣʧʤszʃʒlr])', '[mnɲŋ](?=[kɡxŋ])'],
        repls=['m', 'n', 'ŋ'],
        description='Nasal place assimilation'
    )

    #/y/ from Greek loanwords > /u/
    word.sub('y', 'u', description='/y/ from Greek loanwords > /u/')

    #/a/ > /ɨ/ (except stressed word initially? unsure)
    word.sub('(?<!^ˈ)a(?=[mnɲŋ])', 'ɨ', description='/a/ > /ɨ/ before nasals')

    #Unstressed /a/ > /ə/
    word.sub('(?<!ˈ)a', 'ə', description='Unstressed /a/ > /ə/')

    #Final /o/ > /u/
    word.sub('o$', 'u', description='Final /o/ > /u/')

    #/r/ lost between identical vowels
    word.sub(r'([aeiou])r\1', r'\1', description='/r/ lost between identical vowels')

    #/je/ > /e/ after certain consonants
    word.sub('(?<=[r])jˈe', 'ˈe', description='/rj/ > /r/')

    #Labials palatalize /p, b, f, v/ > /pʲ, bʲ, fʲ, vʲ/
    word.multisub(
        patterns=[r'^([pbfv])j', r'^([pbfv])(?=ˈ?i)'],
        repls=[r'\1ʲ', r'\1ʲ'],
        description='Labials /p, b, f, v/ > /pʲ, bʲ, fʲ, vʲ/ word-initially before /i, j/'
    )

    #Stressed mid vowels diphthongize: /e, o/ > /e̯a, o̯a/ when not followed by a high vowel in the next syllable
    word.multisub(
        patterns=['(?<!j)ˈe(?=[^aeiɨou]+[aeoə])', 'ˈo(?=[^aeiɨou]+[aeoə])'],
        repls=['e̯ˈa', 'o̯ˈa'],
        description='Stressed mid vowels diphthongize /e, o/ > /e̯a, o̯a/ when followed by a non-high vowel in next syllable'
    )

    #Intervocalic /l/ > /r/
    word.sub('(?<=[aeɛəiɨou])l(?=ˈ*[aeɛəiɨoɔu])', 'r', description='Intervocalic /l/ > /r/')

    #/pʎ, fʎ/ > /pl, fl/
    word.sub('(?<=[pf])ʎ', 'l', description='/pʎ, fʎ/ > /pl, fl/') 

    #Degeminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'f', 'v', 's', 'z', 'r', 'l', 'ʎ', 'm', 'n', 'ɲ'], description='Degemination of consonants')

    #Intervocalic /b/ > /β/ > /∅/
    word.sub(r'([aeɛəiɨouyjw])b(ˈ?[aeɛəiɨouyjw])', r'\1\2', description='Intervocalic /b/ > /β/ > /∅/')

    #/v/ > /w/ after vowels
    word.sub('(?<=[aeəiɨou])v', 'w', description='/v/ > /w/ after vowels')

    #Resolution of hiatus
    word.sub(r'ə(ˈ)?([aeɛo])', r'\1\2', description='Resolution of hiatus')

    #/er/ > /ar/ in closed syllables
    word.sub_syl('er', 'ar', syl_type='CLOSED', description='/er/ > /ar/ in closed syllables')

    return word

def ERomance2Aromanian(word, **kwargs):
    word.set_stage('Aromanian')

    #/mn, mj/ > /ɲ/
    word.sub('m[nj]', 'ɲ', description='/mn, mj/ > /ɲ/')

    #Palatalized labials /pʲ, bʲ, fʲ/ > /c, ɟ, ç/
    word.multisub(
        patterns=['pʲ', 'bʲ', 'fʲ'],
        repls=['c', 'ɟ', 'ç'],
        description='Palatalized labials /pʲ, bʲ, fʲ/ > /c, ɟ, ç/'
    )

    #/vʲ/ > /v/
    word.sub('vʲ', 'v', description='/vʲ/ > /v/')

    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['k', 'ɡ'],
        description='/c, ɟ/ > /k, ɡ/'
    )

    #/ʧ/ > /ʦ/ before front vowels /i, e/
    word.sub('ʧ(?=ˈ?[ie])', 'ʦ', description='/ʧ/ > /ʦ/ before front vowels /i, e/')
    
    #/a, ə/ > /i/ after /ʎ/
    word.sub('(?<=ʎ)[aə]', 'i', description='/a, ə/ > /i/ after /ʎ/')

    #Word-initial /ɨ/ deletes
    word.sub('^ɨ', '', description='Word-initial /ɨ/ deletes')

    #Word-final /e/ > /i/
    word.sub('e$', 'i', description='Word-final /e/ > /i/')

    #/awi/ > /aj/
    word.sub('awi', 'aj')

    #Syncope of final /u/, except where this would cause a final consonant cluster
    word.sub('u$', '', exception=['[^ˈaeəiɨou̯]{2,}$', '[ʦʣ]$'], description='Syncope of final /u/, except where this would cause a final consonant cluster')

    return word

def ERomance2Romanian(word, **kwargs):
    
    word.set_stage('Romanian')

    #Vowel backing: when preceded by a labial consonant and followed by a back vowel in the next syllable
    #/e/ > /ə/ and /e̯a/ > /e/
    word.multisub(
        patterns=[r'(?<=[pbfvm])(ˈ)?e(?=[^aeiɨou̯]+[aou])', r'(?<=[pbfvm])e̯ˈa(?=[^aeiɨou]+[aou])'],
        repls=[r'\1ə', 'e'],
        description='/e/ > /ə/ and /e̯a/ > /e/ when preceded by a labial and followed by a back vowel in the next syllable'
    )

    #Loss of palatalization:
    #/Cʲ/ > /Cj, C/
    word.multisub(
        patterns=['ʲe̯', 'ʲ(?=ˈ?i)', '(?<=v)ʲ', 'ʲ'],
        repls=['j', '', '', 'j'],
        description='Loss of palatalization: /Cʲ/ > /Cj, C/'
    )

    #/ʎ/ > /j/, except after /p, f/
    word.sub('(?<![pf])ʎ', 'j', description='/ʎ/ > /j/')

    #/jə/ > /je/
    word.sub('(?<![ʧʤʦʣʃj])jə', 'je', description='/jə/ > /je/')

    #/ʣ, ʤ/ > /z, ʒ/
    word.multisub(
        patterns=['ʣ', '(?<!n)ʤ'],
        repls=['z', 'ʒ'], 
        description='Spirantization: /ʣ, ʤ/ > /z, ʒ/'
    )

    #/Vu/ > /Vw/
    word.sub('(?<=[aeiɨou])u(?!̯)', 'w', description='Diphthongization: /Vu/ > /Vw/')

    #Loss of final /u/, except where this causes a cluster of 3 or more consonants, or certain clusters of 2 consonants
    word.sub('u$', '', exception=['[^aeəiɨou]{3,}$', '[^aeəiɨou]r$'], description='Loss of final /u/')

    #Final /j/ palatalizes preceding consonant
    word.sub('(?<![aeiɨou])j$', 'ʲ', description='Final /j/ palatalizes preceding consonant')

    #Nasal cluster simplification: /mnj/ > /mj/
    word.sub('mnj', 'mj', description='Nasal cluster simplification')

    #Word-initial, unstressed /ɨ/ > /i/
    word.sub('^ɨ', 'i', description='Word-initial, unstressed /ɨ/ > /i/')

    #/ɨ/ > /ɨj/ before /n/ and a front vowel
    word.sub('ɨ(?=nˈ?[ie])', 'ɨj', description='/ɨ/ > /ɨj/ before /n/ and a front vowel')

    return word

def Sardinian(word, dialect='LOGUDORESE', **kwargs):
    word.set_stage('Sardinian')

    # /ŋ/ assimilates in place to adjacent consonants
    word.multisub(
        patterns=['ŋ(?=[ʦʣʧʤʃʒʎ]|.ʲ)', 'ŋ(?=[tdszrl])', 'ŋ(?=[pbfv])'],
        repls=['ɲ', 'n', 'm'],
        description='/ŋ/ assimilates in place to adjacent consonants'
        )

    #Campidanese dialect only:
    if dialect == 'CAMPIDANESE':
        word.sub('(?<=[kɡ])l', 'ʎ', description='Campidanese: /kl, ɡl/ > /kʎ, ɡʎ/')

    #/ɛ, ɪ, ɔ, ʊ/ > /e, i, o, u/
    word.multisub(
        patterns=['ɛ', 'ɪ', 'ɔ', 'ʊ'],
        repls=['e', 'i', 'o', 'u'],
        description='Sardinian vowel shift: /ɛ, ɪ, ɔ, ʊ/ > /e, i, o, u/'
    )

    #/au̯/ > /o/ before /r/, > /a/ elsewhere
    word.multisub(
        patterns=['au̯r', 'au̯'],
        repls=['or', 'a'],
        description='/au̯/ > /o/ before /r/, > /a/ elsewhere'
    )

    #Final vowel shortens in /V_i r V_i/ sequences, stress shifts backward
    word.multisub(
        patterns=[r'([aeiou])([^aeiou]*)ˈ([ei])r\3', r'([^aeiou]+)ˈ([ei])r\2([^aeiou]*)'],
        repls=[r'ˈ\1\2\3r\3̆', r'\1ˈ\2r\3'],
        description='Final vowel shortens or is deleted in /V_i r V_i/ sequences, stress shifts backward'
    )

    #/β~v/ > /b/
    word.sub('[βv]', 'b', description='Betacism: /β~v/ merged with /b/')

    #Logudorese: /kʷ, ɡʷ/ > /b/
    if dialect != 'CAMPIDANESE':
        word.multisub(
            patterns=['(?<=[aeiou])[kɡ]ʷ', '^[kɡ]ʷ', 'ŋ[kɡ]ʷ'], 
            repls=['bb', 'b', 'mb'], 
            description='Logudorese: Labialized /kʷ, ɡʷ/ > /b(b)/'
        )
    else: #Campidanese: /kʷ, ɡʷ/ > /kw, ɡw/
        word.sub(r'([kɡ])ʷ', r'\1w', description='Campidanese: /kʷ, ɡʷ/ > /kw, ɡw/')

    #/kj, ɡj, dʲ/ > / /ʦ, ʣ, z/
    word.multisub(
        patterns=['kj', 'ɡj', 'dʲ'],
        repls=['ʦ', 'ʣ', 'z'],
        description='Palatal assibilation: /kj, ɡj, dʲ/ > / /ʦ, ʣ, z/'
    )

    #/ss/ > /ʃʃ/
    word.sub('ss', 'ʃʃ')

    #Metathesis of /r/: /C(r)VCrV/ > /CrVCV/
    word.sub(r'([ptkf])(r?)(ˈ?)([aeiou])([ptk])r(ˈ?)([aeiou])', r'\1r\3\4\5\6\7', description='Metathesis of /r/: /C(r)VCrV/ > /CrVCV/')

    #Cl > Cr
    #Cʎ > Cj
    #word.sub('(?<=[pf])l', 'r', description='Cl > Cr')
    #word.sub('(?<=[kɡ])[ʎl]', 'j', description='Cʎ > Cj')
    word.sub('(?<=[kɡpf])l', 'r', description='Cʎ > Cj')
    word.sub('(?<=[kpɡpf])ʎ', 'j', description='Cʎ > Cj')
    word.sub('ɡj', 'ɡ')

    #Single stops undergo lenition intervocalically
    #Logudorese and Campidanese: both voiced and voiceless stops undergo lenition
    #Nuorese: only voiced stops
    if dialect != 'NUORESE':
        word.multisub(
            patterns=[
                '(?<=[aeiou])p(?=[ˈaeiouj])', 
                '(?<=[aeiou])t(?=[ˈaeiouj])', 
                '(?<=[aeiou])k(?=[ˈaeiouj])'], 
            repls=['b', 'd', 'ɡ'],
            description='Intervocalic lenition of voiceless stops /p, t, k/ > /b, d, ɡ/'
        )
    #Campidanese only: palatalization of velars before front vowels
    if dialect == 'CAMPIDANESE':
        word.multisub(
            patterns=['sk(?=ˈ?[ie])', 'k(?=ˈ?[ie])', 'ɡ(?=j?ˈ?[ie])'],
            repls=['ʃʃ', 'ʧ', 'ʒ'],
            description='Campidanese: palatalization and lenition of velars before front vowels /k, ɡ, sk/ > /kʲ, ɡʲ, sʲkʲ/ > /ʧ, ʒ, ʃʃ/'
        )

    word.multisub(
        patterns=[
            '(?<=[aeiou])b(?=[ˈaeiouj])', 
            '(?<=[aeiou])d(?=[ˈaeiouj])', 
            '(?<=[aeiou])ɡ(?=[ˈaeiouj])'], 
        repls=['β', 'ð', 'ɣ'],
        description='Intervocalic lenition of voiced stops /b, d, ɡ/ > /β, ð, ɣ/'
    )

    #/iɣi/ > /iji/ > /i/
    word.sub(r'([i])ɣ(ˈ?)\1', r'\2\1', description='/iɣi/ > /iji/ > /i/')

    #Campidanese: Final unstressed /e, o/ reduce to /i, u/
    if dialect == 'CAMPIDANESE':
        word.multisub(
            patterns=[r'(?<!ˈ)e$', r'(?<!ˈ)o$'], 
            repls=['i', 'u'], 
            description='Campidanese: Final unstressed /e, o/ reduce to /i, u/'
        )

    if dialect != 'NUORESE':
        #/iβe, iβa/ > /ie, ia/
        word.multisub(
            patterns=[r'iβ([ea])', r'(?<!ˈ)i([ea])'],
            repls=[r'i\1', r'j\1'],
            description='/β/ deletes intervocalically between /i/ and /e/ or /a/'
        )

    #Simplification of consonant clusters
    word.multisub(
        patterns=[r'([kl])([ts])', '[βɣ]j', r'([kɡ])([mn])', 'rn'],
        repls=[r'\2\2', 'j', r'\2\2', 'rr'],
        description='Simplification of consonant clusters'
    )

    #Word-initial epenthesis /sC/ > /isC/
    word.sub('^(?=s[ptkf])', 'i', description='Word-initial epenthesis /sC/ > /isC/')

    #/uj/ > /oj/ (?)
    word.sub('uj', 'oj')

    #/ll/ > /ɭɭ/ > /ɖɖ/
    word.sub('ll', 'ɭɭ')
    word.sub('ɭɭ', 'ɖɖ')

    #/ʎ, tʲ/ > /ʣ, ʦ/
    word.sub('ʎ', 'ʣ')
    word.sub('tʲ', 'ʦ')

    #Epenthesis of extra short vowel after word-final consonant
    word.sub(r'([aeiou])([^aeioŭ])$', r'\1\2\1̆', description='Epenthesis of extra short vowel after word-final consonant')

    #/s/ > /z/ intervocalically
    word.sub('(?<=[aeiou])s(?=[ˈaeiou])', 'z', description='/s/ > /z/ intervocalically')

    #De-gemination of voiceless consonants
    word.sub(r'([ptks])\1', r'\1', description='De-gemination of voiceless consonants')

    return word

# Define regions
Italy = Region(name='Italy')
Alps = Region(name='Alps')
Liguria = Region(name='Liguria', macroregion=Italy)
Iberia = Region(name='Iberia')

# Define lects
ProtoRomance = Lect(
    name = "Proto-Romance",
    innovations = [VulgarLatin2ProtoRomance]
)

Logudorese = Lect(
    name = "Logudorese",
    ancestor = ProtoRomance,
    innovations = [(Sardinian, {'dialect':'LOGUDORESE'})], # TODO: change Logudorese/Campidanese distinction into a region 
)

Campidanese = Lect(
    name = "Campidanese",
    ancestor = ProtoRomance,
    innovations = [(Sardinian, {'dialect':'CAMPIDANESE'})], # TODO: change Logudorese/Campidanese distinction into a region 
)

ProtoEasternRomance = Lect(
    name = "Proto-Eastern Romance",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, EasternRomance] # TODO: maybe change Continental into a region
)

Romanian = Lect(
    name = "Romanian",
    ancestor = ProtoEasternRomance,
    innovations = [ERomance2Romanian]
)

Aromanian = Lect(
    name = "Aromanian",
    ancestor = ProtoEasternRomance,
    innovations = [ERomance2Aromanian]
)

ProtoItaloDalmatian = Lect(
    name = "Proto-Italo-Dalmatian",
    ancestor = ProtoRomance,
    innovations = [ContinentalRomance, ItaloWesternRomance, ItaloDalmatian]
)

Dalmatian = Lect(
    name = "Dalmatian",
    ancestor = ProtoItaloDalmatian,
    innovations = []
    # not part of Italy region
)

Sicilian = Lect(
    name = "Sicilian",
    ancestor = ProtoItaloDalmatian,
    innovations = [SouthernItalian, SouthItalian2Sicilian], # TODO: could set Southern Italian as a region
    regions = [Italy]
)    

Neapolitan = Lect(
    name = "Neapolitan",
    ancestor = ProtoItaloDalmatian,
    innovations = [SouthernItalian, SouthItalian2Neapolitan], # TODO: could set Southern Italian as a region
    regions = [Italy]
)

Italian = Lect(
    name = "Italian",
    ancestor = ProtoItaloDalmatian,
    innovations = [ItaloDalmatian2Italian],
    regions = [Italy]
)

Corsican = Lect(
    name = "Corsican",
    ancestor = ProtoItaloDalmatian,
    innovations = [ItaloDalmatian2Corsican],
    regions = [Italy]
)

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

GalloRoman = Lect(
    name = "Gallo-Roman",
    ancestor = ProtoWesternRomance,
    innovations = [GalloRomance]
)

OldFrench = Lect(
    name = "Old French",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, Oil, Oil2OldFrench] # TODO: rethink status of Oil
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

FrancoProvencal = Lect(
    name = "Franco-Provençal",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, Oil, Oil2FrancoProvencal] # TODO: rethink status of Oil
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

Lombard = Lect(
    name = "Lombard",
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

Romansch = Lect(
    name = "Romansch",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, RhaetoRomance, Rhaeto2Romansch],
    regions = [Alps]
)

OldOccitan = Lect(
    name = "Old Occitan",
    ancestor = GalloRoman,
    innovations = [OccitanoRomance]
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

ProtoIberianRomance = Lect(
    name = "Proto-Iberian Romance",
    ancestor = ProtoWesternRomance,
    innovations = [IberianRomance],
    regions = [Iberia]
)

Spanish = Lect(
    name = "Spanish",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2Spanish]
)

GalicianPortuguese = Lect(
    name = "Galician-Portuguese",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2GalicianPortuguese]    
)

Galician = Lect(
    name = "Galician",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Galician]
)

Portuguese = Lect(
    name = "Portuguese",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Portuguese],
)

BrazilianPortuguese = Lect(
    name = "Portuguese",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Portuguese],
    regions = ['Brazil']
)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description='')
    parser.add_argument('-l','--langs', default=None, nargs='+', help='Daughter languages to reconstruct')
    parser.add_argument('-f','--file', default='Romance/RomanceReconstruction.csv', help='Reconstruction input file')
    parser.add_argument('-a','--ancestor', default='Latin', help='Ancestral variety')
    parser.add_argument('-w','--words', default=None, nargs='+', help='Word forms to trace in the specified languages')
    parser.add_argument('-d','--do', default='test', choices=['test', 'generate'], help='Task(s) to perform: {test, generate}')
    parser.add_argument('--warn_unused', action='store_true', dest='warn_unused', help='Prints warning about unused transforms that do not affect any reflexes')
    parser.add_argument('--sep', default=',', help='Deliminator character for parsing input file')
    parser.set_defaults(warn_unused=False)
    args = parser.parse_args()


    lang_functions = {
        'Logudorese':Logudorese,
        'Campidanese':Campidanese,
        'Romanian':Romanian,
        'Aromanian':Aromanian,
        'Dalmatian':Dalmatian,
        'Sicilian':Sicilian,
        'Neapolitan':Neapolitan,
        'Corsican':Corsican,
        'Italian':Italian,
        'Venetian':Venetian,
        #'Bellunese':Bellunese,
        'Emilian':Emilian,
        'Ligurian':Ligurian,
        'Lombard':Lombard,
        'Piedmontese':Piedmontese,
        'Friulian':Friulian,
        'Romansch':Romansch,
        'Franco-Provençal':FrancoProvencal,
        'French':ModernFrench,
        'Occitan':Occitan,
        'Catalan':Catalan,
        'Spanish':Spanish,
        'Galician':Galician,
        'Portuguese':Portuguese,    
        'Brazilian Portuguese':BrazilianPortuguese,
        
        #Historical varieties
        'Proto-Romance':ProtoRomance,
        'Galician-Portuguese':GalicianPortuguese,
        'Old French':OldFrench,
        'Middle French':MiddleFrench,
    }

    # Reconstruct all available languages by default
    if args.langs is None:
        langs = list(lang_functions.keys())
    else:
        langs = args.langs

    if args.words is not None:
        for word in args.words:
            for lang in langs:
                s = ''
                func = lang_functions[lang].reflex
                if type(func) == tuple:
                    func, kwargs = func
                else:
                    kwargs = {}
                reflex = func(word, **kwargs)
                l1 = f'{args.ancestor} /{word}/' 
                l2 = f'\t>{lang}: /{reflex.form}/ ({reflex.n_changes} changes)'
                s += '\n\n' + l1 + '\n' + l2
                changes = reflex.trace_changes()
                s += '\n' + changes
                print(s)
            print('\n')
        exit()


    if 'test' in args.do:
        test_data = load_reconstruction_file(args.file, args.ancestor, sep=args.sep)

        for lang in langs:
            try:
                func = lang_functions[lang].reflex
                if isinstance(func, tuple):
                    func, kwargs = func
                else:
                    kwargs = {}
                log_name = re.sub('\s', '', lang)
                test_forms([lang], func, test_data, trace_incorrect=True, trace_correct=True, warn_unused=args.warn_unused, log=f'Romance/{log_name}Evolution.txt', **kwargs)
            except KeyError:
                raise KeyError(f'Variety "{lang}" not found in {args.file}')

