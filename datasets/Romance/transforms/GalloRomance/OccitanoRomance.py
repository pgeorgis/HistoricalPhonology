from datasets.Romance.transforms.GalloRomance.GalloRomance import GalloRoman
from datasets.Romance.transforms.regions import (Auvergne, Catalonia, Gascony,
                                                 Lengadoc, Occitania, Provence,
                                                 Valencia)
from histphon.constants import CONSONANTS, SONORANTS, VOWELS
from histphon.reconstruction import Dialect, Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


def OccitanoRomance(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Occitano-Romance')

    # Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of Gallo-Romance vowel length')

    # Fortition: /ʝ, x, θ/ > /ʤ, k, t/
    word.multisub(
        patterns=['ʝ', 'x', 'θ', 'j$'],
        repls=['ʤ', 'k', 't', 'ʤ'],
        description='Fortition: /ʝ~j, x, θ/ > /ʤ, k, t/'
    )

    # /ʦʦʲ/ > /ss/
    # unclear; non-geminated /ʦ/ is retained <tz>, but geminate is /s/ <ç>
    word.sub('ʦʦʲ', 'ss', uncertain=True)
    # /sʦʲ/ > /sʲ/
    word.sub('sʦʲ', 'sʲ')
    
    # /mn/ > /mm/
    word.sub('mn', 'mm')

    # De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'c', 'k', 'b', 'd', 'ɡ', 'ʦʲ', 'f', 'sʲ', 's', 'zʲ', 'm', 'ʎ'], description='De-geminate consonants')

    # /i̯e/ > /i̯ɛ/
    word.sub('i̯ˈe', 'i̯ˈɛ', description='/i̯e/ > /i̯ɛ/')

    # /ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    # Emergence of new geminate consonants from <tm>, <tn>, <tll>
    word.sub(r't([mnʎ])', r'\1\1', description='Emergence of new geminate consonants from <tm>, <tn>, <tll>')

    # /sʲ, zʲ/ > /js, jz/
    word.sub(r'(?<![ptkbdɡβðɣ])([sz])ʲ', r'j\1', description='/sʲ, zʲ/ > /js, jz/')

    # Merger of /ð/ with /ʣ/
    word.sub('ð', 'ʣ', description='Merger of /ð/ with /ʣ/')

    # /zʲ/ > /rʲ/ > /jr/
    # word.sub('zʲ', 'jr', description='/zʲ/ > /rʲ/ > /jr/')
    word.sub('(?<![ptkbdɡβðɣ])jz(?!$)', 'jr', description='/jz/ > /jr/')

    # Loss of palatalization on sibilants /ʦʲ, ʣʲ, sʲ, zʲ/
    word.sub(r'([ʦʣsz])ʲ', r'\1', description='Loss of palatalization on sibilants /ʦʲ, ʣʲ, sʲ, zʲ/')

    # /e/ > /i/
    word.sub('ʲe', 'i', description='/e/ > /i/ after palatalized consonants')

    # Palatalized labials become affricates /bʲ, vʲ/ > /ʤ/ word-medially and finally
    word.multisub(
        patterns=['(?<=[aeɛəioɔu])[bvβ][ʲj](?=ˈ?[aeɛəioɔu]|$)'],
        repls=['ʤ'],
        description='Palatalized labials become affricates /bʲ, vʲ/ > /ʤ/ word-medially and finally'
    )

    # Vowel raising before palatals
    word.multisub(
        patterns=[
            # 'ˈ[eɛ](?=[jʎɲʧʤ])',
            'ˈ[oɔ](?=[jʎɲʧʤ])'],
        repls=[
            # 'ˈi',
            'ˈu'],
        exception=['(w|u̯)ˈu'],
        # description='Stressed mid vowels raise before palatals: /ε~e, ɔ~o/ > /i, u/'
        description='Stressed /ɔ~o/ raise to /u/ before palatals'
    )

    # Loss of palatalization elsewhere
    word.multisub(
        patterns=[r'^(.{1})ʲ', 'ʲ$', '(?<![ʦʣsz])ʲ'],
        repls=[r'\1', '', 'j'],
        description='Loss of remaining palatalization'
    )

    # Metathesis of /j/ and vowel before /r/: /Vjr/ > /jVr/
    # word.sub(r'(ˈ?[aeɛəoɔu])(ː)?jr', r'j\1\2r', description='Metathesis of /j/ and vowel before /r/: /Vjr/ > /jVr/')

    if word.in_region(Gascony):
        # Gascon: /f/ > /h/
        word.sub('f', 'h')

    # Word-final /β/ > /w/
    word.sub('β$', 'w', description='Word-final /β/ > /w/')
    word.sub_syl(r'([ei])[β]$', r'\1w', syl_type='CLOSED', illegal_onset=[r'[βðɣ][rɾ]'], description='/β/ > /w/ in syllable coda following /e, i/')

    # /e/-epenthesis after word-final /Cr/
    word.sub(rf'(?<=[^ˈ{VOWELS}wr̯]r)$', 'e', description='/e/-epenthesis after word-final /Cr/ > /Crə/')

    # /r/ > /ɾ/ when not geminate, word-initial, or after /l, n, s/
    word.multisub(
        patterns=['(?<=[lns])r', '^r', '(?<!r)r(?!r)', 'rr'],
        repls=['rr', 'rr', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial, in coda, or after /l, n, s/'
    )
    # /r/ in coda
    word.sub_syl(rf'(?<=[{VOWELS}w̯])ɾ(?!j)', 'r', syl_type='CLOSED', use_context=True, description='/r/ > /ɾ/ when not geminate, word-initial, in coda, or after /l, n, s/')

    # Voiced stops merged with voiced fricatives
    # Voiced stops: after a pause (word initially in isolation) or nasal
    # Voiced fricatives: elsewhere
    # word.transform(intervocalic_lenition, targets=['b', 'd', 'ɡ'], lenited=['β', 'ð', 'ɣ'], description='Voiced stops merged with voiced fricatives')
    word.multisub(
        patterns=[
            rf'(?<=[{VOWELS}̯wjlrɾ])b(?=ˈ?[{VOWELS}wjrɾl])',
            rf'(?<=[{VOWELS}wjrɾ])d(?=ˈ?[{VOWELS}wjrɾl])',
            rf'(?<=[{VOWELS}wjlrɾ])ɡ(?=ˈ?[{VOWELS}wjrɾl])'
        ],
        repls=['β', 'ð', 'ɣ'],
        exception=['[wjlrɾ][βðɣ][wjlrɾ]'],
        description='Voiced stops merged with voiced fricatives intervocalically'
    )

    # Lenition of /ð/ > /j/ before /r/ in syllable coda
    word.sub_syl(rf'(?<![{CONSONANTS}])ð(?=[rɾ])', r'j', syl_type='CLOSED', use_context=True, illegal_onset=['ð[rɾ]'], description='Lenition of /ð/ > /j/ before /r/ in syllable coda')

    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing') # 'ʤ'

    return word

def toCatalan(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Catalan')

    # /c/ > /k/
    word.sub('c', 'k')

    # /ʤ, ʧ/ > /ʃ, ʒ/ in syllable onset
    word.multisub(
        patterns=[r'(^|[^ʧʤ])ʧ(?=[ˈaeɛəioɔu])', r'(^|[^ʧʤ])ʤ(?=[ˈaeɛəioɔu])'],
        repls=[r'\1ʃ', r'\1ʒ'],
        description='Spirantization: /ʧ, ʤ/ > /ʃ, ʒ/ in syllable onset'
    )
    # Geminate /ʤʤ/ > /ʤ/
    word.sub('ʤʤ', 'ʤ', description='Geminate /ʤʤ/ > /ʤ/')

    # Intertonic /e, o/ raise to /i, u/ adjacent to liquids
    # (same as in Iberian Romance)
    word.multisub(
        patterns=[
            rf'(ˈ[{VOWELS}].*[rɾl])e(?=.*[{VOWELS}])',
            rf'(ˈ[{VOWELS}].*)e(?=[rɾl].*[{VOWELS}])',
            rf'([{VOWELS}].*[rɾl])e(?=.*ˈ[{VOWELS}])',
            rf'([{VOWELS}].*)e(?=[rɾl].*ˈ[{VOWELS}])',
            rf'(ˈ[{VOWELS}].*[rɾl])o(?=.*[{VOWELS}])',
            rf'(ˈ[{VOWELS}].*)o(?=[rɾl].*[{VOWELS}])',
            rf'([{VOWELS}].*[rɾl])o(?=.*ˈ[{VOWELS}])',
            rf'([{VOWELS}].*)o(?=[rɾl].*ˈ[{VOWELS}])',
        ],
        repls=[
            r'\1i', r'\1i', r'\1i', r'\1i',
            r'\1u', r'\1u', r'\1u', r'\1u',
        ],
        description='Intertonic /e, o/ raise to /i, u/ adjacent to liquids'
    )

    # Word-initial /w/ > /β/ (e.g. <vuit>)
    word.sub('^(w|u̯)', 'β', description='Word-initial /w/ > /β/')

    # Betacism: /v/ > /b/ > /β/
    word.multisub(
        patterns=['v', '(?<=[aeɛioɔujwrl])b', '^β'],
        repls=['b', 'β', 'b'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    # Simplify triphthongs (middle vowel deleted, first glide vocalizes, as in French)
    word.multisub(
        patterns=['i̯ˈɛj', 'u̯ˈoj'],
        repls=['ˈi', 'ˈuj'],
        description='Triphthong simplification: /i̯ɛj, u̯oj/ > /i, uj/'
    )
    # /u̯o/ monophthongizes to /u/
    word.sub('u̯ˈo', 'ˈu', description='/u̯o/ monophthongizes to /u/')

    # Deletion of /j/ before /r/
    word.sub(r'j([rɾ])', r'\1', description='Deletion of /j/ before /r/')

    # Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )

    # Nasal place assimilation: /n/ > /ɲ/ before /ʒ/
    word.sub('nʒ', 'ɲʒ', description='Nasal place assimilation: /n/ > /ɲ/ before /ʒ/')

    # Word-initial /l/ > /ʎ/
    word.sub('^lj?', 'ʎ', description='Word-initial /l/ > /ʎ/')

    # Deletion of certain word-final consonants
    word.multisub(
        patterns=[r'(?<=[aeɛəioɔu])[nr]$', r'([mnŋ])([ptk])$'],
        repls=['', r'\1'],
        description='Deletion of certain word-final consonants'
    )

    # /au̯/ > /ɔ/
    word.sub('au̯', 'ɔ', description='/au̯/ > /ɔ/')

    # /β/ > /w/ before /l/
    word.sub('β(?=l)', 'w', description='/β/ > /w/ before /l/')

    # /ʦ, ʣ/ > /w/ in syllable coda, post-vocalically
    word.sub_syl('(?<=[aeɛəioɔu])[ʦʣ](?=$|[^ʦʣ])', 'w', syl_type='CLOSED', use_context=True, description='/ʣ, ʦ/ > /w/ in post-vocalic syllable coda')
    word.sub('ʦ+', 's', description='/ʦ/ > /s/ elsewhere')
    # Single /ʣ/ deletes intervocalically
    word.sub('ʣ(?=ˈ)', 'w', description='/ʣ/ > /w/ in stressed syllables')
    word.sub('(?<=[aeɛəioɔu])ʣ(?=ˈ?[aeɛəioɔu])', '', description='/ʣ/ deletes intervocalically')
    word.sub('(?<=[aeɛəioɔu])w(?=ˈ?[aeɛəioɔu])', '', description='/w/ deletes intervocalically')

    # De-geminate /ʣ/
    word.transform(degeminate, phones=['ʣ'], description='De-geminate /ʣ/')

    # Resolution of hiatus
    word.multisub(
        patterns=[r'[eə](ˈ)?u'],
        repls=[r'\1o'],
        description='Resolution of hiatus'
    )

    # Word-final /v/ > /w/
    word.sub('β$', 'w', description='Word-final /β/ > /w/')

    # /ow/ > /ew/ (dissimilation?)
    word.sub('ow', 'ɛw')

    # Chain vowel shift: stressed /e/ > /ə/ (not word initially), /ɛ/ > /e/, stressed /ə/ > /ɛ/
    # preserve /ɛ/ before certain consonants, /l, w, ŋ/, /r/ + vowel or coronal consonant or /m/
    word.sub(r'(.+)ˈe(?![jʤ])', r'\1ˈə', description='Chain vowel shift: /e/ > /ə/')
    word.sub('ɛ(?![lwŋ]|r(ˈ?[aeɛəioɔu]|[tdnszm]))', 'e', description='Chain vowel shift: /ɛ/ > /e/')
    word.sub('ˈə', 'ˈɛ', description='Chain vowel shift: stressed /ə/ > /ɛ/')

    # /ɛ/ raises to /e/ after /ʎ/, unless followed by any of the conditioning contexts for /ɛ/, listed above
    word.sub(r'ʎ(ˈ)?ɛ(?![lwŋ]|r(ˈ?[aeɛəioɔu]|[tdnsz]))', r'ʎ\1e', description='Chain vowel shift: /ɛ/ raises to /e/ after /ʎ/')

    # /js/ > /ʃ/
    word.sub('js', 'ʃ', description='/js/ > /ʃ/')

    # Unstressed vowel reduction
    word.multisub(
        patterns=[r'(?<!ˈ)[aeɛ]', r'(?<!ˈ)[oɔ]'],
        repls=['ə', 'u'],
        description='Unstressed vowel reduction: /a, e, ɛ, o, ɔ/ > /ə, u/'
    )

    return word

def toModernOccitan(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Occitan')

    # Spirantization: /ʦʲ, ʣʲ, nʣ/ > /s, z, ʒ/ in syllable onset
    word.multisub(
        patterns=['ʦʲ(?=[ˈaeɛəioɔu])', 'nʣʲ?(?=[ˈaeɛəioɔu])', 'ʣʲ(?=[ˈaeɛəioɔu])'],
        repls=['s', 'nʒ', 'z'], # 'ʃ', 'ʒ'],
        description='Spirantization: /ʦʲ, ʣʲ, nʣ/ > /s, z, ʒ/ in syllable onset'
    )
    if word.in_region(Gascony):
        # /ʤ, ʧ/ > /ʃ, ʒ/ in syllable onset
        word.multisub(
            patterns=[r'(^|[^ʧʤ])ʧ(?=[ˈaeɛəioɔu])', r'(^|[^ʧʤ])ʤ(?=[ˈaeɛəioɔu])'],
            repls=[r'\1ʃ', r'\1ʒ'],
            description='Spirantization: /ʧ, ʤ/ > /ʃ, ʒ/ in syllable onset'
        )

    # /zʲ/ merged with /z/
    word.sub('zʲ', 'z', description='/zʲ/ merged with /z/')

    # /ʣ/ merged with /ʦ/, then with /s/ in syllable onset
    word.sub('(?<!ʣ)ʣ(?!ʣ)', 'ʦ', description='Single /ʣ/ merged with /ʦ/')
    word.sub_syl('^ʦ', 's', syl_type='ALL', description='/ʦ/ > /s/ in syllable onset')
    # Geminate /ʤʤ, ʣʣ/ > /ʤ, ʣ/
    word.sub('ʤʤ', 'ʤ', description='Geminate /ʤʤ/ > /ʤ/')
    word.sub('ʣʣ', 'ʣ', description='Geminate /ʣʣ/ > /ʣ/')

    # /kwa, ɡwa/ > /ka, ɡa/
    word.sub('(?<=[kɡ])w(?=ˈ?a)', '', description='/kwa, ɡwa/ > /ka, ɡa/')

    # /β/ > /w/ before /l/ and deletes after /w/
    # word.sub('β(?=l)', 'w', description='/β/ > /w/ before /l/')
    word.sub(r'(w|u̯)β', r'\1', description='/β/ deletes after /w~u̯/')

    # Initial /β/ > /b/ or /v/, depending on dialect
    if word.in_region(Lengadoc, Gascony):
        word.sub('^β', 'b', description='Initial /β/ > /b/')
    else: # Auvergne, Provence
        word.sub('β', 'v', description='/β/ merged with /v/')

    # /jt/ > /ʧ/
    if not word.in_region(Gascony):
        word.sub('jt', 'ʧ', description='/jt/ > /ʧ/')

    # /l/ > /w/ in syllable coda after back vowels
    word.sub_syl(r'(?<=[aoɔu])l(?!l)', 'w', syl_type='CLOSED', use_context=True, description='/l/ > /w/ in syllable coda after back vowels')

    # /ow/ > /o/
    word.sub('ow', 'o', description='/ow/ > /o/')

    # /u̯o/ > /u̯e/ ~ /u̯ɛ/
    if word.in_region(Lengadoc):
        word.sub('u̯ˈo', 'u̯ˈɛ', description='/u̯o/ > /u̯ɛ/')
    else:
        word.sub('u̯ˈo', 'u̯ˈe', description='/u̯o/ > /u̯e/')

    # /u/ > /y/
    word.sub('u', 'y', exception=['ay̯'], description='/u/ > /y/')

    # /o/ > /u/
    word.sub('o', 'u', exception=['(w|u̯)ˈ?u'], description='/o/ > /u/')

    # Diphthongization of stressed vowels before certain palatals (not /ɲ/)
    # Back vowels /ɔ, o/ diphthongize everywhere, front vowels /y, i, ɛ/ diphthongize only in closed syllables (seemingly)
    word.sub_syl(r'(?<![w̯jɥɣjʎʃʒc])ˈ[ɛ](?=[ʎʧʤʃʒc]|.+ʲ)', 'i̯ˈɛ', syl_type='CLOSED', description='Diphthongization of stressed vowels before palatals')
    word.sub(r'(?<![w̯jɥɣjʎʃʒc])ˈ[ɔouy](?=[jʎʃʒc]|.+ʲ)', 'y̯ˈɛ', description='Diphthongization of stressed vowels before palatals')

    # Deletion of certain word-final consonants
    word.multisub(
        patterns=[r'([aeɛioɔuyr])[rn]$', r'([mnŋ])[t]$'],
        repls=[r'\1', r'\1'],
        description='Deletion of certain word-final consonants'
    )

    # Depalatalization of /ʎ/ in syllable coda
    if not word.in_region(Gascony):
        word.sub_syl('(?<!^)ʎ', 'l', syl_type='CLOSED', description='Depalatalization of /ʎ/ in syllable coda')
        word.sub_syl('(?<!^)ɲ(?!$)', 'n', syl_type='CLOSED', use_context=True, description='Depalatalization of /ɲ/ in word-medial syllable coda')

    # Stressed /e/ lowers to /ɛ/ before single, non-dorsal sonorants in closed syllables
    word.sub_syl(rf'ˈe(?=[{SONORANTS}])', 'ˈɛ',
                 syl_type='CLOSED',
                 exception=[r'ˈɛ[jʎɲŋ]', r'ˈɛll'],
                 description='Stressed /e/ lowers to /ɛ/ before single sonorants')

    # Degemination of /l, n/
    word.transform(degeminate, phones=['l', 'n'], description='Degemination of /l, n/')

    # Unstressed vowel reduction
    word.multisub(
        patterns=[r'(?<!ˈ)ɛ', r'(?<!ˈ)[oɔ]'],
        repls=['e', 'u'],
        description='Unstressed vowel reduction: /e, ɛ, o, ɔ/ > /e, u/'
    )
    word.sub(r'(?<!ˈ)a$', 'ɔ', description='Word-final unstressed /a/ > /ɔ/')

    if not word.in_region(Gascony):
        word.sub('r', 'ʀ')

    return word


OldOccitan = Lect(
    name = "Old Occitan",
    ancestor = GalloRoman,
    innovations = [OccitanoRomance],
    regions = [Occitania]
)

Occitan = Lect(
    name = 'Occitan',
    ancestor = OldOccitan,
    innovations = [toModernOccitan]
)

Lengadocian = Dialect(
    Occitan,
    name = "Lengadocian",
    regions = [Lengadoc]
)

Provencal = Dialect(
    Occitan,
    name = "Provençal",
    regions = [Provence]
)

Auvergnat = Dialect(
    Occitan,
    name = "Auvergnat",
    regions = [Auvergne]
)

Gascon = Dialect(
    Occitan,
    name = "Gascon",
    regions = [Gascony]
)

OldCatalan = Dialect(
    OldOccitan,
    name = "Old Catalan",
    regions = [Catalonia],
)

Catalan = Lect(
    name = "Catalan",
    ancestor = OldCatalan,
    innovations = [toCatalan],
    regions = [Catalonia],
)

Valencian = Dialect(
    Catalan,
    name = "Valencian",
    regions = [Valencia]
)