from datasets.Romance.transforms.EarlyRomance import ProtoRomance
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldCatalan
from datasets.Romance.transforms.IberoRomance.IberoRomance import ProtoIberianRomance, IberianSecondLenition
from datasets.Romance.transforms.regions import Asturias, Castile, Leon, Pyrenees, TierradeMiranda
from histphon.constants import VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import degeminate


def toOldSpanish(word: Reflex, **kwargs):
    # OLD SPANISH
    if word.in_region(Castile):
        word.set_stage("Old Castilian")
    elif word.in_region(Asturias):
        word.set_stage("Old Asturian")
    elif word.in_region(Leon):
        word.set_stage("Old Leonese")
    else:
        word.set_stage('Old Spanish')

    # /r, l/ are reversed in adjacent syllables
    word.sub(r'r(ˈ?[aeɛioɔu][^ˈaeɛioɔul]?)l(?!l)', r'l\1r', description='/r, l/ are reversed in adjacent syllables')
    
    # Nasal place assimilation
    word.set_rule(
        patterns=[
            r'[mnɲŋ](?=[pbβvf])',
            r'[mnɲŋ](?=[tdszʃʒ])',
            r'[mnɲŋ](?=[kɡx])',
        ],
        repls=['m', 'n', 'ŋ'],
        id='Nasal place assimilation',
        description='Nasal place assimilation',
    )
    
    # /eje/ > /ee/
    word.sub(r'(ˈ)?ej(ˈ)?e', r'\1e\2e', description='/j/ deleted between identical vowels')
    
    # Stressed /ɔ/ > /o/ before /ʎ, ɲ/
    if word.in_region(Castile):
        word.sub('ˈɔ(?=[ʎɲ])', 'ˈo', description='Stressed /ɔ/ > /o/ before /ʎ, ɲ/')

    # /o/ > /u/ before nasals in closed syllables
    word.sub_syl('ˈo(?=[nɲŋ])', 'ˈu', syl_type='CLOSED', description='/o/ > /u/ before nasals in closed syllables')

    # Resolution of adjacent sibilants
    word.sub(r'([sz])([ʦʣ])', r'\2', description='Resolution of adjacent sibilants')

    # /Nʎ/ > /ɲ/
    word.sub('[nŋ]ʎ', 'ɲ', description='/Nʎ/ > /ɲ/')

    # Nasal place assimilation
    word.multisub(
        patterns=['n(?=[pbm])', 'n(?=[kɡxŋ])'],
        repls=['m', 'ŋ'],
        description='Nasal place assimilation'
    )

    # /eV/ > /jV/
    word.multisub(
        patterns=[r'(?<!ˈ)[eɛi]j?(ˈ?[oɔa])', r'(ˈ?)[eɛ]j?(ˈ?[oɔa])'],
        repls=[r'j\1', r'j\1\2'],
        description='/eV, iV/ > /jV/'
    )

    # Word-initial /j/ > /ʝ/
    word.sub('^j', 'ʝ', description='Word-initial /j/ > /ʝ/')

    # /sʲ, zʲ/ merged with /ʃ, ʣ/
    word.multisub(
        patterns=['sʲ', 'zʲ'],
        repls=['ʃ', 'ʣ'],
        description='/sʲ, zʲ/ merged with /ʃ, ʣ/',
        uncertain=True
    )

    # /ss/ > /ʃ/
    # word.sub('ss', 'ʃ', description='/ss/ > /ʃ/')

    # Loss of palatalization
    word.sub('ʲ', '', description='Loss of palatalization')

    # Leonese: /ʝ/ > /ʤ/
    if word.in_region(Leon):
        word.sub('ʝ', 'ʤ')

    if word.in_region(Castile, Asturias):
        # /kʎ, pʎ, fʎ/ > /ʎ/
        word.sub('[kpf]ʎ', 'ʎ', description='/kʎ, pʎ, fʎ/ > /ʎ/')
    if word.in_region(Castile):
        # Post-vocalic /ʎ/ fricativizes to /ɮ/
        word.sub('(?<=[aeɛioɔu])ʎ', 'ɮ', description='Post-vocalic /ʎ/ fricativizes to /ɮ/')
        # Assibilation: /ɮ/ > /ʒ/
        word.sub('ɮ', 'ʒ', description='Assibilation: /ɮ/ > /ʒ/')
    elif word.in_region(Asturias):
        # Post-vocalic /ʎ/ > /ʝ/
        word.sub(fr'(?<=[{VOWELS}])ʎ', 'ʝ', description='Post-vocalic /ʎ/ > /ʝ/')
    elif word.in_region(Leon):
        # /pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/
        word.multisub(
            patterns=['[pfk]+ʎ', 'fʎ'],
            repls=['ʧ', 'ʧ'],
            description='/pʎ, fʎ, kʎ/ > /ʎ/ > /ʧ/'
        )
        if not word.in_region(TierradeMiranda):
            # Post-vocalic /ʎ/ > /ʝ/
            word.sub(fr'(?<=[{VOWELS}])ʎ', 'ʝ', description='Post-vocalic /ʎ/ > /ʝ/')

    # Palatalization of geminate /ll, nn/ > /ʎ, ɲ/
    word.multisub(
        patterns=['ll', 'nn'],
        repls=['ʎ', 'ɲ'],
        description='Palatalization of geminate /ll, nn/ > /ʎ, ɲ/'
    )
    # Asturleonese: initial /l/ > /ʎ/
    if word.in_region(Asturias, Leon):
        word.sub('^l', 'ʎ', description='Initial /l/ > /ʎ/')

    # Nasal dissimilation: /NN/ > /NR/
    word.sub(r'([mnɲŋ])[mnɲŋ]', r'\1ɾ', description='Nasal dissimilation: /NN/ > /Nɾ/')
    # word.sub('ɡn', 'ɡɾ', description='Denasalization in clusters: Cn > Cɾ') # presumably after other consonants too

    # Methathesis of /nr/ > /rn/ in <yerno> 'SON-IN-LAW'
    if word.in_region(Castile):
        word.add_irregularity(
            etyma=["ɡˈɛnɛrʊ̃ː"],
            patterns=[r'n([rɾ])'],
            repls=[r'\1n'],
            description='Irregular metathesis of /nr/ > /rn/',
        )

    # Insertion of homorganic stop between nasal and /r/
    word.multisub(
        patterns=['m[rɾ]', 'n[rɾ]', 'ŋ[rɾ]'],
        repls=['mbɾ', 'ndɾ', 'ŋɡɾ'],
        description='Insertion of homorganic stop between nasal and /r/'
    )

    # Asturleonese: /ɔ/ > /o/ before nasals
    if word.in_region(Asturias, Leon) and not word.in_region(TierradeMiranda):
        word.sub('ɔ(?=[mnɲŋ])', 'o', description='/ɔ/ > /o/ before nasals')
    # Stressed /ɛ, ɔ/ > /i̯e, u̯e/
    word.multisub(
        patterns=['(i̯|j)?ˈɛ', '(u̯|w)?ˈɔ'],
        repls=['i̯ˈe', 'u̯ˈo'],
        description='Stressed /ɛ, ɔ/ > /i̯e, u̯o/'
    )
    if not word.in_region(TierradeMiranda):
        # then /u̯o/ > /u̯e/, but not in Mirandese
        word.sub('u̯ˈo', 'u̯ˈe', description='/u̯o/ > /u̯e/')
        # /j/ absorbed into preceding palatal consonant
        word.sub(r'([ʒʃʎʝ])(j|i̯)', r'\1', description='/j~i̯/ absorbed into preceding palatal consonant')

    # Final /m/ > /n/
    word.sub('m$', 'n', description='Final /m/ > /n/')

    if not word.in_region(Asturias, Leon):
        # /f/ > /ɸ/ in prevocalic (+ /j, w/) position in early Old Spanish
        word.sub(fr'f(?=ˈ?[{VOWELS}wj]|u̯)', 'ɸ', description='Prevocalic /f/ > /ɸ/')
        # /ɸ/ > /h/ except before /w/
        word.sub('ɸ(?!w|u̯)', 'h', description='/ɸ/ > /h/')
        # /ɸw/ > /ʍ/ or [hɸ]
        word.sub('ɸ(w|u̯)', 'ʍ', description='/ɸw/ > /ʍ/')

    # /fʎ/ > /ʎ/
    word.sub('fʎ', 'ʎ')

    # /ɲʤ/ > /nʣ/
    word.sub('[nɲ]ʤ', 'nʣ', description='/ɲʤ/ > /nʣ/')
    # /ʤ/ > /ʒ/
    word.sub('ʤ', 'ʒ')

    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=[
            "bˈɛlʲlʲãː", # BEAUTIFUL.FEM <bellam>
            "bˈɛlʲlʲʊ̃ː", # BEAUTIFUL.MASC <bellum>
            "fˈaɫsʊ̃ː", # FALSE <falsum>
            "fˈiːnɛ̃ː", # END <fīnem>
            "fˈiːnʊ̃ː", # FINE <fīnum>
            "fɫˈoːrɛ̃ː", # FLOWER <flōrem>
            "frˈuːktʊ̃ː", # FRUIT <frūctum>
            "jˈuːniʊ̃ː", # JUNE <iūnium>
            "mˈɛdiʊ̃ː", # MEDIUM <medium>
            "paɫˈatiʊ̃ː", # PALACE <palatium>
            "pɫˈaŋɡɛrɛ", # WEEP <plangere>
            "pɫˈuːmãː", # FEATHER <plūmam>
            "prˈɛtiʊ̃ː", # PRICE <pretium>
        ],
        patterns=['^j', 'ɡ(?=ˈ?[eiɛɪj])', 'kt', 'll', 'ʊ$', 'tʲ', 'ʲ', rf'([{VOWELS}][ː̯]*)d', 'ɛ'],
        repls=['ʒ', 'ʒ', 't', 'ʎ', 'o', 'ʦj', 'j', r'\1ð', 'e'],
        source=ProtoRomance,
        description='Learned borrowing from Latin into Old Spanish'
    )
    # Borrowings from Old Catalan/Occitan
    word = word.loan_from(
        etyma=[
            "ˈaŋɡɛɫʊ̃ː", # ANGEL <angelum>
        ],
        source=OldCatalan,
        patterns=['ɲʤ', 'ʤ'],
        repls=['nʒ', 'ʒ'],
        description='Borrowed from Old Catalan'
    )

    # Syncope of word-final /e/ after intervocalic coronal continuants
    # Mirandese: not after /d/
    # Leonese: verbal infinitives not affected
    syncope_exceptions = ['d$'] if word.in_region(TierradeMiranda) else []
    if word.in_region(Leon) and not word.in_region(TierradeMiranda) and word.is_pos(VERB_TAG):
        pass
    else:
        word.sub(
            '([aeɛioɔu][ʦʣθðdsznrlʎʝ]|[sz]̪)[eɛ]$',
            r'\1',
            exception=syncope_exceptions,
            description='Syncope of word-final /e/ after intervocalic coronals'
        )
    # # Final /-ono/ > /-on/ (unsure: needed for <don>)
    # word.sub('ono$', 'on', description='Final /-ono/ > /-on/', uncertain=True)

    # Degemination of /ʣ/
    word.transform(degeminate, phones=['ʣ'], description='Degemination of /ʣ/')

    # Word-final /ʣ/ devoices to /ʦ/
    word.sub('ʣ$', 'ʦ', description='Word-final /ʣ/ devoices to /ʦ/')
    # Word-final /ʎ/ > /l/
    word.sub('ʎ$', 'l', description='Word-final /ʎ/ > /l/')
    # Word-final /ʝ/ > /j/
    word.sub('ʝ$', 'j', description='Word-final /ʝ/ > /j/')

    # /jt/ > /tʲ/ > /ʧ/
    # Not in Mirandese
    if not word.in_region(TierradeMiranda):
        word.multisub(
            patterns=['(?<=[ie])jt(?!ˈ)', '(?<![ie])jt'],
            repls=['tʲ', 'tʲ'],
            description='/jt/ > /tʲ/'
        )
        word.sub('tʲ', 'ʧ', description='/tʲ/ > /ʧ/')

    # /ou̯/ > /o/
    if word.in_region(Castile, Asturias):
        word.sub('ou̯', 'o', description='/ou̯/ > /o/')
        # /ej/ > /e/ before /r/
        word.sub('ej(?=[rɾ])', 'e', description='/ej/ > /e/ before /r/')

    # /ʍ/ (from earlier /fw/) reverts to /fw/
    word.sub('ʍ', 'fu̯', description='/ʍ/ (from earlier /fw/) reverts to /fw/')

    # /rr, r/ > /r, ɾ/
    word.multisub(
        patterns=['rr', '(?<=[^n])r', 'R'], # temporarily convert double /rr/ to /R/ in order to isolate single /r/
        repls=['R', 'ɾ', 'r'],
        description='/r/ > /ɾ/ when not geminate, word-initial or post-nasal'
    )
    
    return word


