from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.IberoRomance.IberoRomance import (
    IberianSecondLenition, ProtoIberianRomance)
from datasets.Romance.transforms.regions import Brazil, Galicia, Portugal
from histphon.constants import (ADJECTIVE_TAG, AFFRICATES, CONSONANTS,
                                FRICATIVES, PRONOUN_TAG, VERB_TAG, VOWELS)
from histphon.reconstruction import Dialect, Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate


def toOldGalicianPortuguese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Old Galician-Portuguese')
    
    # /tm/ > /m/
    word.sub('tm', 'm')

    # /eje/ > /e/
    word.sub(r'ej(ˈ?)e', r'\1e', description='/eje/ > /e/')
    # Unstressed /ej, ɛj/ > /e/
    word.sub('(?<!ˈ)[eɛ]j(?!($|ˈ?[aeɛioɔu]))', 'e', description='Unstressed /ej, ɛj/ > /e/')

    # /iw/ > /i/
    word.sub(r'(ˈ)?iw', r'\1i', description='/iw/ > /i/')

    # before another consonant, /jn/ > /n/, e.g. /jnt/ > /nt/
    word.sub('jn(?=[^aeɛioɔu])', 'n', description='Before another consonant, /jn/ > /n/')

    # /sʦ/ > /sʲ/
    word.sub('sʦʲ?', 'sʲ')

    # /sʲ, zʲ/ > /ʃ, ʒ/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'ʒ'],
        description='Palatal strengthening: /sʲ, zʲ/ > /ʃ, ʒ/'
    )

    # Loss of palatalization
    word.sub('ʲ', '', description='Loss of palatalization')

    # /zl/ > /ʎ/
    word.sub('zl', 'ʎ')

    # /ss/ > /ʃ/
    word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    # Pre-tonic /ʝ/ > /ʤ/
    word.sub('ʝ(?=.*ˈ)', 'ʤ', description='Pre-tonic /ʝ/ > /ʤ/')
    # Post-tonic /ʝ/ > /j/
    word.sub('ʝ', 'j', description='Post-tonic /ʝ/ > /j/')

    # Diphthongization before palatal obstruents (other vowels?)
    # word.sub('ɛ(?=[ʃʒ])', 'ɛj', description='Diphthongization before palatal obstruents')

    # /n, m/ > /ŋ/ intervocalically and in syllable coda
    word.multisub(
        patterns=[
            f'(?<=[{VOWELS}])[n](?=ˈ?[{VOWELS}])',
            '[mn]$',
            f'[mn](?!ˈ?[{VOWELS}])',
            f'ɲ(?=[{CONSONANTS}])',
        ],
        repls=['ŋ', 'ŋ', 'ŋ', 'ŋ'],
        exception=['[rl]ŋ'],
        description='Nasals > /ŋ/ intervocalically and in syllable coda'
    )

    # /mn/ > /m/
    word.sub('mn', 'm')

    # Raising of vowels before /ŋ/ plus another consonant
    # word.multisub(
    #     patterns=['ej?ŋ(?!ˈ?[aeɛioɔu]|$)'], # 'oj?ŋ(?!ˈ?[aeɛioɔu]|$)'],
    #     repls=['iŋ'], # 'uŋ'],
    #     description='Vowel raising before /ŋC/'
    # )

    # Nasalization of vowels before /ŋ, m/
    word.multisub(
        patterns=[
            'a(?=[ŋɲm])',
            'e(?=[ŋɲm])',
            'ɛ(?=[ŋɲm])',
            'ˈi(?=[ŋɲm])',
            'i(?=[ŋɲm].*ˈ)',
            'o(?=[ŋɲm])',
            'ɔ(?=[ŋɲm])',
            'u(?=[ŋɲm])'
        ],
        repls=['ã', 'ẽ', 'ɛ̃', 'ˈĩ', r'ĩ', 'õ', 'ɔ̃', 'ũ'],
        description='Nasalization of vowels before /ŋ, m/'
    )

    # /ŋn/ > /nn/
    word.sub('ŋn', 'nn')

    # /aj/ > /ej/
    word.sub('aj', 'ɛj')

    # /ẽ/ raises to /ĩ/ in closed syllables
    word.multisub(
        patterns=['ẽŋ(?=[kɡ])',
                  #'õŋ(?=[kɡ])'
                  ],
        repls=['ĩŋ',
               #'ũŋ'
               ],
        syl_type='CLOSED',
        use_context=True,
        description='/ẽ/ raises to /ĩ/ in closed syllables'
    )

    # /að/ > /aj/ in syllable coda
    # word.sub_syl('að$', 'aj', syl_type='CLOSED', description='/að/ > /aj/ in syllable coda')

    # Nasalization of diphthongs in closed syllables preceded by word-initial /m/
    word.sub_syl(r'^m(ˈ?[aɐeɛioɔu])j', r'm\1̃j̃', syl_type='CLOSED', coda_glide_as_open=False, description='Nasalization of diphthongs in closed syllables preceded by word-initial /m/')

    # Syncope of word-final /e, o/ after intervocalic coronals
    word.sub(rf'([{VOWELS}]̃?[ŋnɾrlzʣs]̪?)[eɛ]$', r'\1', description='Syncope of word-final /e/ after intervocalic coronals and /ŋ/')

    # Syncope of word-final /o/ after intervocalic /ŋ/
    if word.in_region(Galicia):
        word.sub(rf'([{VOWELS}]̃?ŋ)o$', r'\1', description='Syncope of word-final /o/ after intervocalic /ŋ/')

    # Deletion of intervocalic /ŋ/ after nasalized vowels
    word.sub(rf'([{VOWELS}]̃)ŋ(?=ˈ?[{VOWELS}])', r'\1', description='Deletion of intervocalic /ŋ/ after nasalized vowels')

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    # /pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/
    word.multisub(
        patterns=['^[pfk]?ʎ', 'fʎ'],
        repls=['ʧ', 'ʧ'],
        description='/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/'
    )

    # /bl/ > /bɾ/
    word.sub('bl', 'br', description='Rhotacism: /l/ > /r/ after /b/')

    # /β/ strengthens to /v/ after a liquid /r, l/
    word.sub('(?<=[rl])β', 'v', '/β/ strengthens to /v/ after a liquid /r, l/ and before /r/')

    # /ou̯/ simplifies to /ɔ/ before /b, β/
    word.sub('ou̯(?=[bβ])', 'ɔ', description='/ou̯/ simplifies to /ɔ/ before /b, β/')

    # /js/ > /ʃ/ and raises preceding vowel
    word.multisub(
        patterns=['ɔjs', 'ɛjs', 'ajs', 'js'],
        repls=['oʃ', 'eʃ', 'ɛʃ', 'ʃ'],
        description='/js/ > /ʃ/ and raises preceding vowel'
    )

    # Consonant cluster reduction: /str/ > /ss/
    word.sub(r'st[rɾ](?!ˈ)', r'ss', description='Consonant cluster reduction')

    # Deletion of intervocalic /l, n/
    word.sub(
        f'(?<=[{VOWELS}])[ln](?=ˈ?[{VOWELS}])',
        '',
        description='Deletion of intervocalic /l, n/',
        excepted_etyma=[
            'pˈɪɫʊ̃ː', # <pelo>
        ]
    )

    # /β/ elided before /l/ in pretonic syllables
    # e.g. <falar>
    word.sub('βl(?=ˈ)', 'l', description='/β/ elided before /l/ in pretonic syllables', uncertain=True)

    # METAPHONY
    metaphony_exceptions = [
        '[eo](ll|rr|ŋɡ|ss)', # blocked by <ll>, <rr>, <ng>, <ss>
    ]
    if word.in_region(Galicia):
        metaphony_exceptions.extend([
            "[eo][rɾ]n",
        ])
    # stressed /ɛ, ɔ/ raise to /e, o/ when preceding word-final /o/ [u]
    word.multisub(
        patterns=[
            rf'ˈɛ(?!ː)(?=[^{VOWELS}]*o$)',
            rf'ˈɔ(?!ː)(?=[^{VOWELS}]*o$)',
        ],
        repls=['ˈe', 'ˈo'],
        exception=metaphony_exceptions,
        excepted_etyma=[
            "kˈae̯ɫʊ̃ː", # <céu> 'SKY'
            "wˈɛtʊɫʊ̃ː", # <velho> 'OLD'
        ],
        description='Metaphony: stressed /ɛ, ɔ/ raise to /e, o/ when preceding word-final /o/'
    )
    # stressed /e, o/ lower to /ɛ, ɔ/ when preceding word-final /a/
    # only occurs in inflected forms (e.g. feminine adjectives/pronouns), where lemma form does not end in /a/
    # https://estudogeral.sib.uc.pt/bitstream/10316/102606/1/Directions-and-rhythms-of-linguistic-change-Vowel-alternation-and-number-inflexion-in-PortugueseEstudos-de-Linguistica-Galega.pdf
    if word.is_pos(ADJECTIVE_TAG, PRONOUN_TAG):
        word.multisub(
            patterns=[
                rf'ˈe(?=[^{VOWELS}]*a$)',
                rf'ˈo(?=[^{VOWELS}]*a$)',
            ],
            repls=['ˈɛ', 'ˈɔ'],
            description='Metaphony: tressed /e, o/ lower to /ɛ, ɔ/ when preceding word-final /a/'
        )
    
    # /uo/ > /uu/
    word.sub(r'u(̃?)o', r'u\1u', description='/uo/ > /uu/')

    # /b/ > /β/ adjacent to /l, r/
    word.sub(r'([rl])b', r'\1β', description='/b/ > /β/ adjacent to /l, r/')

    # /r/ > /ɾ/ when not geminate, word-initial or post-nasal
    word.multisub(
        patterns=['(?<=[mnɲŋ])r', '^r', '(?<!r)r(?!r)', 'rr'],
        repls=['rr', 'rr', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial or post-nasal'
    )

    # Degemination of sibilants /ʣ~z̪, s/
    word.transform(degeminate, phones=['ʣ', 'z̪', 's'], description='Degemination of sibilants')

    # /r, l/ are reversed in adjacent syllables
    word.sub(r'([rɾ])(ˈ?[aeɛioɔu][^ˈaeɛioɔul]?)l(?!l)', r'l\2\1', description='/r, l/ are reversed in adjacent syllables')

    # Subsequent degemination of /l, n/
    word.transform(degeminate, phones=['n', 'l'], description='Degemination of /l, n/')

    # Loss of /l/ in coda before another consonant (affricates?)
    # e.g. <doce> 'SWEET'
    word.sub_syl(
        fr'l(?=[{AFFRICATES}])',
        '',
        syl_type='CLOSED',
        use_context=True,
        description='Loss of /l/ in coda before another consonant'
    )

    return word


def toMedievalGalicianPortuguese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Medieval Galician-Portuguese")

    # Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʤ/ > /s̪, z̪, ʒ/'
    )

    # Sibilant assimilation
    word.sub(r'([sz]̪?|[ʃʒ])([sz]̪?|[ʃʒ])', r'\1\1', description='Sibilant assimilation')

    # /ɛ̃, ɔ̃/ merge with /ẽ, õ/
    # NB: in Galician this may depend on dialect; some seem to preserve pre-nasal /ɛ, ɔ/
    word.multisub(
        patterns=['ɛ̃', 'ɔ̃'],
        repls=['ẽ', 'õ'],
        description='/ɛ̃, ɔ̃/ merge with /ẽ, õ/'
    )

    return word


