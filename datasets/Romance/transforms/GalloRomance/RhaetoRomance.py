
from datasets.Romance.transforms.GalloRomance.GalloRomance import (
    GalloRhaetian, GalloRoman)
from datasets.Romance.transforms.regions import Alps
from histphon.constants import CONSONANTS, VERB_TAG, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import degeminate, finalDevoicing


def RhaetoRomance(word, **kwargs):
    word.set_stage('Rhaeto-Romance')

    # /β/ > /v/
    word.sub('β', 'v')

    # /sʦʲ/ > /sʲ/
    word.sub('sʦʲ', 'sʲ')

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

    # Loss of /θ/
    word.sub('θ', '', description='Loss of /θ/')

    #Fortition: /θ, ð, x/ > /t, d, k/
    word.multisub(
        patterns=['x', 'ðˈ', 'β'],
        repls=['k', 'dˈ', 'b'], # unsure about /β/ > /b/
        description='Fortition: /θ, ð, x/ > /t, d, k/'
    )

    #De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'c', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʦʲ', 'ʣʲ', 's', 'z', 'ʃ', 'f', 'v', 'm', 'n', 'ɲ', 'l', 'r'], description='De-geminate consonants')
    #word.sub('[kc][kc]', 'k', description='De-geminate consonants')

    #Loss of Gallo-Roman vowel length
    #word.sub('ː(?!r)', '', description='Loss of Gallo-Roman vowel length, except preceding /r/')
    #word.sub_nsyl('ː(?!r)', '', n_syl=1, op='>', description='Loss of Gallo-Roman vowel length in polysyllabic words, except before /r/')

    # Unstressed /o/ > /u/ before /r/
    word.sub(r'(?<!ˈ)[oɔ](ː)?r', r'u\1r', description='Unstressed /o/ > /u/ before /r/')

    #Stressed vowels lengthened before /r/ in closed syllables
    word.sub_syl('(?<=ˈ[aeɛioɔu])(?=r)', 'ː', syl_type='CLOSED', description='Stressed vowels lengthened before /r/ in closed syllables')

    return word

