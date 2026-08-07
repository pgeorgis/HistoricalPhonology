
from datasets.Romance.transforms.GalloRomance.GalloRomance import (
    toGalloRhaetian, GalloRoman)
from datasets.Romance.transforms.regions import Alps, Italy
from histphon.constants import CONSONANTS, INFINITIVE_TAG, VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


def toRhaetoRomance(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Rhaeto-Romance')

    # /β/ > /v/
    word.sub('β', 'v')

    # /sʦʲ/ > /sʲ/
    word.sub('sʦʲ', 'sʲ')

    # Palatal fortition: Intervocalic /j/ > /ʝ/
    # word.sub(r'([aeɛəioɔu]ː?)j(?=ˈ?[aeɛəioɔu])', r'\1ʝ', description='Fortition: Intervocalic /j/ > /ʝ/')
    # word.sub('ç', 'ʧ')
    word.multisub(
        patterns=[r'([aeɛəioɔu]ː?)j(?=ˈ?[aeɛəioɔu])', 'ç', 'ʝ'],
        repls=[r'\1ʝ', 'ʧ', 'ʤ'],
        description='Palatal fortition: /ç, ʝ, j/ > /ʧ, ʤ, ʝ/'
    )

    # /ɣ/ > /j/
    word.sub('ɣ', 'j')

    # Final /Cre/ > /Cer/
    word.sub(rf'([{CONSONANTS}])re$', r'\1er', description='Final /Cre/ > /Cer/')

    # /ij/ > /ej/ > /ei̯/
    word.sub('ij', 'ei̯')

    return word


def toRomansch(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Romansch')

    # Velar fricatives > /w/ > /u̯/ in coda after back vowels
    # uncertain, seems to be shared with Old French
    word.sub('(?<=[uo])[ɣx]', 'u̯', description='Velar fricatives > /w/ > /u̯/ in coda after back vowels', uncertain=True)

    # /eː/ > /ei̯/
    word.sub('eː(?!ʎ)', 'ei̯')

    # /i̯e/ > /iə̯/ in closed syllables, but not before palatals
    word.sub_syl('i̯ˈe(?![jʎɲ])', 'ˈiə̯', syl_type='CLOSED', description='/i̯e/ > /iə̯/ in closed syllables')
    # /i̯e/ monophthongizes to /eː/ elsewhere
    word.sub('i̯ˈe', 'ˈeː', description='/i̯e/ monophthongizes to /eː/')

    # /u̯ou̯/ dissimilates to /i̯ɛu̯/
    word.sub('(w|u̯)(ˈ?)o(w|u̯)', r'i̯\2ɛ\3', description='/u̯ou̯/ dissimilates to /i̯ɛu̯/')

    # Loss of remaining palatal and velar fricatives
    word.sub('[ɣxç]', '', description='Loss of velar fricatives')

    # /u̯o/ monophthongizes to /oː/
    word.sub('u̯ˈo', 'ˈoː', description='/u̯o/ monophthongizes to /oː/')

    # /u/ > /y/
    word.sub('u(?!̯|ː?[ʎa])', 'y', description='/u/ > /y/')

    # /ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    # Umlaut: /o/ > /ø/ adjacent to /ʎ/
    word.multisub(
        patterns=['o(?=ː?ʎ)', r'(?<=ʎ)(ˈ?)o'],
        repls=['ø', r'\1ø'],
        description='/o/ fronts to /ø/ adjacent to /ʎ/'
    )

    # /oː/ > /uː/
    word.sub('oː(?![jfwʎ])', 'uː')

    # Unstressed /o/ > /u/ before /r/
    word.sub(r'(?<!ˈ)[oɔ](ː)?r', r'u\1r', description='Unstressed /o/ > /u/ before /r/')

    # Stressed vowels lengthened before /r/ in closed syllables
    word.sub_syl('(?<!̯)(ˈ[aeɛioɔu])(?=r(?!r))', r'\1ː', syl_type='CLOSED', use_context=True, description='Stressed vowels lengthened before /r/ in closed syllables')

    # /b/ > /v/ adjacent to /l, r/
    word.sub(r'([rl])(b|(p$))', r'\1v', description='/b/ > /v/ adjacent to /l, r/')

    # Loss of dental fricatives with compensatory lengthening
    word.sub(r'ː?[θð]', 'ː', description='Loss of dental fricatives')

    # /ɔ/ raises to /o/ before /m, n, j, l/
    word.sub(r'ˈɔ(ː)?(?=[mnjl])', r'ˈo\1', description='/ɔ/ raises to /o/ before /m, n, j, l/')

    # /v/ > /w/ in syllable coda
    word.sub_syl('v$', 'w', syl_type='CLOSED', description='/v/ > /w/ in syllable coda')

    # /jw/ > /w/
    word.sub('jw', 'w', description='/jw/ > /w/')

    # /gw/ > /g/
    word.sub('ɡw', 'g')

    # /ŋt/ > /ŋc/
    word.sub('ŋt', 'ŋc', uncertain=True)

    # /jt/ > /tʲ/
    word.sub('jt', 'tʲ', description='Palatalization: /jt/ > /tʲ/')

    # /bʲ/ > /ʤ/
    word.sub('b[ʲj]', 'ʤ')
    
    # /ʣʲ/ merges with /zʲ/
    word.sub('ʣʲ', 'zʲ', description='/ʣʲ/ merges with /zʲ/')
    
    # /sʲ, zʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʒ, ʧ, ʤ, ʨ/
    word.multisub(
        patterns=['s+ʲ', 'z+ʲ', 'ʦ+ʲ', 't+ʲ'],
        repls=['ʃ', 'ʒ', 'ʧ', 'ʨ'],
        description='/sʲ, zʲ, ʦʲ, tʲ/ > /ʃ, ʒ, ʧ, ʨ/'
    )
    # /ʒ/ merged with /ʃ/
    word.sub('ʒ', 'ʃ', description='/ʒ/ merged with /ʃ/')

    # /c, ɟ/ > /ʨ, ʥ/ except after /w/, else /k, ɡ/
    word.multisub(
        patterns=['(?<![w̯])c', '(?<![w̯])ɟ'],
        repls=['ʨ', 'ʥ'],
        description='/c, ɟ/ > /ʨ, ʥ/ except after /w~u̯/'
    )
    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['k', 'ɡ'],
        description='/c, ɟ/ > /k, ɡ/ after /w~u̯/'
    )

    # /ʤ/ > /ʥ/
    word.sub('ʤ', 'ʥ')
    
    # /ts/ coalesces to /ʦ/
    word.sub('t+s', 'ʦ', description='/ts/ coalesces to /ʦ/')

    # /ei̯/ > /ai̯/
    word.set_rule(
        patterns=['ei̯'], 
        repls=['ai̯'],
        description='/ei̯/ > /ai̯/'
    )

    # Shortening of vowels which has been lengthened in stressed open syllables
    # word.sub('ː(?!r)', '', description='Loss of Gallo-Romance vowel length except before /r/')
    # Stressed vowels in open syllables are long, unless followed by a voiceless consonant
    # Stressed vowels in closed syllables are short, unless followed by /r/
    word.set_rule(
        patterns=[rf'(ˈ[{VOWELS}])ː(?!r)'],
        repls=[r'\1'],
        syl_type='CLOSED',
        description='Stressed vowels in closed syllables are shortened'
    )
    # word.set_rule(
    #     patterns=[rf'(ˈ[{VOWELS}])(?![ː̯ptkʧʨfθsʃxhwj]|.̯)'],
    #     repls=[r'\1ː'],
    #     syl_type='OPEN',
    #     use_context=True,
    #     description='Stressed vowels in open syllables are lengthened'
    # )

    # /a, aː/ diphthongize to /au̯/ before nasals
    word.sub('(?<!w)ˈaː?(?=n($|[^n]))', 'ˈau̯', description='/a/ diphthongizes to /au̯/ before /n/')

    word.set_rule(patterns=['ŋ(?=[tdszʨʥ])'], repls=['n'], description='Nasal place assimilation')

    # De-geminate consonants
    word.transform(degeminate, phones=list(CONSONANTS) + ['ʦʲ'], description='De-geminate consonants')

    # /l/ > /ɫ/ > /w/ in syllable coda after /a/
    word.sub_syl(r'(a+.*)l(?!$|[pbfvm])', r'\1w', syl_type='CLOSED', use_context=True, description='/l/ > /ɫ/ > /w/ in syllable coda after /a/')
    # After /ɛ/, /l/ deletes in polysyllabic words
    word.sub(rf'([{VOWELS}].*)ɛl', r'\1ɛ', description='/l/ deletes in syllable coda after /ɛ/')

    # /y/ > /i/
    word.sub('y', 'i', description='/y/ > /i/')
    # /ø/ > /e/
    word.sub('ø', 'e', description='/ø/ > /e/')

    # /o/ > /u/ before tautosyllabic liquids and nasals
    word.sub_syl(r'o(ː)?(?=[rlʎmnɲŋ])', r'u\1', description='/o/ > /u/ before tautosyllabic liquids and nasals')

    # Stressed /a/ > /ɔ/ before nasals
    word.sub('(?<!w)ˈa(?=ː?[mnɲ])', 'ˈɔ', description='Stressed /a/ > /ɔ/ before nasals')

    # /l/ palatalizes to /ʎ/ word-initially before /i/
    word.sub('^l(?=ˈ?i(?!̯))', 'ʎ', description='/l/ palatalizes to /ʎ/ word-initially before /i/')

    # /k/ > /ʨ/ before front vowels
    word.multisub(
        patterns=['k(?=ˈ?[iyeɛj])', 'ɡ(?=ˈ?[iyeɛj])'],
        repls=['ʨ', 'ʥ'],
        description='Velar palatalization before front vowels /k, ɡ/ > /ʨ, ʥ/'
    )

    # /s/ > /ʃ/ before voiceless consonants
    word.sub('s(?=[ptkʨ])', 'ʃ', description='/s/ > /ʃ/ before voiceless consonants')
    word.sub('s(?=[bdɡv])', 'ʒ', description='/s/ > /ʒ/ before voiced consonants')
    # Initial /s/ > /ʃ/ before /m, n, r/
    word.sub('&s(?=[mnr])', 'ʃ', description='Initial /s/ > /ʃ/ before /m, n, r/')

    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'ʥ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')


    # Posttonic unstressed vowels are reduced to /ə/
    # Pretonic /a, e/ also reduced to schwa
    word.multisub(
        patterns=[r'(ˈ.+)[aeɛioɔu](?!̯)', r'[ae](?=.*ˈ)', rf'([{VOWELS}][ː̯]?)ə(?=r)', rf'([{VOWELS}]̯?)ə(?!̯)'],
        repls=[r'\1ə', 'ə', r'\1', r'\1'],
        # exception=['ˈə.̯'],
        description='Unstressed vowels are reduced to /ə/'
    )
    # /əu̯/ (or unstressed /au̯/) simplified to /u/
    word.sub('əu̯', 'u')

    return word


