from datasets.Romance.transforms.ItaloDalmatian.ItaloDalmatian import ProtoItaloDalmatian
from datasets.Romance.transforms.ItaloWesternRomance import Venetian
from datasets.Romance.transforms.regions import Dalmatia
from histphon.constants import (CONSONANTS, FEMININE_TAG, INFINITIVE_TAG,
                                NUMERAL_TAG, OBSTRUENTS, PLURAL_TAG, VERB_TAG,
                                VOICED_CONSONANTS, VOWELS)
from histphon.reconstruction import Lect, Reflex
from phonUtils.phonUtils.phonTransforms import (degeminate, finalDevoicing,
                                                regressiveVoicingAssimilation,
                                                unstressedVowelReduction)


def toDalmatian(word: Reflex, **kwargs) -> Reflex:
    word.set_stage("Dalmatian")

    # /ŋn/ > /ɲ/
    word.sub('ŋn', 'ɲ')
    # /ɡn/ > /ŋɡ/
    word.sub('ɡn', 'ŋɡ')

    illegal_onset = [
        rf'[{CONSONANTS}]ʎ',
        rf'([{CONSONANTS}])\1',
        'ts',
        '[kɡ]w',
        '[kɡ]n',
    ]
    word.set_property('illegal_onset', illegal_onset)

    # Loss of unstressed vowels in medial syllables
    word.multisub(
        patterns=[
            rf'(ˈ.*[{VOWELS}][^ptkbdɡfvzr]*[ptkbdɡfvszrmn])[iɪeɛoʊu](?=[ptkbdɡfvszrmn][{VOWELS}])',
            rf'([{VOWELS}][^ptkbdɡfvz]*[ptkbdɡfvszrmn])[iɪeɛoʊu](?=.*ˈ)',
            'dnt',
        ],
        repls=[
            r'\1',
            r'\1',
            'nt',
        ],
        exception=['nr', 'u̯pr'],
        description='Loss of unstressed vowels between obstruents and /r/ in medial syllables'
    )

    # Metaphony: /ɪ, ʊ/ > /i~e~ɛ, u~o~ɔ/
    # Stressed /ɪ, ʊ/ > /i, u/ when a high vowel follows
    # (up to 1 intervening consonant?)
    word.multisub(
        patterns=[fr'ˈɪ(?=[{CONSONANTS}]?ʲ?[iuɪʊjw])', fr'ˈʊ(?=[{CONSONANTS}]?ʲ?[iuɪʊjw])'],
        repls=['ˈi', 'ˈu'],
        description='Stressed /ɪ, ʊ/ > /i, u/ when a high vowel follows'
    )    
    # Stressed /ɪ, ʊ/ > /ɛ, ɔ/ when a low vowel follows
    # (up to 2 intervening consonants?)
    word.multisub(
        patterns=[fr'ˈɪ(?=[{CONSONANTS}]?ʲ?[{CONSONANTS}]?ʲ?[ɛɔa])', fr'ˈʊ(?=[{CONSONANTS}]?ʲ?[{CONSONANTS}]?ʲ?[ɛɔa])'],
        repls=['ˈɛ', 'ˈɔ'],
        description='Stressed /ɪ, ʊ/ > /ɛ, ɔ/ when a low vowel follows'
    )    
    # else: Stressed /ɪ, ʊ/ > /e, o/
    word.multisub(
        patterns=['ˈɪ', 'ˈʊ'],
        repls=['ˈe', 'ˈo'],
        description='Stressed /ɪ, ʊ/ > /e, o/'
    )    
    # Unstressed /ɪ, ʊ/ > /e, o/
    word.multisub(
        patterns=['ɪ', 'ʊ'],
        repls=['e', 'o'],
        description='Unstressed /ɪ, ʊ/ > /e, o/'
    )

    # Loss of -e on infinitives
    # NB: seems to occur earlier than other final -e loss because infinitives in -er(e) do not diphthongize to -air(e)
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        word.sub(fr'(?<=[{VOWELS}̯ː])re$', 'r', description='Loss of -e on infinitives')
    
    # Stressed monophthongs lengthen in open syllables
    word.sub_syl(
        rf'(ˈ[{VOWELS}])(?!ː|.̯)',
        r'\1ː',
        syl_type='OPEN',
        illegal_onset=word.illegal_onset,
        coda_glide_as_open=False,
        description='Stressed monophthongs lengthen in open syllables'
    )

    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')

    # /pt, kt/ > /tt/
    word.sub('[pk]t', 'tt', description='/pt, kt/ > /tt/')

    # Intervocalic /b/ lenites to /v/ (cf. favlur < FABULARE, cavul < CABALLUM);
    # also before /l, r/ where an intervening unstressed vowel has already
    # been syncopated by an earlier (pre-Dalmatian) rule, e.g. FABULARE > fablˈarɛ > favlur
    word.sub(rf"([{VOWELS}]ː?)b(?=[lr]?ˈ?[{VOWELS}])", r"\1v", description="Intervocalic /b/ > /v/")

    # /iw/ > /i/
    word.sub_syl('iw', 'i', description='/iw/ > /i/', uncertain=True)

    # Palatalized coronals /tʲ, dʲ/ > /ʦ, ʣ/
    word.multisub(
        patterns=['ttʲ', 'tʲ', 'dʲ'],
        repls=['ʦʦ', 'ʦ', 'ʣ'],
        description='Palatalized coronals /tʲ, dʲ/ > /ʦ, ʣ/'
    )
    # /zʲ/ > /z/
    word.sub('zʲ', 'z')

    # Dalmatian-internal palatalization of velars before *i,
    # independent of and later than the old Romance palatalization
    # (cf. ˈʧiŋko 'bedbug' < CIMICEM, pwarʧ 'pigs' < PORCI);
    # also triggered by the onglide of the i̯e/i̯a diphthong (munˈʧal < *munˈkjel)
    word.set_rule(
        patterns=['kk(?=ˈ?[iɪj])', 'k(?=ˈ?[iɪj])', 'ɡɡ(?=ˈ?[iɪj])', 'ɡ(?=ˈ?[iɪj])'],
        repls=['ʧʧ', 'ʧ', 'ʤʤ', 'ʤ'],
        description='Velars palatalize before *i'
    )

    # Stressed /a/ > /ai̯/ before /ʎ, ɲ/
    word.sub('ˈaː?(?=[ʎɲ])', 'ˈai̯', description='Stressed /a/ > /ai̯/ before /ʎ, ɲ/')

    # Stressed /a/ merged with /ɔ/
    word.sub("(?<![w̯])ˈa(?!.̯|[kɡ]?w|[kɡ])", "ˈɔ", description="Stressed /a/ merged with /ɔ/")

    # /kw, ɡw/ > /k, ɡ/ after nasals
    word.sub(r'(?<=[nŋ])([kɡ])w(?!ˈ)', r'\1', description='/kw, ɡw/ > /k, ɡ/ after nasals')

    # /eː/ > /ei̯/
    word.sub('eː', 'ei̯')
    # /oː/ > /ou̯/
    word.sub('oː(?![jw])', 'ou̯')
    # /v/ absorbed into preceding /u̯~w/
    word.sub('(u̯|w)v', r'\1', description='/v/ absorbed into preceding /u̯~w/')

    # Stressed /o/ > /ɔ/ before tautosyllabic /r, l/ + coronal
    word.sub_syl(
        'ˈo(?=[rl][tdszʦʣn])',
        'ˈɔ',
        syl_type='CLOSED',
        use_context=True,
        description='Stressed /o/ > /ɔ/ before tautosyllabic /r, l/ + coronal'
    )

    # Stressed /ɔ/ diphthongizes to /u̯a/ in closed syllables
    word.sub_syl(
        "(?<!.̯)ˈɔ(?!.̯)",
        "u̯ˈa",
        syl_type='CLOSED',
        illegal_onset=word.illegal_onset,
        exception=['ʎu̯'],
        description="Stressed /ɔ/ diphthongizes to /u̯a/ in closed syllables"
    )
    # /ɔ/ diphthongizes to /uo̯/ in open syllables
    word.sub_syl(
        "(?<!.̯)ˈɔː(?!.̯)",
        "ˈuo̯",
        syl_type='OPEN',
        illegal_onset=word.illegal_onset,
        description="/ɔː/ diphthongizes to /uo̯/ in open syllables",
    )
    # /ɛ(ː)/ diphthongizes to /i̯e(ː)/
    word.sub("ˈɛ(?!ŋ)", "i̯ˈe", description="/ɛ(ː)/ diphthongizes to /i̯e(ː)/")

    # -ire verbs merged with -ere verbs
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        word.sub(r'i(ː)?r(e)?$', r'e\1r\2', description='-ire verbs merged with -ere verbs')

    # Loanwords from Venetian
    word = word.loan_from(
        etyma=[
            "bɫˈaŋkʊ̃ː", # <blanc> 'WHITE'
            "fɫˈoːrɛ̃ː", # <fiaur> 'FLOWER'
            "ɡˈaɫbɪnʊ̃ː", # <zuolno> 'YELLOW'
            "iūnium", # <zugno> 'JUNE'
            "pˈaːkɛ̃ː", # <paṡ> 'PEACE'
            "pˈatrɛ̃ː", # <pare> 'FATHER'
            "pˈʊteʊ̃ː", # <puas> 'WELL'
            "rˈɔtãː", # <rauda> 'WHEEL' (unsure)
            "wɪtˈɛlʲlʲʊ̃ː", # <vedel> 'CALF'
        ],
        source=Venetian,
        description='Borrowed from Venetian',
    )


    # /uː/ diphthongizes to /oi̯/ (via /ui̯/) 
    word.sub(
        "(?<!.̯)ˈuː(?!.̯)",
        "ˈui̯",
        description="/uː/ diphthongizes to /ui̯/"
    )
    word.sub("ˈui̯", "ˈoi̯", description="/ui̯/ > /oi̯/")

    # /iː/ diphthongizes to /ai̯/
    word.sub(
        "(?<!.̯)ˈiː(?!.̯)",
        "ˈai̯",
        description="/iː/ diphthongizes to /ai̯/"
    )

    # /ei̯/ > /ai̯/
    word.sub('ei̯', 'ai̯')
    # /ou̯/ > /au̯/
    word.sub('ou̯', 'au̯')

    # /i̯e/ monophthongizes to /i/
    word.sub(
        'i̯ˈeː',
        'ˈiː',
        description='/i̯eː/ monophthongizes to /iː/'
    )

    # Stressed /e, ɛ/ > /a/ in closed syllables
    word.sub_syl(
        "ˈ[eɛ]",
        "ˈa",
        syl_type='CLOSED',
        illegal_onset=word.illegal_onset,
        description="Stressed /e, ɛ/ > /a/"
    )
    # /i, u/ > /e, o/ in closed syllables
    word.sub_syl(
        "i(?!.?̯)",
        "e",
        syl_type='CLOSED',
        illegal_onset=word.illegal_onset,
        split_affricate=True,
        description="/i/ > /e/ in closed syllables"
    )
    word.sub_syl(
        "u(?!.?̯)",
        "o",
        syl_type='CLOSED',
        illegal_onset=word.illegal_onset,
        split_affricate=True,
        description="/u/ > /o/ in closed syllables"
    )

    if not word.is_morph(PLURAL_TAG) and not (word.is_pos(NUMERAL_TAG) and word.is_morph(FEMININE_TAG)): # not in feminine plurals in -e
        # Final /e/ > /o/ when blocked from deletion by a preceding consonant cluster,
        # e.g. after muta cum liquida (obstruent + liquid); gemination doesn't count as a cluster here
        word.multisub(
            patterns=[
                rf"([^{VOWELS}̯ːnŋlrjw])(?!\1)([{CONSONANTS}])e$",
                "rne$",
            ],
            repls=[
                r"\1\2o",
                "rno",
            ],
            exception=[
                # legal final clusters
                'sko$',
            ],
            description="Final /e/ > /o/ when blocked from deletion by a preceding consonant cluster"
        )
        # Loss of final /e/
        word.sub("(?<!ˈ)e$",
                "",
                description="Loss of final /e/"
        )
    # Loss of final /o/ except where it causes illegal final clusters; gemination doesn't count as a cluster here
    word.sub("(?<!ˈ)o$", "",
             exception=[rf"[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}]$",
                        rf"([^{VOWELS}ː̯mnŋlrjw])(?!\1)[{CONSONANTS}]$",
                        "[mrl]n$",
                        ],
             description="Loss of final /o/")

    # /uo̯/ monophthongizes to /uː/ in open syllables, except where /a/ follows in next syllable
    word.sub_syl(
        f'ˈuo̯(?![{CONSONANTS}]*a)',
        'ˈuː',
        syl_type='OPEN',
        illegal_onset=word.illegal_onset,
        split_affricate=True,
        use_context=True,
        description='/uo̯/ monophthongizes to /uː/ in open syllables',
    )
    # /uo̯/ monophthongizes to /uː/ before tautosyllabic /f, v/
    word.sub_syl('uo̯(?=[fvw])', 'uː', description='/uo̯/ monophthongizes to /uː/ before tautosyllabic /f, v/')
    
    # Remaining vowel length distinctions lost
    word.sub('ː', '', description='Remaining vowel length distinctions lost')
    
    # /rj/ > /r/
    word.sub('r(i̯|j)', 'r', description='/rj/ > /r/')
    
    # /j/ epenthesis before stressed initial vowels
    word.sub(
        rf'^(?=ˈ[{VOWELS}]|u̯ˈ)',
        'j',
        exception=[rf'jˈ[a](j|i̯)'],
        description='/j/ epenthesis before stressed initial vowels'
    )

    # Unstressed /aw/ > /o/ or /u/
    word.sub('(?<!ˈ)a(w|u̯)', 'o', description='Unstressed /au̯/ > /o/', uncertain=True)

    # /ʎ/ merged with /l/ except intervocalically or when geminate
    word.sub(r"(?<!ʎ)ʎ(?!ʎ)", "l", exception=[rf"[{VOWELS}̯]lˈ?[{VOWELS}]"], description="/ʎ/ merged with /l/ except intervocalically or geminate")
    
    # /ɲ/ depalatalizes in syllable coda
    word.sub_syl(fr'(?<=[{VOWELS}ː̯])ɲ', 'n', syl_type='CLOSED', description='/ɲ/ depalatalizes in syllable coda')
    
    # /kt/ > /pt/
    word.sub('kt', 'pt')
    # /ks/ > /ps/
    word.sub('ks', 'ps')
    
    # Degemination of consonants
    word.transform(degeminate, phones=list(CONSONANTS), description='Degemination of consonants')

    # Regressive voicing assimilation in consonant clusters
    # (cf. dotco < DUODECIM, with /d/ > [t] before /k/)
    word.transform(regressiveVoicingAssimilation, to_voiced=False, description='Regressive devoicing in consonant clusters')

    # /n/ > /ŋ/ word finally
    word.sub('n$', 'ŋ', description='/n/ > /ŋ/ word finally')
    
    # Final obstruent devoicing (?)
    voiced_obstruents = set(VOICED_CONSONANTS).intersection(OBSTRUENTS)
    word.transform(finalDevoicing, phones=voiced_obstruents, description='Final obstruent devoicing')
    
    # Metathesis (Croatian influence?): /kt/ > /tk/
    word.sub('kt', 'tk', description='Metathesis: /kt/ > /tk/')

    return word


Dalmatian = Lect(
    name = "Dalmatian",
    ancestor = ProtoItaloDalmatian,
    innovations = [toDalmatian],
    regions = [Dalmatia]
)