def toMedievalSpanish(word: Reflex, **kwargs):
    # MEDIEVAL SPANISH
    if word.in_region(Pyrenees):
        word.set_stage("Medieval Aragonese")
    elif word.in_region(Castile):
        word.set_stage("Medieval Castilian")
    elif word.in_region(Asturias):
        word.set_stage("Medieval Asturian")
    elif word.in_region(Leon):
        word.set_stage("Medieval Leonese")
    else:
        word.set_stage('Medieval Spanish')

    # Postvocalic lenition of voiced stops
    word = IberianSecondLenition(word)

    # Betacism: merger of /v/ with /b~β/
    word.multisub(
        patterns=['(^|[mn])[vβ]', 'v'],
        repls=[r'\1b', 'β'],
        description='Betacism: merger of /v/ with /b~β/'
    )

    # /β/ elided before /l/ in pretonic syllables
    # e.g. <falar>
    if word.in_region(Leon, Asturias):
        word.sub('βl(?=ˈ)', 'l', description='/β/ elided before /l/ in pretonic syllables', uncertain=True)

    # /tm/ > /m/
    word.sub('tm', 'm')

    # Spirantization: /ʦ, ʣ/ > /s̪, z̪/
    word.multisub(
        patterns=['ʦ', 'ʣ'],
        repls=['s̪', 'z̪'],
        description='Spirantization: /ʦ, ʣ/ > /s̪, z̪/'
    )
    
    # Divergence of Mirandese
    # NB: other Leonese varieties undergo remaining changes below
    if word.in_region(TierradeMiranda):
        return word

    # Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/
    word.multisub(
        patterns=['z', 'ʒ'],
        repls=['s', 'ʃ'],
        description='Voiced sibilants devoice: /z̪, z, ʒ/ > /s̪, s, ʃ/'
    )

    # /s̪/ > /θ/
    word.sub('(s̪)+', 'θ', description='/s̪/ > /θ/')

    # /iw/ > /ju/
    word.sub(r'(ˈ)?iw', r'j\1u', description='/iw/ > /ju/')

    return word


OldSpanish = Lect(
    name = "Old Spanish",
    ancestor = ProtoIberianRomance,
    innovations = [toOldSpanish]
)

MedievalSpanish = Lect(
    name = "Medieval Spanish",
    ancestor = OldSpanish,
    innovations = [toMedievalSpanish]
)