def toLadin(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Ladin')

    # Postvocalic /t, d/ > /θ, ð/ in syllable coda
    word.sub_syl(rf'([{VOWELS}][ː̯]?)d(?![ˈd])', r'\1ð', syl_type='CLOSED', use_context=True, description='Postvocalic /d/ > /ð/ in syllable coda')
    word.sub_syl(rf'([{VOWELS}][ː̯]?)t(?![ˈt])', r'\1θ', syl_type='CLOSED', use_context=True, description='Postvocalic /t/ > /θ/ in syllable coda')

    # De-geminate consonants
    word.transform(degeminate, phones=list(CONSONANTS) + ['ʦʲ'], description='De-geminate consonants')

    # /oː/ > /ou̯/ in closed syllables (but not before nasals)
    word.sub_syl('oː(?![mnɲŋ])', 'ou̯', syl_type='CLOSED', description='/oː/ > /ou̯/ in closed syllables')
    # /eː/ > /ei̯/
    word.sub('eː(?![ʎɲ])', 'ei̯')
    # /aː/ > /ae̯/ > /e/ (but not before nasals)
    word.sub_syl('aː(?![mnɲŋʎ])', 'e', syl_type='CLOSED', illegal_onset=['ɡw'], description='/aː/ > /ae̯/ > /e/ in closed syllables')

    # Loss of Gallo-Romance vowel length
    word.sub('ː', '', description='Loss of vowel length')

    # /u̯o/ > /o/ in open syllables
    word.sub_syl('u̯ˈo', 'ˈo', syl_type='OPEN', coda_glide_as_open=False, description='/u̯o/ > /o/ in open syllables')
    # /u̯o/ > /u̯ɛ/ in closed syllables
    word.sub(r'u̯(ˈ)?oj?', r'u̯\1ɛ', description='/u̯o/ > /u̯ɛ/ in closed syllables')

    # /kw, ɡw/ > /k, ɡ/
    word.sub('(?<=[kɡ])w(?!ˈ?ɛ)', '', description='/kw, ɡw/ > /k, ɡ/')

    # Unstressed /au̯/ > /o/
    word.sub('(?<!ˈ)au̯', 'o', description='Unstressed /au̯/ > /o/')

    # Final /c/ > /k/
    word.sub('c$', 'k', description='Final /c/ > /k/')
    # /c/ > /ʨ/ elsewhere
    word.sub('(c|ʦʲ)', 'ʨ', description='/c, ʦʲ/ > /ʨ/')
    # /ɟ/ > /ʥ/
    word.sub('ɟ', 'ʥ')
    # /sʲ/ > /ʃ/
    word.sub('sʲ', 'ʃ')
    # /zʲ, ʣʲ/ > /ʒ/
    word.sub('[zʣ]ʲ', 'ʒ')
    # # /ʣʲ/ > /ʤ/
    # word.sub('ʣʲ', 'ʤ')
    # /sʨ/ > /ʃʨ/
    word.sub('sʨ', 'ʃʨ')
    # /Nʤ/ > /nʥ/
    word.sub('[ɲn]ʤ', 'nʥ', description='/Nʤ/ > /nʥ/')
    # /ʤ/ > /ʒ/ except after /n/
    word.sub('ʤ', 'ʒ')

    # Loss of dental fricatives
    word.sub(r'[θð]', '', description='Loss of dental fricatives')

    word.set_rule(patterns=['ŋ(?=[tdsz])'], repls=['n'], description='Nasal place assimilation')

    # /l/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{VOWELS}].*)l(?=[{CONSONANTS}])', r'\1w',
                 syl_type='CLOSED',
                 use_context=True,
                 description='/l/ > /w/ in syllable coda')

    # Initial /s/ > /ʃ/ before /p, t, k/
    word.sub('^s(?=[ptk])', 'ʃ', description='Initial /s/ > /ʃ/ before /p, t, k/')

    # Unstressed /ow/ > /u/
    word.sub('(?<!ˈ)ow', 'u', description='Unstressed /ow/ > /u/')
    
    # Loss of final -r in verbal infinitives
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        word.sub('r$', '', description='Loss of final -r in verbal infinitives')

    word.multisub(
        patterns=[
            '(?<=[pbfv])ʎ',
            'iʎ',
            r'([^kɡ])[kɡ]?ʎ',
            r'^([kɡ])ʎ'
            ],
        repls=['l', 'i', r'\1dl', r'\1l'],
        description='/(C)ʎ/ > /l~dl~∅/'
    )

    return word