def Rhaeto2Romansch(word, **kwargs):
    word.set_stage('Romansch')

    # Postvocalic /ð/ > /j/
    word.sub(fr'([{VOWELS}ː?])ð(?=[^ˈ{VOWELS}])', r'\1j', description='Postvocalic /ð/ > /j/')

    #Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ/
    word.multisub(
        patterns=['(?<!^)jˈe(?!j)', 'wˈo(?=[mnjrl])', 'wˈ[ou]'],
        repls=['ˈɛ', 'ˈo', 'ˈɔ'],
        description='Reversal of Gallo-Romance diphthongization: /je, wo/ > /ɛ, ɔ~o/'
    )
    # /ɔ/ raises to /o/ before /m, n, j, l/
    word.sub(r'ˈɔ(ː)?(?=[mnjl])', r'ˈo\1', description='/ɔ/ raises to /o/ before /m, n, j, l/')

    #/v/ > /w/ in syllable coda
    word.sub_syl('v$', 'w', syl_type='CLOSED', description='/v/ > /w/ in syllable coda')

    #/c, ɟ/ > /ʨ, ʥ/ except after /w/, else /k, ɡ/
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
    # /bʲ/ > /ʤ/
    word.sub('b[ʲj]', 'ʤ')

    #/ʤ/ > /ʥ/
    word.sub('ʤ', 'ʥ')

    #/jt/ > /tʲ/
    word.sub('jt', 'tʲ', description='Palatalization: /jt/ > /tʲ/')

    # /eː/ > /ej/ before /r, l, n/ (if not followed by another consonant)
    word.set_rule(
        patterns=[f'eː(?=[rln]([{VOWELS}]|$))'], 
        repls=['ej'],
        description='/eː/ > /ej/ before /r, l, n/')
    # /ej/ > /aj/
    word.set_rule(
        patterns=['ej'], 
        repls=['aj'],
        description='/ej/ > /aj/'
    )

    #Shortening of vowels which has been lengthened in stressed open syllables
    #word.sub('ː(?!r)', '', description='Loss of Gallo-Romance vowel length except before /r/')
    # Stressed vowels in open syllables are long, unless followed by a voiceless consonant
    # Stressed vowels in closed syllables are short, unless followed by /r/
    word.set_rule(
        patterns=[rf'(ˈ[{VOWELS}])ː(?!r)'],
        repls=[r'\1'],
        syl_type='CLOSED',
        description='Stressed vowels in closed syllables are shortened'
    )
    word.set_rule(
        patterns=[rf'(ˈ[{VOWELS}])(?![ː̯ptkʧʨfθsʃxhwj]|.̯)'],
        repls=[r'\1ː'],
        syl_type='OPEN',
        use_context=True,
        description='Stressed vowels in open syllables are lengthened'
    )

    #/a, aː/ diphthongize to /au̯/ before nasals
    word.sub('ˈaː?(?=n)', 'ˈau̯', description='/a/ diphthongizes to /au̯/ before /n/')

    #/l/ > /ɫ/ > /w/ in syllable coda after /a/
    word.sub_syl(r'(a+.*)l(?!$)', r'\1w', syl_type='CLOSED', use_context=True, description='/l/ > /ɫ/ > /w/ in syllable coda after /a/')
    # After /ɛ/, /l/ deletes in polysyllabic words
    word.sub(rf'([{VOWELS}].*)ɛl', r'\1ɛ', description='/l/ deletes in syllable coda after /ɛ/')

    #/ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    #/ɔ/ fronts to /ɛ/ before /ʎ/
    word.sub('ɔ(?=ʎ)', 'ɛ', description='/ɔ/ fronts to /ɛ/ before /ʎ/')

    #/u/ > /y/ > /i/
    word.sub('u(?!̯)', 'y', description='/u/ > /y/')
    word.sub('y', 'i', description='/y/ > /i/')

    #/o/ > /u/ before liquids and nasals
    word.sub(r'o(ː)?(?=[rlʎmnɲŋ])', r'u\1', description='/o/ > /u/ before liquids and nasals')

    # Stressed /a/ > /ɔ/ before nasals
    word.sub('ˈa(?=[mnɲŋ])', 'ˈɔ', description='Stressed /a/ > /ɔ/ before nasals')

    #/l/ palatalizes to /ʎ/ word-initially before /i/
    word.sub('^l(?=ˈ?i)', 'ʎ', description='/l/ palatalizes to /ʎ/ word-initially before /i/')

    # /k/ > /ʨ/ before front vowels
    word.multisub(
        patterns=['k(?=ˈ?[iyeɛj])', 'ɡ(?=ˈ?[iyeɛj])'],
        repls=['ʨ', 'ʥ'],
        description='Velar palatalization before front vowels /k, ɡ/ > /ʨ, ʥ/'
    )
    #/sʲ, zʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʒ, ʧ, ʤ, ʨ/
    word.multisub(
        patterns=['sʲ', 'zʲ', 'ʦʲ', 'ʣʲ', 'tʲ'],
        repls=['ʃ', 'ʒ', 'ʧ', 'ʤ', 'ʨ'],
        description='/sʲ, zʲ, ʦʲ, ʣʲ, tʲ/ > /ʃ, ʒ, ʧ, ʤ, ʨ/'
    )
    # /ŋt/ > /nʨ/
    word.sub('ŋt', 'nʨ')

    # Initial /s/ > /ʃ/ before plosives
    word.sub('^s(?=[ptk])', 'ʃ', description='Initial /s/ > /ʃ/ before plosives')

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'ʥ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')

    # /ʒ/ merged with /ʃ/
    word.sub('ʒ', 'ʃ', description='/ʒ/ merged with /ʃ/')

    # Posttonic unstressed vowels are reduced to /ə/
    # Pretonic /a/ also reduced to schwa
    word.multisub(
        patterns=[r'(ˈ.+)[aeɛioɔu](?!̯)', r'a(?=.*ˈ)'],
        repls=[r'\1ə', 'ə'],
        #exception=['ˈə.̯'],
        description='Unstressed vowels are reduced to /ə/'
    )
    # /əu̯/ (or unstressed /au̯/) simplified to /u/
    word.sub('əu̯', 'u')
    
    # Verbs ending in unstressed vowel/schwa lose this ending
    if VERB_TAG in word.pos:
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
    word.sub(rf'(?<=[{VOWELS}])d(?!ˈ)', '', description='Postvocalic /d/ > /∅/ in syllable coda')

    word.set_rule(patterns=['ŋ(?=[tdsz])'], repls=['n'], description='Nasal place assimilation')

    # /l/ > /w/ in syllable coda before another consonant
    word.sub_syl(rf'([{VOWELS}].*)l(?=[{CONSONANTS}])', r'\1w',
                 syl_type='CLOSED',
                 use_context=True,
                 description='/l/ > /w/ in syllable coda')

    # Unstressed /ow/ > /u/
    word.sub('(?<!ˈ)ow', 'u', description='Unstressed /ow/ > /u/')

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

