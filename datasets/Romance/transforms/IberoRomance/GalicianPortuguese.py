from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.IberoRomance.IberoRomance import ProtoIberianRomance
from datasets.Romance.transforms.regions import (Brazil, Galicia, Portugal,
                                                 WesternIberia)
from histphon.constants import FRICATIVES, VERB_TAG, VOWELS
from histphon.reconstruction import Dialect, Lect
from phonUtils.phonUtils.phonTransforms import degeminate


def Iberian2GalicianPortuguese(word, **kwargs):

    word.set_stage('Galician-Portuguese')

    # /v/ assimilates to following /l/ in pretonic syllables
    word.sub('vl(?=ˈ)', 'll', description='/v/ assimilates to following /l/', uncertain=True)

    # /eje/ > /e/
    word.sub(r'ej(ˈ?)e', r'\1e', description='/eje/ > /e/')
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

    # Loss of palatalization
    word.sub('ʲ', '', description='Loss of palatalization')

    # /zl/ > /ʎ/
    word.sub('zl', 'ʎ')

    #/ss/ > /ʃ/
    word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    # /ʝ/ > /ʒ/
    word.sub('ʝ', 'ʒ')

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
    word.sub_syl(r'^m(ˈ?[aɐeɛioɔu])j', r'm\1̃j̃', syl_type='CLOSED', coda_glide_as_open=False, description='Nasalization of diphthongs in closed syllables preceded by word-initial /m/')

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

    # /ou̯/ simplifies to /ɔ/ before /b, β/
    word.sub('ou̯(?=[bβ])', 'ɔ', description='/ou̯/ simplifies to /ɔ/ before /b, β/')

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
    word.sub(r'([aeɛioɔu]̃?[ŋnɾlzs]̪?)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals and /ŋ/')

    # Degemination of /ʣ~z̪/
    word.transform(degeminate, phones=['ʣ', 'z̪'], description='Degemination of /ʣ~z̪/')

    # Consonant cluster reduction: /str/ > /s/
    word.sub(r'st[rɾ]', r's', description='Consonant cluster reduction')

    # Metathesis of /j, w/ following fricatives
    # Galician metathesizes both /j, w/ but Portuguese only metathesizes /j/
    if word.in_region(Galicia):
        word.sub(fr'([{VOWELS}])([{FRICATIVES}])([jw])(?!ˈ)', r'\1\3\2', description='Metathesis of /j, w/')
    else:
        word.sub(fr'([{VOWELS}])([{FRICATIVES}])([j])(?!ˈ)', r'\1\3\2', description='Metathesis of /j/')

    return word