def toFriulian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage('Friulian')

    # De-geminate consonants
    word.transform(degeminate, phones=list(CONSONANTS) + ['ʦʲ', 'sʲ'], description='De-geminate consonants')

    word.sub('ŋ(?=[tdszʨʥ])', 'n', description='Nasal place assimilation')

    # Word-final /jr/ > /ri/
    word.sub('jr$', 'ri', description='Word-final /jr/ > /ri/')

    # Word-final /ʎ/ > /li/
    word.sub('ʎ$', 'li', description='Word-final /ʎ/ > /li/')

    # Initial /u̯/ > /w/ > /v/
    word.sub('^u̯(?!ˈo[vf])', 'v', description='Initial /u̯/ > /w/ > /v/')

    # /i̯e, u̯o/ > /e, o/ before in closed syllables before nasals
    word.multisub(
        patterns=[
            r'i̯(ˈ)?e(?=[mnɲŋ])',
            r'u̯(ˈ)?o(?=[mnɲŋ])',
        ],
        repls=[r'\1e', r'\1o'],
        syl_type='CLOSED',
        description='/i̯e, u̯o/ > /e, o/ before in closed syllables before nasals'
    )

    # /i̯e, u̯o/ > /iː, uː/ in closed syllables
    word.multisub(
        patterns=[
            r'i̯(ˈ)?e',
            r'u̯(ˈ)?o',
        ],
        repls=[r'\1iː', r'\1uː'],
        syl_type='CLOSED',
        description='/i̯e, u̯o/ > /iː, uː/ in closed syllables'
    )
    
    # /u̯o/ > /u̯e/ in open syllables
    word.sub_syl(r'u̯(ˈ)?o', r'u̯\1e', syl_type='OPEN', description='/u̯o/ > /u̯e/ in open syllables')

    # Stressed /ɔ/ > /u̯e/
    word.sub('ˈɔ(?!ː)', 'u̯ˈe', description='Stressed /ɔ/ > /u̯e/')
    
    # /ɛ/ > /i/ in closed syllables before nasals
    word.sub_syl('ɛ(?=[mnɲŋ])', 'i', description='/ɛ/ > /i/ in closed syllables before nasals')
    # Post-tonic /e/ > /i/ before nasals
    word.sub('(ˈ.+)e(?=[mnɲŋ])', r'\1i', description='Post-tonic /e/ > /i/ before nasals')

    # /ɡw/ > /vw/ before stressed vowels
    word.sub('ɡw(?=ˈ)', 'vw', description='/ɡw/ > /vw/ before stressed vowels')
    # /ɡw/ > /ɡ/ elsewhere
    word.sub('ɡw', 'ɡ', description='/ɡw/ > /ɡ/')

    # Loss of Gallo-Roman vowel length in open syllables
    word.sub_syl('ː', '', syl_type='OPEN', description='Loss of Gallo-Roman vowel length in open syllables')

    # /ð/ > /d/
    word.sub('ð', 'd')

    # /n/ palatalizes to /ɲ/ word-initially
    # word.sub('^n', 'ɲ', description='/n/ palatalizes to /ɲ/ word-initially')
    # word.sub('^nw', 'ɲ')
    
    # /n, m/ lost in coda after /r/
    word.sub_syl('r[nm]', 'r', description='/n, m/ lost in coda after /r/')
    
    # /n/ > /ŋ/ word-finally
    word.sub('n$', 'ŋ', description='/n/ > /ŋ/ word-finally')
    # Loss of vowel length before coda nasals
    word.sub_syl('ː(?=[ŋm])', '', description='Loss of vowel length before coda nasals')

    # Unstressed /o/ > /u/ before /r/
    word.sub(r'(?<!ˈ)o(ː)?r', r'u\1r', description='Unstressed /o/ > /u/ before /r/')
    # /o/ raises to /u/ before palatals (not /ɲ/?)
    word.sub('o(?=[jʧʎ]|.ʲ)', 'u', description='/o/ raises to /u/ before palatals')

    # /ʦʲ/ > /ʧ/
    word.sub('ʦʲ?', 'ʧ', description='/ʦ, ʦʲ/ > /ʧ/')

    # Loss of palatalization
    word.multisub(
        patterns=['sʲ', 'zʲ', 'ʣʲ'],
        repls=['s', 'z', 'ʣ'],
        description='Loss of palatalization'
    )
    
    # /ʦ, ʣ/ > /s, z/
    word.multisub(
        patterns=['ʦ', 'ʣ'],
        repls=['s', 'z'],
        description='/ʦ, ʣ/ > /s, z/'
    )
    
    # Stressed /ɔ/ raises to /o/ before nasal in syllable coda
    word.sub_syl('ˈɔ(?=[ŋ])', 'ˈo', syl_type='CLOSED', description='Stressed /ɔ/ raises to /o/ before nasal in syllable coda')

    # Stressed /ɛ/ > /i̯e/
    # not before nasals
    # not after /n/, presumably because resulting [ni̯e] is too acoustically similar to [ɲe]
    word.sub('(?<![ʧɲnw̯])ˈɛ(?![nŋm])', 'i̯ˈe', description='Stressed /ɛ/ > /i̯e/')

    # /u̯e/ > /u̯i/ before nasals
    word.sub('u̯ˈe(?=[mnŋ])', 'u̯ˈi', description='/u̯e/ > /u̯i/ before nasals')
    # /u̯e/ > /u̯a/ before /r/
    word.sub('u̯ˈe(?=r)', 'u̯ˈa', description='/u̯e/ > /u̯a/ before /r/')

    # Stressed /aw/ > /ɔ/ except before /r/
    word.sub_syl('ˈa(w|u̯)(?!r)', 'ˈɔ', syl_type='ALL', description='Stressed /aw, au̯/ > /ɔ/')

    # /Cʎ/ > /Cl/
    word.sub(r'([ptkfɡ])ʎ', r'\1l', description='/Cʎ/ > /Cl/')
    
    # /ʎ/ > /j/
    word.sub('ʎ', 'j')

    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɟ', 'ɡ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing')

    # Final /a/ > /e/
    word.sub('a$', 'e', description='Final /a/ > /e/')

    # /j/ lost between front vowels
    word.sub(r'([ieɛ])j([ieɛ])', r'\1\2', description='/j/ lost between front vowels')

    # Loss of final /r/ in verb infinitives
    if VERB_TAG in word.pos:
        word.sub('er$', 'i', description='Verbal infinitives in /-er/ > /-i/')
        word.sub(r'([aeɛəioɔu]ː?)r$', r'\1', description='Loss of final /r/ in verb infinitives')

    return word


Friulian = Lect(
    name = "Friulian",
    ancestor = GalloRoman,
    innovations = [toGalloRhaetian, toRhaetoRomance, toFriulian],
    regions = [Alps, Italy]
)

Ladin = Lect(
    name = "Ladin",
    ancestor = GalloRoman,
    innovations = [toGalloRhaetian, toRhaetoRomance, toLadin],
    regions = [Alps, Italy]
)

Romansch = Lect(
    name = "Romansch",
    ancestor = GalloRoman,
    innovations = [toGalloRhaetian, toRhaetoRomance, toRomansch],
    regions = [Alps]
)