def Rhaeto2Friulian(word, **kwargs):
    word.set_stage('Friulian')

    # Word-final /jr/ > /ri/
    word.sub('jr$', 'ri', description='Word-final /jr/ > /ri/')

    # Loss of Gallo-Roman vowel length in open syllables
    word.sub_syl('ː', '', syl_type='OPEN', description='Loss of Gallo-Roman vowel length in open syllables')

    # /ð/ > /d/
    word.sub('ð', 'd')

    # /n/ palatalizes to /ɲ/ word-initially
    # word.sub('^n', 'ɲ', description='/n/ palatalizes to /ɲ/ word-initially')
    # word.sub('^nw', 'ɲ')
    
    # /n/ > /ŋ/ word-finally
    word.sub('n$', 'ŋ', description='/n/ > /ŋ/ word-finally')
    # Loss of vowel length before coda nasals
    word.sub_syl('ː(?=[ŋm])', '', description='Loss of vowel length before coda nasals')

    # /o/ raises to /u/ before palatals (not /ɲ/?)
    word.sub('o(?=[jʧ]|.ʲ)', 'u', description='/o/ raises to /u/ before palatals')

    #/ʦʲ/ > /ʧ/
    word.sub('ʦʲ?', 'ʧ', description='/ʦ, ʦʲ/ > /ʧ/')

    #Loss of palatalization
    word.multisub(
        patterns=['c$', 'sʲ', 'zʲ', 'ʣʲ'],
        repls=['k', 's', 'z', 'ʣ'],
        description='Loss of palatalization'
    )
    
    # /ʦ, ʣ/ > /s, z/
    word.multisub(
        patterns=['ʦ', 'ʣ'],
        repls=['s', 'z'],
        description='/ʦ, ʣ/ > /s, z/'
    )

    #Diphthongs shift to monophthongs: short before nasals, long elsewhere
    word.multisub(
        patterns=[r'j(ˈ)?eː?(?![mnɲŋ])', r'w(ˈ)?oː?(?![mnɲŋ])', r'j(ˈ)?eː?(?=[mnɲŋ])', r'w(ˈ)?oː?(?=[mnɲŋ])'],
        repls=[r'\1iː', r'\1uː', r'\1ɛ', r'\1o'],
        description='Diphthongs shift to monophthongs: short before nasals, long elsewhere'
    )
    
    # Stressed /ɔ/ raises to /o/ before nasal in syllable coda
    word.sub_syl('ˈɔ(?=[ŋ])', 'ˈo', syl_type='CLOSED', description='Stressed /ɔ/ raises to /o/ before nasal in syllable coda')
    # Stressed initial /ɔ/ acquires epenthetic /v/
    word.sub('^ˈɔ', 'vˈɔ', description='Initial /ɔ/ acquires epenthetic /v/')
    # /ɔ, ɔː/ > /wɛ, wa/
    word.multisub(
        patterns=[r'(ˈ)?ɔː', r'ˈɔ'],
        repls=[r'w\1a', r'wˈɛ'],
        description='/ɔ, ɔː/ > /wɛ, wa/'
    )
    # /ˈɛ/ > /jˈɛ/
    word.sub('(?<![ʧɲw])ˈɛ(?!ŋ)', 'jˈɛ', description='/ɛ/ > /jɛ/')
    # /wɛ/ > /wi/ before nasals
    word.sub('wˈɛ(?=[mnŋ])', 'wˈi', description='/wɛ/ > /wi/ before nasals')

    # Stressed /aw/ > /ɔ/ except before /r/
    word.sub_syl('ˈa(w|u̯)(?!r)', 'ˈɔ', syl_type='ALL', description='Stressed /aw, au̯/ > /ɔ/')

    # /Cʎ/ > /Cl/
    word.sub(r'([ptkf])ʎ', r'\1l', description='/Cʎ/ > /Cl/')
    
    # /ʎ/ > /j/, except word-final where it becomes /li/
    word.sub('ʎ$', 'li', description='Word-final /ʎ/ > /li/')
    word.sub('ʎ', 'j')

    # Unstressed /ɛ, ɔ/ merge with /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ', '(?<!ˈ)ɔ'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ merge with /e, o/'
    )

    #Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɟ', 'ɡ', 'v', 'ð', 'z', 'ʒ', 'ɣ'], description='Final obstruent devoicing')

    #Final /a/ > /e/
    word.sub('a$', 'e', description='Final /a/ > /e/')

    # /j/ lost between front vowels
    word.sub(r'([ieɛ])j([ieɛ])', r'\1\2', description='/j/ lost between front vowels')

    #Loss of final /r/ in verb infinitives
    if VERB_TAG in word.pos:
        word.sub(r'([aeɛəioɔu]ː?)r$', r'\1', description='Loss of final /r/ in verb infinitives')

    return word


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