def toMedievalGalician(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Medieval Galician')

    # /ae/ > /e/
    word.sub('ae', 'e')

    # Unstressed /eo/ > /jo/
    word.sub(r'(?<!ˈ)eo', r'jo', description='/eo/ > /jo/')

    # Betacism: merger of /v/ with /b~β/
    word.multisub(
        patterns=['(^|[mn])[vβ]', 'v'],
        repls=[r'\1b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    # Postvocalic lenition of voiced stops
    word = IberianSecondLenition(word)

    # Metathesis of /j, w/ following fricatives
    # Galician metathesizes both /j, w/ but Portuguese only metathesizes /j/
    word.sub(fr'([{VOWELS}])([{FRICATIVES}ɡ])([jw])(?!ˈ)', r'\1\3\2', description='Metathesis of /j, w/')

    # Word-final unstressed vowel reduction
    word.multisub(
        patterns=['(?<!ˈ)[ei]$', '(?<!ˈ)[ou]$', '(?<!ˈ)a$'],
        repls=['ɪ', 'ʊ', 'ɐ'],
        description='Word-final unstressed vowel reduction /e~i, o~u, a/ > /ɪ, ʊ, ɐ/'
    )
    # Post-tonic vowel reduction
    word.multisub(
        patterns=[r'(ˈ.+)[aɑ]', r'(ˈ.+)ɛ', r'(ˈ.+)ɔ'],
        repls=[r'\1ɐ', r'\1e', r'\1o'],
        description='Post-tonic vowel reduction'
    )

    # /ɲ/ epenthesis
    word.multisub(
        patterns=[rf'([iu]̃)(ˈ?[{VOWELS}])', r'([o]̃)(ˈ?e)'],
        repls=[r'\1ɲ\2', r'\1ɲ\2'],
        description='/ɲ/ epenthesis'
    )

    # Nasal vowels in denasalize
    word.sub(rf'([{VOWELS}])̃', r'\1', description='Nasal vowels denasalize')

    # Nasal place assimilation
    word.multisub(
        patterns=['ŋ(?=[tdszʃʒnɟlʎ])', 'ŋ(?=[pbm])', 'mn'],
        repls=['n', 'm', 'nn'],
        description='Nasal place assimilation'
    )

    return word


def toModernGalician(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Modern Galician')

    # Resolution of identical vowels in hiatus
    word.sub(r'([aeɛioɔu]̃?)(ˈ)?\1', r'\2\1', description='Resolution of identical vowels in hiatus')
    # Resolution of (non-identical) vowels in hiatus
    word.multisub(
        patterns=[
            'aˈɛ'
        ],
        repls=[
            'ˈɛ'
        ],
        description='Resolution of vowels in hiatus'
    )

    # /a/ > /ɑ/ when adjacent to /ŋ, k, ɡ, l, w/
    word.multisub(
        patterns=['(?<=[ŋkɡɣlw])(ˈ?)a', 'a(?=[ŋkɡɣlw])'],
        repls=[r'\1ɑ', 'ɑ'],
        description='/a/ > /ɑ/ when adjacent to /ŋ, k, ɡ, l, w/'
    )

    # Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
    word.multisub(
        patterns=[r'e([ʃʒ])(?!$)'],
        # r'ɛ([ʎɲ])(?!$)'],
        repls=[r'ej\1'], # , r'ej\1'],
        description='Diphthongization before /ʃ, ʒ/'
    )

    # /ʎ/ > /ɟ/
    word.sub('ʎ', 'ɟ')

    # Voiced sibilants devoice, as in Spanish
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z, ʒ/ > /s, ʃ/'
    )

    # /s̪/ > /θ/
    word.sub('s̪', 'θ', description='/s̪/ > /θ/')

    # /uj/ > /oj/
    word.sub('uj', 'oj')

    return word


def toOldPortuguese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Old Portuguese')

    # Metathesis of /j/ following fricatives
    # Unlike Galician, Portuguese only metathesizes /j/, but not /w/
    word.sub(fr'([{VOWELS}])([{FRICATIVES}])(j)(?!ˈ)', r'\1\3\2', description='Metathesis of /j/')

    word.add_irregularity(
        etyma=[
            'bˈɪbɛrɛ',  # <beber> 'DRINK'
        ],
        patterns=['β'],
        repls=['b'],
    )
    # /β/ > /v/
    word.sub('β', 'v')

    # Verbal infinitives /-ir/ > /-er/ if any preceded by consonant except /n/, or /Cɾ/
    if VERB_TAG in word.pos:
        word.sub(r'([^ɾ][^naeɛioɔu])ˈiɾ$', r'\1ˈeɾ', description='Verbal infinitives: /-ir/ > /-er/')

    # Word-final /ŋ/ undergoes lenition to nasal glides /w̃/ or /j̃/ after non-high vowels
    word.multisub(
            patterns=['(?<=[ao]̃)ŋ$', '(?<=[eɛ]̃)ŋ$'],
            repls=['w̃', 'j̃'],
            description='Word-final /ŋ/ undergoes lenition to nasal glides /w̃/ or /j̃/ after non-high vowels'
    )
    # Then /õw̃/ changes to /ãw̃/
    word.sub('õw̃', 'ãw̃')

    # Deletion of /ŋ/ after nasalized vowels elsewhere
    word.sub('(?<=̃)ŋ', '', description='Deletion of /ŋ/ after nasalized vowels')

    # Resolution of nasal vowels in hiatus
    word.multisub(
        patterns=[
            r"ĩ(?=[aeou])", # nasal glide /j̃/ inserted between /ĩ/ and an oral vowel, e.g. <vinho>
            # r"ũa", # /m/ inserted between /ũ/ and /a/: /ũa/ > /ũma/
            r"ˈ([aeiou])̃\1", # stressed nasal followed by identical oral vowel becomes a single nasal vowel
            r"([aeiou])ˈ\1̃", # unstressed nasal following identical stressed oral vowel becomes a single nasal vowel
            r"ã[ou]", # /ão, ãu/ > nasal diphthong /ãw̃/
            r"ã[ei]", # /ãe, ãi/ > nasal diphthong /ãj̃/
            r"õ[ei]", # /õe, õi/ > nasal diphthong /õj̃/
            r'ẽ([oa])', # nasalization lost: /ẽo, ẽa/ > /ejo, eja/
            r'ã(ˈ[eɛ])', # nasalization lost: /ãe~ãɛ/ > /e~ɛ/
            r"([aeou])̃(ˈ?)a(?!̃)", # Ṽa > Va
        ],
        repls=[
            r'ĩj̃',
            # r'ũma',
            r"ˈ\1̃",
            r"ˈ\1̃",
            r"ãw̃",
            r"ãj̃",
            r"õj̃",
            r'ej\1',
            r'\1',
            r"\1\2a",
        ],
        description='Resolution of nasal vowels in hiatus'
    )

    # /ã/ > /ɐ̃/
    word.sub('ã', 'ɐ̃', description='/ã/ > /ɐ̃/')

    # /s̪, z̪/ merged with /s~z/
    word.multisub(
        patterns=['s̪', 'z̪'],
        repls=['s', 'z'],
        description='/s̪, z̪/ merged with /s, z/')

    # Raising and diphthongization before /ʃ, ʒ/
    word.multisub(
        patterns=[r'ˈe(?=[ʃʒ])', r'ˈɛ(?=[ʃʒ])', r'ˈa(?=[ʃʒ])'],
        repls=['ˈej', 'ˈe', 'ˈaj'],
        description='Raising and diphthongization before /ʃ, ʒ/'
    )

    # Spirantization: /ʧ/ > /ʃ/
    word.sub('ʧ', 'ʃ', description='Spirantization: /ʧ/ > /ʃ/')

    # /r/ > /ʁ/
    word.sub('r', 'ʁ', description='/r/ > /ʁ/')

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

    # Final unstressed vowel reduction /a ɛ e ɔ o/ > /ɐ ɨ u/
    word.multisub(
        patterns=['(?<!ˈ)a$', '(?<!ˈ)[ɛe]$', '(?<!ˈ)[ɔou]$'],
        repls=['ɐ', 'ɨ', 'u'],
        description='Final unstressed vowel reduction'
    )

    # Unstressed /ou̯/ > /ɔ/
    word.sub('(?<!ˈ)ou̯', 'ɔ', description='Unstressed /ou̯/ > /ɔ/')
    
    return word


def toModernPortuguese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Modern Portuguese')

    # /ʎ/ nasalized to /j̃/ after nasal vowels
    word.sub('(?<=̃)ʎ', 'j̃', description='/ʎ/ nasalized to /j̃/ after nasal vowels')

    # Resolution of identical vowels in hiatus
    word.sub(r'([aeɛioɔu]̃?)(ˈ)?\1', r'\2\1', description='Resolution of identical vowels in hiatus')

    # Resolution of other vowels in hiatus: /eo/ > /o/
    word.multisub(
        patterns=[r'(?<!ˈ)[ɨi](ˈ)?([ui])', r'(?<!ˈ)e(ˈ)?([i])', r'[aɐ](ˈ)?([ɛe])', r'u(ˈ)?([oɔ])', r'([ɛe])([aɐ])', '(?<!ˈ)eu'],
        repls=[r'\1\2', r'\1\2', r'\1\2', r'\1\2', r'\1j\2', 'ju'],
        description='Resolution of hiatus'
    )
    # word.sub(r'([aɐeɛiɨoɔu]̃?)(ˈ)?([aeɛioɔu]̃?)(?!$)', r'\2\3', description='Resolution of hiatus')

    # Diphthongization: /Vu, Vo/ > /Vw/
    word.sub('(?<=[aeɛɔ])[uo]', 'w', description='Diphthongization: /Vu, Vo/ > /Vw/')

    # /uj/ > /u/
    word.sub('uj(?!.*[ou]$)', 'u', description='/uj/ > /u/')
    
    # /z, ʒ/ devoice to /s, ʃ/ word-finally
    word.set_rule(
        patterns=['ʒ$', 'z$'],
        repls=['ʃ', 's'],
        id='final sibilant devoicing',
        description='/z, ʒ/ devoice to /s, ʃ/ word-finally'
    )

    # /l/ darkens to /ɫ/ in syllable coda
    word.sub_syl('l$', 'ɫ', syl_type='CLOSED', description='/l/ darkens to /ɫ/ in syllable coda')

    # Diphthongs raise: /ɛj, ɔj/ > /ej, oj/
    word.multisub(
        patterns=['ɔj', 'ɛj'],
        repls=['oj', 'ej'],
        description='Diphthongs raise: /ɛj, ɔj/ > /ej, oj/'
    )

    # Divergence of Brazilian Portuguese
    if word.in_region(Brazil):
        return toBrazilianPortuguese(word, **kwargs)
    
    # NB: some Brazilian dialects also have /s, z/ > /ʃ, ʒ/
    # /s/ > /ʃ/ before obstruents
    word.sub('s(?=[ptk])', 'ʃ', description='/s/ > /ʃ/ before obstruents')

    # /s, z/ > /ʃ, ʒ/ word-finally
    word.multisub(
        patterns=['s$', 'z$'],
        repls=['ʃ', 'ʒ'],
        description='/s, z/ > /ʃ, ʒ/ word-finally'
    )

    # Modern European Portuguese
    word.set_stage('European Portuguese')
    
    # Postvocalic lenition of voiced stops
    word = IberianSecondLenition(word)

    # Nasal vowels in open syllables denasalize when following syllable starts with nasal
    word.sub(r'̃(?=([mnɲŋ]|j̃)ˈ?[aɐeɛiɨoɔu])', r'', description='Nasal vowels in open syllables denasalize')
    # /j̃/ undergoes fortition to /ɲ/ after /i/
    word.sub('(?<=[iu])j̃', 'ɲ', description='/j̃/ undergoes fortition to /ɲ/ after /i, u/')

    # /eV, iV/ > /jV/
    word.multisub(
        patterns=[r'(?<!ˈ)[eɛi]j?(ˈ?[oɔa])', r'(ˈ?)[eɛ]j?(ˈ?[oɔa])'],
        repls=[r'j\1', r'j\1\2'],
        description='/eV, iV/ > /jV/'
    )
    
    # Initial unstressed /o/ > /ɔ/
    word.sub('^o(?!.̯)', 'ɔ', description='Initial unstressed /o/ > /ɔ/', uncertain=True)

    # Unstressed vowel reduction: /a e i o/ > /ɐ ɨ u/
    word.multisub(
        patterns=['(?<!ˈ)a(?!̃)', '(?<!ˈ)e(?![j̃])', '(?<!ˈ)o(?![w̃])'],
        repls=['ɐ', 'ɨ', 'u'],
        description='Unstressed vowel reduction: /a, e, o/ > /ɐ, ɨ, u/'
    )

    # /uˈV/ > /uˈV/
    word.sub('u(?=ˈ[aeɛioɔ])', 'w', description='Diphthongization: /uˈV/ > /wˈV/')

    # Initial /ɨ/ is fronted to /i/
    word.sub('^ɨ', 'i', description='Initial /ɨ/ is fronted to /i/')

    # Diphthongization before palatals /ʎ, ɲ, ʃ, ʒ/
    word.multisub(
        patterns=[r'ˈe(̃)?([ʎɲʃʒ])(?!$)', r'ˈɛ(̃)?([ʎɲ])(?!$)'],
        repls=[r'ˈe\1j\2', r'ˈe\1j\2'],
        description='Diphthongization before /ʎ, ɲ, ʃ, ʒ/'
    )

    # Diphthong shifts
    word.sub(r'e(̃)?j(̃)?', r'ɐ\1j\2', description='Diphthong raising: /ej, ẽj̃/ > /ɐj, ɐ̃j̃/')

    return word


def toBrazilianPortuguese(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Brazilian Portuguese')

    # /ɨ/ > /i/
    word.sub('ɨ' ,'i')

    # Unstressed vowel reduction /a ɛ ɔ/ > /ɐ e o/
    word.multisub(
        patterns=[r'(ˈ.+)a', '(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=[r'\1ɐ', 'e', 'o'],
        description='Unstressed vowel reduction: /a, ɛ, ɔ/ > /ɐ, e, o/'
    )

    # Dark /ɫ/ is vocalized to /w/ in Brazil
    word.sub('ɫ', 'w', description='Dark /ɫ/ is vocalized to /w/')

    # /ɲ/ > /j̃/
    word.sub('ɲ', 'j̃')

    # Brazilian palatalization: /t, d/ > /ʧ, ʤ/ before /i/
    word.multisub(
        patterns=['t(?=ˈ?i)', 'd(?=ˈ?i)'],
        repls=['ʧ', 'ʤ'],
        description='Palatalization: /t, d/ > /ʧ, ʤ/ before /i/'
    )

    # /ʁ/ and syllable-final /ɾ/ > /h~ɦ~χ/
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


OldGalicianPortuguese = Lect(
    name = "Old Galician-Portuguese",
    ancestor = ProtoIberianRomance,
    innovations = [toOldGalicianPortuguese],
    regions = [Portugal]
)

MedievalGalician = Lect(
    name = "Medieval Galician",
    ancestor = OldGalicianPortuguese,
    innovations = [toMedievalGalicianPortuguese, toMedievalGalician],
    regions = [Galicia],
)

Galician = Lect(
    name = "Galician",
    ancestor = MedievalGalician,
    innovations = [toModernGalician],
)

OldPortuguese = Lect(
    name = "Old Portuguese",
    ancestor = OldGalicianPortuguese,
    innovations = [toMedievalGalicianPortuguese, toOldPortuguese],
    regions = [Portugal],
)

ModernPortuguese = Lect(
    name = "Modern Portuguese",
    ancestor = OldPortuguese,
    innovations = [toModernPortuguese],
)

EuropeanPortuguese = Dialect(
    ModernPortuguese,
    name = "European Portuguese",
    regions = [Portugal]
)

BrazilianPortuguese = Dialect(
    ModernPortuguese,
    name = "Brazilian Portuguese",
    regions = [Brazil]
)