def GaPt2Galician(word, **kwargs):

    word.set_stage('Medieval Galician')

    # /ae/ > /e/
    word.sub('ae', 'e')

    # Unstressed /eo/ > /jo/
    word.sub(r'(?<!ˈ)eo', r'jo', description='/eo/ > /jo/')

    # Betacism: merger of /v/ with /b~β/
    word.multisub(
        patterns=['(^|[mn])v', 'v'],
        repls=[r'\1b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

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

    # /ʎ/ > /ɟ/
    word.sub('ʎ', 'ɟ')

    #Voiced sibilants devoice, as in Spanish
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z, ʒ/ > /s, ʃ/'
    )

    #/s̪/ > /θ/
    word.sub('s̪', 'θ', description='/s̪/ > /θ/')

    # /uj/ > /oj/
    word.sub('uj', 'oj')

    return word

def GaPt2Portuguese(word, regions=[], **kwargs):
    word.set_stage('Old Portuguese')

    # Verbal infinitives /-ir/ > /-er/ if any preceded by consonant except /n/, or /Cɾ/
    if VERB_TAG in word.pos:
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

    #/s̪, z̪/ merged with /s~z/
    word.multisub(
        patterns=['s̪', 'z̪'],
        repls=['s', 'z'],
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

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "ɡˈɛɫuː", # ICE <gelū>
            "pɫˈaŋɡɛrɛ", # WEEP <plangere>
        ],
        patterns=['ɡ(?=ˈ?[eiɛɪj])', '[ʊu]$', r'ˈ(.+)ɛrɛ$', 'a[ŋn]', '(?<!ˈ)ã'],
        repls=['ʒ', 'o', r'\1ˈeɾ', 'ã', 'ɐ̃'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Portuguese'
    )

    #/ɔ/ raises to /o/ when preceding word-final /o/ in the next syllable
    #https://estudogeral.sib.uc.pt/bitstream/10316/102606/1/Directions-and-rhythms-of-linguistic-change-Vowel-alternation-and-number-inflexion-in-PortugueseEstudos-de-Linguistica-Galega.pdf
    word.sub(r'ɔ(?=[^ˈaɐeɛioɔuwj̃l]*o$)', 'o', description='/ɔ/ raises to /o/ when preceding word-final /o/ in the next syllable')

    #Final unstressed vowel reduction /a ɛ e ɔ o/ > /ɐ ɨ u/
    word.multisub(
        patterns=['(?<!ˈ)a$', '(?<!ˈ)[ɛe]$', '(?<!ˈ)[ɔou]$'],
        repls=['ɐ', 'ɨ', 'u'],
        description='Final unstressed vowel reduction'
    )

    # Unstressed /ou̯/ > /ɔ/
    word.sub('(?<!ˈ)ou̯', 'ɔ', description='Unstressed /ou̯/ > /ɔ/')

    #Modern Portuguese
    word.set_stage('Modern Portuguese')

    #/ʎ/ nasalized to /j̃/ after nasal vowels
    word.sub('(?<=̃)ʎ', 'j̃', description='/ʎ/ nasalized to /j̃/ after nasal vowels')

    #Resolution of identical vowels in hiatus
    word.sub(r'([aeɛioɔu]̃?)(ˈ)?\1', r'\2\1', description='Resolution of identical vowels in hiatus')

    #Resolution of other vowels in hiatus: /eo/ > /o/
    word.multisub(
        patterns=[r'(?<!ˈ)[ɨi](ˈ)?([ui])', r'(?<!ˈ)e(ˈ)?([i])', r'[aɐ](ˈ)?([ɛe])', r'u(ˈ)?([oɔ])', r'([ɛe])([aɐ])', '(?<!ˈ)eu'],
        repls=[r'\1\2', r'\1\2', r'\1\2', r'\1\2', r'\1j\2', 'ju'],
        description='Resolution of hiatus'
    )
    #word.sub(r'([aɐeɛiɨoɔu]̃?)(ˈ)?([aeɛioɔu]̃?)(?!$)', r'\2\3', description='Resolution of hiatus')

    #Diphthongization: /Vu, Vo/ > /Vw/
    word.sub('(?<=[aeɛɔ])[uo]', 'w', description='Diphthongization: /Vu, Vo/ > /Vw/')

    #/uj/ > /u/
    word.sub('uj(?!.*[ou]$)', 'u', description='/uj/ > /u/')

    #/s/ > /ʃ/ before obstruents
    word.sub('s(?=[ptk])', 'ʃ', description='/s/ > /ʃ/ before obstruents')

    # /s, z/ > /ʃ, ʒ/ word-finally
    word.multisub(
        patterns=['s$', 'z$'],
        repls=['ʃ', 'ʒ'],
        description='/s, z/ > /ʃ, ʒ/ word-finally'
    )
    
    # /ʒ/ devoices to /ʃ/ word-finally
    word.sub('ʒ$', 'ʃ', description='/ʒ/ devoices to /ʃ/ word-finally')

    #/l/ darkens to /ɫ/ in syllable coda
    word.sub_syl('l$', 'ɫ', syl_type='CLOSED', description='/l/ darkens to /ɫ/ in syllable coda')

    #Diphthongs raise: /ɛj, ɔj/ > /ej, oj/
    word.multisub(
        patterns=['ɔj', 'ɛj'],
        repls=['oj', 'ej'],
        description='Diphthongs raise: /ɛj, ɔj/ > /ej, oj/'
    )

    if not word.in_region(Brazil):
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

        # Insertion of /j/ before word-final sibilants /s, z, ʃ, ʒ/ (unless preceded by a palatal or /i/)
        word.sub(
            fr'(?<![jw̃{VOWELS}])(ˈ[{VOWELS}])(?=[szʃʒ]$)',
            r'\1j',
            exception=[f'[ʎɲj]ˈ?[{VOWELS}]̃?j[szʃʒ]$', 'ij'],
            description='Insertion of /j/ before word-final sibilants'
        )

    return word


GalicianPortuguese = Lect(
    name = "Galician-Portuguese",
    ancestor = ProtoIberianRomance,
    innovations = [Iberian2GalicianPortuguese],
    regions = [WesternIberia]
)

Galician = Lect(
    name = "Galician",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Galician],
    regions = [Galicia]
)

Portuguese = Lect(
    name = "Portuguese",
    ancestor = GalicianPortuguese,
    innovations = [GaPt2Portuguese],
    regions = [Portugal]
)

BrazilianPortuguese = Dialect(
    Portuguese,
    name = "Brazilian Portuguese",
    regions = [Brazil]
)
