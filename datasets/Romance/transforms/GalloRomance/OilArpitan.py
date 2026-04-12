from datasets.Romance.transforms.EarlyRomance import Latin
from datasets.Romance.transforms.GalloRomance.GalloRomance import (
    GalloRhaetian, GalloRoman)
from datasets.Romance.transforms.GalloRomance.OccitanoRomance import OldOccitan
from datasets.Romance.transforms.regions import (Caribbean, Francia, Paris,
                                                 Quebec, Savoy, Wallonia)
from histphon.constants import (ADJECTIVE_TAG, AFFRICATES, CONSONANTS,
                                FEMININE_TAG, INFINITIVE_TAG, OBSTRUENTS,
                                PLURAL_TAG, PRONOUN_TAG, VERB_TAG, VOWELS)
from histphon.reconstruction import Dialect, Lect, Reflex
from phonUtils.phonUtils.phonTransforms import (degeminate, finalDevoicing,
                                                shiftStress)


def LatinLearnedBorrowing(word: Reflex, etyma: list) -> Reflex:
    # Learned borrowings from Latin
    word = word.loan_from(
        etyma=etyma,
        patterns=[
            # Palatalization
            'k(?=ˈ?i)',
            'dɛrɛ$',
            # Deletion of intertonic vowels
            rf'(ˈ[{VOWELS}].*)[{VOWELS}](?!̯)(?=.*[{VOWELS}])',
            rf'([{VOWELS}].*)[{VOWELS}](?!̯)(?=.*ˈ[{VOWELS}])',
            # Deletion of final -e, -o
            fr'([{VOWELS}]̃?ː?[{CONSONANTS}]?)[ɛʊ]̃?ː?$',
            '[ɛʊ]̃?ː?$',
            #'au̯',
            'ɫ|lʲ',
            'ʊ',
        ],
        repls=[
            's̪',
            'r',
            r'\1',
            r'\1',
            r'\1',
            'ə',
            #'ɔ',
            'l',
            'o',
        ],
        source=Latin,
        description='Learned borrowing from Latin'
    )
    return word


def OilArpitan(word: Reflex, **kwargs):
    word.set_stage('Oïl-Arpitan')

    # Certain personal pronouns lose stress/become unstressed
    if PRONOUN_TAG in word.pos:
        word.multisub(
            patterns=[
                r'^ʤˈ' # <je>
                ],
            repls=['ʤ'],
            description='Certain personal pronouns lose stress'
        )
    
    # Feminine plural <-as> > <-es>
    if word.is_morph(FEMININE_TAG) and word.is_morph(PLURAL_TAG):
        word.sub('as$', 'es', description='Feminine plural <-as> > <-es>')

    # Palatal consonant causes following stressed /e/ in open syllable to raise to /i/
    word.sub_syl(r'([ʣʦʤʧʒʃɲʎ]|.ʲ)ˈ[eɛ]', r'\1ˈi', syl_type='OPEN', description='/e/ raises to /i/ in open syllables after palatal consonant')

    # lenition of final postvocalic coronal stops
    # /t, c/ > /θ, x, ç/ word finally
    word.multisub(
        patterns=[r'([ieɛy]ː?)c$', 'c$', r'([aeɛioɔuyw]ː?)t$'], # [aoɔuw]c$
        repls=[r'\1ç', 'x', r'\1θ'],
        description='Lenition of final postvocalic coronal stops: /t, c/ > /θ, x, ç/'
    )

    # Second lenition: intervocalic /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/
    word.multisub(
        patterns=[
            # /ð/ > ∅ between vowels, or between a vowel and a glide or liquid
            fr'(?<=[{VOWELS}wː])ð(?=ˈ?[{VOWELS}jwrl])',

            # /ð/ > /j/ following obstruents, and followed by a vowel
            fr'(?<=[^lrnmŋɲjw])ð(?=ˈ?[{VOWELS}])',

            # /ɡ/ > /ɣ/ intervocalically (+ liquids/glides), except before stressed back vowels
            fr'(?<=[{VOWELS}jwrlː])ɡ(?!w?ˈ[aoɔu])',

            # /d/ > /ð/ intervocalically
            fr'(?<=[{VOWELS}wrː])d(?=ˈ?[{VOWELS}jwrl])',

            # /b/ > /β/ intervocalically, except before stressed back vowels
            # '(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])',
        ],
        repls=['', 'j', 'ɣ', 'ð'], # 'β'],
        exception=[r'[rl][jɣðβ][rl]'],
        description='Gallo-Romance second lenition: /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/'
    )


    # /ɔ/ raised to /o/ before /β/
    word.sub('ɔ(?=[βv])', 'o', description='/ɔ/ raised to /o/ before /β~v/')

    # /β/ > /w/ in syllable coda
    word.sub_syl(
        rf'([{VOWELS}].*)β(?![jr])',
        r'\1w',
        syl_type='CLOSED',
        illegal_onset=[r'[βðɣ][rl]'],
        #use_context=True,
        description='/β/ > /w/ in syllable coda'
    )

    # /c, ɟ/ > /j/ when preceded by a consonant
    # /c/ > /k/ word finally
    # /c, ɟ/ > /ʧ, ʤ/ elsewhere
    # word.sub('(?<=[^aeɛəioɔu])[cɟ]', 'j', description='/c, ɟ/ > /j/ when preceded by a consonant')
    word.multisub(
        patterns=['cc$', 'c$'],
        repls=['kk', 'k'],
        description='/c/ > /k/ word finally'
    )
    word.sub('(w|u̯)[cɟ]', r'\1j', description='Palatal lenition /c, ɟ/ > /j/ after /w~u̯/')
    word.multisub(
        patterns=['c', 'ɟ'],
        repls=['ʧ', 'ʤ'],
        description='Palatal spirantization: /c, ɟ/ > /ʧ, ʤ/'
    )

    # /au̯, aw/ > /ɔ/ (later lengthened before /v, z/)
    word.sub('a(u̯|w)', 'ɔ', description='/au̯, aw/ > /ɔ/')


    # Learned borrowings from Latin
    word = LatinLearnedBorrowing(
        word,
        etyma=[
            "au̯tˈʊmnʊ̃ː", # AUTUMN <autumnum>
            "ɔdˈoːrɛ̃ː", # ODOR <odōrem>
        ]
    )

    # /w/ > /v/ in syllable coda
    word.sub_syl(
        rf'([{VOWELS}].*)w(?![{OBSTRUENTS}])',
        r'\1v',
        syl_type='CLOSED',
        coda_glide_as_open=False,
        use_context=True,
        description='/w/ > /v/ in syllable coda'
    )

    # Palatalization spreading
    # /jC/ > /jCʲ/
    word.sub(fr'j([ptkbdɡfvθðsvzrm])(?=$|[^{CONSONANTS}])', r'j\1ʲ', description='Palatalization spreading: /jC/ > /jCʲ/')

    # Word medial palatalized labials become affricates
    # /pʲ, fʲ/ > /ʧ/
    # /bʲ, vʲ/ > /ʤ/
    # /mʲ/ > /nʤ/
    word.multisub(
        patterns=['(?<=.)[pf][jʲ](?=.+)', '(?<=.)[bv][jʲ](?=.+)', '(?<=.)m[jʲ](?=.+)', 'mʤ'],
        repls=['ʧ', 'ʤ', 'nʤ', 'nʤ'],
        description='Word medial palatalized labials become affricates: /pʲ~fʲ, bʲ~vʲ, mʲ/ > /ʧ, ʤ, nʤ/'
    )

    # Palatalization spreading: /VCʲ/ > /VjCʲ/
    # /j/ ejected onto end of preceding Gallo-Roman open syllable (marked by long vowel)
    word.sub(r'(ˈ?[aeɛoɔu]ː)(?=.ʲ)', r'\1j', description='Palatalization spreading: /VCʲ/ > /VjCʲ/')

    # Single (but not double) /ʦʲ, ʣʲ/ always (not only after long vowels) eject a preceding /j/ (unless preceded by a palatal)
    word.sub(r'([aeɛəioɔu]ː?)(s?[ʦʣ])ʲ(?!\2)', r'\1j\2ʲ', exception=[r'[jʎɲʧʤ]ˈ?[aeɛəioɔu]ː?j[ʦʣ]'], description='Palatalization spreading: /ʦʲ, ʣʲ/ eject /j/ onto preceding syllable')

    # /ʧr, ʦr, ʤr/ > /tr, dr/ (e.g. plaindre, naître, connaître, tordre, vaincre)
    word.multisub(
        patterns=['ʧr', 'ʦʲ?r', 'ʤr',],
        repls=['tr', 'tr', 'dr'],
        description='/ʧr, ʦr, ʤr/ > /tr, dr/'
    )

    # /ts, dz/ coalesce to /ʦ, ʣ/
    word.sub('d+z', 'ʣ', description='/dz/ coalesces to /ʣ/')
    word.sub('t+s', 'ʦ', description='/ts/ coalesces to /ʦ/')

    # Metathesis of /j/ and /a/ before /rʲ/: /ajrʲ/ > /jarʲ/
    word.sub(r'(ˈ)?a(ː)?jrʲ', r'j\1a\2rʲ', description='Metathesis of /aj/ before /rʲ/: /ajrʲ/ > /jarʲ/')

    # Lenition of velar fricative /ɣ/ > /j/ intervocalically after non-back vowels
    word.multisub(
        patterns=[r'([aeɛəiy]ː?)ɣ(?=[rwl][ˈaeɛəiy])', r'([aeɛəiy]ː?)ɣ(?=ˈ?[aeɛəiy])'],
        repls=[r'\1j', r'\1j'],
        description='Lenition of velar fricative /ɣ/ > /j/ or even elision intervocalically after non-back vowels'
    )

    # Second unstressed vowel loss: loss of intertonic (unstressed and in an interior syllable) vowels
    word.sub(
        r'([aeɛəioɔu].*[^ˈ])([aeɛəioɔu])([^̯].*[aeɛəioɔu])',
        r'\1\3',
        exception=[r'[^ˈaeɛioɔu̯ːwj]{4,}', 'wj', 'sð'],
        description='Second intertonic vowel loss'
    )
    # /jr/ > /r/
    word.sub_syl('jr', 'r', description='/jr/ > /r/')

    # Bartsch's law: /aː/ > /jaɛ̯/ > /je/ when preceded by palatal consonant
    word.sub('(.ʲ|[ʧʤʣʦ])ˈaː', r'\1jˈe', description="Bartsch's law: /aː/ > /jaː/ > /jaɛ̯/ > /je/ when preceded by palatal consonant")

    # /u/ > /uj/ before /nC/
    word.sub(rf'ˈu(?=n[{CONSONANTS}])', 'ˈuj', description='/u/ > /uj/ before /nC/')

    # Medial /βj/ > /j/
    word.sub('(?<!^)βj', 'j', description='Medial /βj/ > /j/')

    # /β/ > /v/
    word.sub('β', 'v', description='/β/ > /v/')
    
    # /tm/ > /m/
    word.sub('tm', 'm')

    return word

def OilArpitan2FrancoProvencal(word: Reflex, **kwargs):
    word.set_stage('Franco-Provençal')

    # Postvocalic /ɣ/ > /j/
    word.sub(rf'([{VOWELS}][ː̯]?)ɣ', r'\1j', description='Postvocalic /ɣ/ > /j/')

    # Postvocalic /x/ > /w/
    word.sub(rf'([{VOWELS}][ː̯]?)x', r'\1w', description='Postvocalic /x/ > /w/')

    # Loss of velar fricatives
    word.multisub(
        patterns=['ç'],
        repls=[''],
        description='Loss of velar fricatives'
    )
    
    # /l/ palatalizes to /ʎ/ in coda following /i/
    word.sub_syl(r'(iː?)l(?!l)', r'\1ʎ', description='/l/ palatalizes to /ʎ/ in coda following /i/')

    # Shortening of vowels which had been lengthened in stressed open syllables
    word.sub(
        'ː',
        '',
        exception=[
            '[^iu]r', # except non-high vowels before /r/
            '(?<!j)ˈe(?!ː)', # except /eː/
            rf'a([{CONSONANTS}])([{CONSONANTS}]|$)', # /aː/ in closed syllables
            rf'a([{AFFRICATES}])', # /aː/ in closed syllables (NB: affricates span syllable boundary)
        ], 
        description='Loss of Gallo-Romance vowel length'
    )

    # Loss of /θ/
    word.sub('θʲ?', '', description='Loss of /θ/')

    # Fortition of intervocalic /j/ > /ʤ/
    # Possibly only after close and mid-close vowels
    word.sub(rf'([o]ː?)j(?=ˈ?[{VOWELS}])', r'\1ʤ', description='Fortition of intervocalic /j/ > /ʤ/', uncertain=True)

    # Triphthong simplification: /jej/ > /je/
    word.sub('jˈej', 'jˈe', description='Triphthong simplification: /jej/ > /je/')
    # /ij/ > /ej/
    word.sub_syl('ij', 'ej', description='/ij/ > /ej/')
    # /ej/ > /eː/
    word.sub_syl('eː?j', 'eː', description='/ej/ > /eː/')
    # /aj/ > /ɛː/
    word.sub_syl('aː?j', 'ɛː', description='/aj/ > /ɛː/')
    # /iw/ > /i/
    word.sub('iw', 'i')

    # Loss of coda nasals after /r/
    word.sub_syl('r[nm]', 'r', syl_type='CLOSED', description='Loss of coda nasals after /r/')

    # /ɔ/ tenses to /o/ before /ss, ʦ/
    # e.g. <grôs>, plural <-os>
    word.sub('ɔ(?=ss|ʦ)', 'o', description='/ɔ/ tenses to /o/ before /ss/')
    # /a/ lengthens to /ɑː/ before /s/
    word.sub('a(?=s)', 'ɑː', description='/a/ lengthens to /ɑː/ before /s/')
    
    # /oː/ diphthongizes to /ou̯/ before /r/
    word.sub_syl(r'(?<![wˈ])(ˈ?)oː(?=r)', r'\1ou̯', description='/oː/ diphthongizes to /ou̯/ before /r/')

    # Stressed /ɔ/ lengthened to /ɔː/ before /v, z, l, rC/
    word.sub(fr'(?<=ˈ)ɔ(?=[vz]|[rl](?=[{CONSONANTS}]))', 'ɔː', description='/ɔ/ lengthened before /v, z, lC, rC/')
    # Stressed /o/ lengthened to /oː/ before /rC/
    word.sub(fr'(?<=ˈ)o(?=r(?=[{CONSONANTS}]))', 'oː', description='Stressed /o/ lengthened to /oː/ before /rC/')

    # Loss of /s, z/ before another consonant (passing first through /h/), lengthens preceding vowel
    # /s, z/ > /h/ > /ː/
    word.sub(fr'([{VOWELS}̯]ː?[jr]?)[sz](?=[^ˈʲaɑeɛəioɔuys])', r'\1h', description='Pre-consonantal /s, z/ debuccalize to /h/')
    word.sub(fr'([{VOWELS}])ː?([{VOWELS}]̯|[jr])?h(?=[^ˈʲaɑeɛəioɔuy])', r'\1ː\2', description='Loss of pre-consonantal /h/, lengthens preceding vowel')

    # Vowel nasalization before nasal consonants
    word.sub(rf'([{VOWELS}])(ː?)(?=j?[mnɲŋ])', r'\1̃\2', description='Vowel nasalization before nasal consonants')

    # Unstressed /a/ raises to /e/ when preceded by palatal
    word.sub('([ʃʒʎɲjʧʤʦʣʲ])a(?![ː̃])', r'\1e', description='Unstressed /a/ raises to /e/ when preceded by palatal')

    # Loss of remaining palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    # Reversal of /eː/ and /ɛː/
    word.multisub(
        patterns=[
            '(?<!j)(ˈ?)e(̃?)ː',
            '(ˈ?)ɛ(̃?)ː(?!r)',
            '(ˈ?)ə(̃?)ː',
        ],
        repls=[
            r'\1ə\2ː',
            r'\1e\2ː',
            r'\1ɛ\2ː',
        ],
        description='Reversal of /eː/ and /ɛː/'
    )

    # /ũ/ > /õ/
    word.sub('ũ', 'õ')
    # /jẽ/ > /ĩ/ after palatals
    word.sub(r'(?<=[ʧʤʣʦ])j(ˈ?)ẽ', r'\1ĩ', description='/jẽ/ > /ĩ/ after palatals')

    # Short /u/ > /y/
    # Blocked by following palatal consonant, except /j/
    word.sub('u(?![ː̯̃ʎɲ])', 'y', description='Short /u/ > /y/')

    # Final post-tonic /o/ > /u/
    # Depending on dialect: [o], [u], [ɔ], [ə]
    # word.sub(r'(ˈ.+)o$', r'\1u', description='Final post-tonic /o/ > /u/')

    # Short /e/ > /ɛ/ in closed syllables
    word.multisub(
        patterns=['(?<![jɥ])ˈe(?!ː)', '(?<![jɥˈ])e(?!ː|s)'],
        repls=['ˈɛ', 'ɛ'],
        syl_type='CLOSED',
        # /ʧ/ splits across syllable boundary
        split_affricate=True,
        illegal_onset=['tʃ', rf'[{CONSONANTS}][rw]'],
        description='Short /e/ > /ɛ/ in closed syllables'
    )

    # /ɡw/ > /ɡ/ before stressed vowels
    # /ɡw/ > /w/ before unstressed vowels
    word.sub('ɡw(?=ˈ)', 'ɡ', description='/ɡw/ > /ɡ/ before stressed vowels')
    word.sub('ɡw', 'w', description='/ɡw/ > /w/ before unstressed vowels')
    
    # Palatalization spreading: /ɲ, ʎ/ eject /j/ onto end of preceding (tautosyllabic) vowel
    # exception: not /a/
    word.sub_syl(rf'([eɛoɔu]̃?ː?)([ɲʎ])(?!ʤ)', r'\1j\2', use_context=True, description='Palatalization spreading: /ɲ, ʎ/ eject /j/ onto end of preceding vowel')
    # Short /o/ > /ɔ/ (except preceding tautosyllabic /ss/, /ʦ/ or word-finally)
    word.sub_syl(rf'(?<![wˈ])(ˈ?)o(?!ː|u̯|ss|ʦ|$)', r'\1ɔ', use_context=True, description='Short /o/ > /ɔ/')
    # /wow/ > /wew/ > /ɥew/
    word.sub(r'w(ˈ?)ow', r'ɥ\1ew', description='/wow/ > /wew/ > /ɥew/')
    # /ɥew/ > /ɥe/ > /ɥɛ/
    word.sub(r'ɥ(ˈ?)ew', r'ɥ\1ɛ', description='/ɥew/ > /ɥe/ > /ɥɛ/')
    # /woj/ > /uj/
    # NB: some words have /woj/ > /we~wɛ/ instead, no clear rule
    word.sub(r'w(ˈ?)o(̃?)j', r'\1u\2j', description='/woj/ > /uj/')
    # /wo/ > /o/
    word.sub(r'w(ˈ?o)', r'\1', description='/wo/ > /o/')
    # /ɔj/ > /wɛ/ (blocked if followed by /ʎ/, e.g. <genoly>)
    word.sub(r'(ˈ?)ɔ(̃?)j(?!ʎ)', r'w\1ɛ\2', description='/ɔj/ > /wɛ/')
    # /uj/ > /ɥe/
    word.sub(r'(ˈ?)uj', r'ɥ\1e', description='/uj/ > /ɥe/')
    # /yj/ > /ɥi/
    word.sub(r'(ˈ?)yj', r'ɥ\1i', description='/yj/ > /ɥi/')
    # /u/ diphthongizes to /wɛ/ followed by palatal consonant
    word.sub(r'(ˈ?)u(?=[ʎɲ])', r'w\1ɛ', description='/u/ diphthongizes to /wɛ/ followed by palatal consonant')

    # De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʤ', 's', 'z', 'ʃ', 'ʒ', 'f', 'v', 'm', 'n', 'ɲ', 'l', 'r'], description='De-geminate consonants')

    # /ĩ/ > /ẽ/ in open syllables
    word.sub_syl('ĩ', 'ẽ', syl_type='OPEN', description='/ĩ/ > /ẽ/ in open syllables')
    # Denasalization of nasal vowels in open syllables
    word.sub_syl(
        '̃',
        '',
        syl_type='OPEN',
        illegal_onset=[rf'[{CONSONANTS}][rw]'],
        description='Denasalization of nasal vowels in open syllables'
    )
    # Loss of nasal consonants (except /ɲ/) after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub(r'(̃ː?)[nmŋ]', r'\1', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    # Lengthened nasal vowels shorten in (newly) open syllables
    word.sub_syl(fr'([{VOWELS}]̃)ː', r'\1', syl_type='OPEN', description='Lengthened nasal vowels shorten in open syllables')
    # /ã/ > /ɑ̃/
    word.sub('ã', 'ɑ̃')
    # /ẽ/ > /ɛ̃/
    word.sub('ẽ', 'ɛ̃')
    # /õ/ > /ɔ̃/
    word.sub('õ', 'ɔ̃')
    
    # Loss of coda /ɲ/
    word.sub_syl(rf'([{VOWELS}].*)ɲ', r'\1', description='Loss of coda /ɲ/')

    # Intervocalic /ð/ > /j/ after front vowels
    word.sub(rf'([aeɛiy]̃?ː?)ð(?=ˈ?[{VOWELS}])', r'\1j', description='Intervocalic /ð/ > /j/ after front vowels')
    # Postvocalic /ð/ elided with compensatory legnthening of preceding stressed vowel
    word.sub(rf'(ˈ[{VOWELS}])ː?ð', r'\1ː', description='Postvocalic /ð/ elided with compensatory legnthening of preceding stressed vowel')
    # Postvocalic /ð/ elided
    word.sub(rf'([{VOWELS}]ː?)ð', r'\1', description='Postvocalic /ð/ elided')

    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː', description='/ɔː/ > /oː/')
    # /oː/ > /uː/ (not before /r, l/)
    word.sub('oː(?![rl])', 'uː', description='/oː/ > /uː/')
    # Long /uː, iː/ shorten
    word.sub(r'([ui])ː', r'\1', description='Long /uː, iː/ shorten')

    # /t/ epenthesis between /l/ and /s/
    word.sub('(?<=[l])s', 'ʦ', description='/t/ epenthesis between /l/ and /s/')

    # /l/ > /w/ in coda before another consonant
    word.sub_syl(rf'([{VOWELS}].*)l(?=[{CONSONANTS}])', r'\1w', use_context=True, description='/l/ > /w/ in coda before another consonant')

    # /a/ lengthens before tautosyllabic /l, r/
    word.sub_syl('a(?=[lr])', 'aː', description='/a/ lengthens before tautosyllabic /l, r/')

    # /ʎ/ > /j/ in coda
    word.sub_syl(rf'([{VOWELS}].*?)j?ʎ', r'\1j', description='/ʎ/ > /j/ in coda')

    # Reversal of stressed /e, ɛ/ before tautosyllabic /r, l/
    # unless part of diphthong /je/
    # NB: maybe not in adjectives, due to paradigm leveling, e.g. <bèl, <bèla>
    if not word.is_pos(ADJECTIVE_TAG, VERB_TAG):
        word.multisub(
            patterns=[
                r'ˈe(?=[rl])',  # TODO <miél>
                r'ˈɛ(?=[l])', # /ɛ/ > /e/ only before /l/, not /r/
                r'ˈə(?=[rl])',
            ],
            syl_type='CLOSED',
            repls=['ˈə', 'ˈe', 'ˈɛ'],
            description='Reversal of stressed /e, ɛ/ before tautosyllabic /r, l/'
        )

    # /ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ|dz', 'ʧ', 'ʤ'],
        repls=['s̪', 'z̪', 'ʃ', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/'
    )
    # /s̪/ > /θ/
    # dialectal variations: /s, θ, f/
    word.sub('s̪', 'θ', description='/s̪/ > /θ/')
    # /z̪/ merged with /z/
    word.sub('z̪', 'z', description='/z̪/ merged with /z/')

    # /ou̯/ > /ɔ/
    # NB: in some dialects > /œ/ instead
    word.sub('[ɔo](u̯|w)', 'ɔ', description='/ou̯/ > /ɔ/', uncertain=True)
    # /oːu̯/ > /oː/
    word.sub('oː(u̯|w)', 'oː', description='/oːu̯/ > /oː/', uncertain=True)
    # /aj/ > /ɛj/
    word.sub('aj', 'ɛj')
    # /ɛː/ shortens before palatals
    word.sub('ɛː(?=[jʎɲ])', 'ɛ', description='/ɛː/ shortens before palatals', uncertain=True)

    # /aː/ > /ɑː/
    word.sub('aː', 'ɑː')

    # /aw/ > /ɔː/
    word.sub('aw', 'ɔː', description='/aw/ > /ɔː/')
    # /ɔː/ > /oː/
    word.sub('ɔː', 'oː', description='/ɔː/ > /ɔː/')

    # Hiatus resolution
    word.multisub(
        patterns=[
            r'([eə])j(ˈ[ɛe]ː?)',
            r'(ˈ[ɔo])a',
            r'([ɔo])(ˈ[ɛe])',
            r'ija',
        ],
        repls=[
            r'\2',
            r'\1va',
            r'\1v\2',
            'ia',
        ],
        description='Hiatus resolution'
    )

    # Verbal infinitives in /-vre/ > /-re/ (cf. French)
    if word.is_pos(VERB_TAG):
        word.sub('vre$', 're', description='Verbal infinitives in /-vre/ > /-re/')

    # Unstressed /e/ > /ə/
    word.sub('(?<!ˈ)e(?!ː)', 'ə', description='Unstressed /e/ > /ə/')

    # /ə/ raises to /i/ adjacent to palatal
    word.sub('([ʃʒʎɲj])ə', r'\1i', description='Unstressed /ə/ raises to /i/ when preceded by palatal')

    # Intervocalic /r/ > /ʒ/ > /ð/
    word.sub(rf'([{VOWELS}]ː?)[rʁ]+(?=ˈ?[{VOWELS}j])', r'\1ʒ', description='Intervocalic /r/ assibilates to /ʒ/')
    # /ʒ/ > /ð/
    word.sub('ʒ', 'ð')

    # /r/ > /ʁ/
    word.sub('r', 'ʁ', description='/r/ > /ʁ/')

    # Unstressed long vowels are shortened, except /ɑː/
    word.sub(rf'(?<!ˈ)([{VOWELS}])ː', r'\1', exception=['ɑ(?!ː)'], description='Unstressed long vowels are shortened')

    # Loss of many final consonants
    # /f/ seems to be retained
    word.multisub(
        patterns=['[pbtdkɡszθ]?s?$', r'([rʁ])[mnpbtdkɡsz]s?$'],
        repls=['', r'\1'],
        description='Loss of many final consonants'
    )
    # Verbal infinitives lose final /r/
    if word.is_pos(VERB_TAG):
        word.sub(rf'([{VOWELS}]ː?)[rʁ]$', r'\1', description='Verbal infinitives lose final /r/')
    
    return word


def Oil2EarlyOldFrench(word: Reflex, **kwargs):
    word.set_stage('Early Old French')

    # /rsC/ > /sC/
    word.sub(f'rs(?=[{CONSONANTS}])', 's', description='/rsC/ > /sC/')

    # /ɛj, je/ raised and simplified to /i, iː/ before palatals (unsure - also /je/ ?)
    word.multisub(
        patterns=[r'ɛ(ː?)j(?=[ʦʣʧʤ]|.ʲ)', r'j(ˈ)?e(ː)?(?=[ʦʣʧʤ]|.ʲ)'],
        repls=[r'i\1', r'\1i\2'],
        description='/ɛj, je/ raised and simplified to /i/ before palatals',
        uncertain=True
    )

    # /j/ inserted between /i/ and /a/ in hiatus
    word.sub(r'i(ː)?(ˈ)?a', r'i\1j\2a', description='/j/ inserted between /i/ and /a/ in hiatus', uncertain=True)

    # /v/ also weakens to /j/ before another obstruent
    word.sub('v(?=[pbtdkɡfvszʃʒh])', 'j', description='/v/ weakens to /j/ before another obstruent', uncertain=True)

    # Diphthongization of /eː, oː, aː/ > /ei̯, ou̯, aɛ̯/ (not followed by glide, palatal, nasal, or (seemingly) /r/ + consonant)
    word.multisub(
        patterns=[
            rf'(?<!j)ˈeː(?![jwʤʧʣʦʎɲnmŋ]|r[{CONSONANTS}])',
            rf'(?<!w)ˈoː(?![jwʤʧʣʦʎɲnmŋ]|r[{CONSONANTS}])',
            rf'(?<!w)ˈaː(?![jwʤʧʣʦʎɲnmŋ]|r[{CONSONANTS}])',
        ],
        repls=['ˈei̯', 'ˈou̯', 'ˈaɛ̯'],
        description='Diphthongization of /eː, oː, aː/ > /ei̯, ou̯, aɛ̯/'
    )
    # /aɛ̯/ > /ɛ/
    word.sub('aɛ̯', 'e', description='/aɛ̯/ > /e/')

    # /jʦʲ, jʣʲ/ > /js, jz/
    word.multisub(
        patterns=[r'(j|i̯)ʦʲ', r'(j|i̯)ʣʲ'],
        repls=[r'\1s', r'\1z'],
        description='/jʦʲ, jʣʲ/ > /js, jz/'
    )
    if word.in_region(Wallonia):
        # /js, jz/ > /jʃ, jʒ/
        word.multisub(
            patterns=[r'(j|i̯)s', r'(j|i̯)z'],
            repls=[r'\1ʃ', r'\1ʒ'],
            description='/js, jz/ > /jʃ, jʒ/'
        )

    # Intervocalic /s/ > /z/
    word.sub(fr'([{VOWELS}][ː̯̃]*[jw]*)s(?=[ˈ?{VOWELS}])', r'\1z', description='Intervocalic /s/ > /z/')

    # Other patalized consonants lose palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    # Shortening of vowels which had been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of Gallo-Romance vowel length')

    # /ɔ/ lengthened to /ɔː/ before /v, z/ (or all voiced fricatives?)
    word.sub('ɔ(?=[vðzʒɣ])', 'ɔː', description='/ɔ/ lengthened before voiced fricatives')

    # /a/ > /ɑ/ before /s/ in tonic and pretonic syllables
    word.multisub(
        patterns=['ˈas', 'as(?=.*ˈ)'],
        repls=['ˈɑs', 'ɑs'],
        syl_type='CLOSED',
        illegal_onset=['st'],
        use_context=True,
        description='/a/ > /ɑ/ before tautosyllabic /s/'
    )

    # Loss of unstressed post-tonic /o/ (usually from Latin accusative plural /osː/) (unsure of timing/placement)
    word.sub(r'(ˈ.+)o', r'\1', description='Loss of unstressed post-tonic /o/')

    # /ɲs, ʎs, ls/ > /ɲts, ʎts, lts/ # e.g. yeux
    word.sub('(?<=[ɲʎl])s', 'ʦ', description='/t/ epenthesis between /ɲ, ʎ, l/ and /s/')

    # /a, e/ > /aj, ej/ before single nasals, unless preceded by palatal or glide
    word.sub(r'(?<![jʎɲʃʒʧʤʣʦw])ˈ([ae)])(?=[mn][^mn]?.*$)', r'ˈ\1j', exception=[r'j[mn][mn]'], description='/a, e/ > /aj, ej/ before single nasals, unless preceded by palatal or glide')

    # /ɲ, ʎ/ depalatalize to /(j)n, l/ in syllable coda
    word.multisub(
        patterns=[r'(^.*jˈ?[aeɛəioɔu].*)ɲ(.*)$', r'(^.*[aeɛəioɔu].*)ɲ(.*)$', r'(^.*[aeɛəioɔu].*)ʎ(.+)$'],
        repls=[r'\1n\2', r'\1jn\2', r'\1l\2'],
        syl_type='CLOSED',
        description='/ɲ, ʎ/ depalatalize to /(j)n, l/ in syllable coda'
    )

    # Vowel nasalization
    word.multisub(
        patterns=[
            # /a(G), e(G), o(G)/ > /ã(G), ẽ(G), õ(G)/ before any nasal
            'a(?=[jw]?[mnɲŋ])',
            'e(?=[jw]?[mnɲŋ])',
            'ɛ(?=[mnɲŋ])',
            'o(?=[jw]?[mnɲŋ])',
            'ɔ(?=[mnɲŋ])',

            # /i, u(G), y/ > /ĩ, ũ(G), ỹ/
            'i(?=[mnɲŋ])',
            'u(?=[jw]?[mnɲŋ])',
            'y(?=[jw]?[mnɲŋ])'],
        repls=['ã', 'ẽ', 'ẽ', 'õ', 'õ', 'ĩ', 'ũ', 'ỹ'],
        description='Vowel nasalization'
    )

    # Loss of /s, z/ before another consonant (passing first through /h/), lengthens preceding vowel
    # /s, z/ > /h/ > /ː/
    if not word.in_region(Wallonia):
        word.sub(fr'([{VOWELS}̯]ː?j?)[sz](?=[^ˈaɑeɛəioɔuys])', r'\1h', description='Pre-consonantal /s, z/ debuccalize to /h/')
        word.sub(fr'([{VOWELS}])ː?([{VOWELS}]̯|j)?h(?=[^ˈaɑeɛəioɔuy])', r'\1ː\2', description='Loss of pre-consonantal /h/, lengthens preceding vowel')

    # Simplify triphthongs (middle vowel deleted, first glide vocalizes)
    word.sub('(j|i̯)ˈe(j|i̯)', 'ˈi', description='Triphthong simplification: /jej/ > /i/')
    # /woj/ > /uj/
    word.sub(r'(w|u̯)(ˈ)?o(j|i̯)', r'\2u\3', description='/woj/ > /uj/')
    # /oj/ > /uj/ following labials (but not labiodental /v/)
    word.sub(r'([pbm][lʎr]?)(ˈ)?o(j|i̯)', r'\1\2u\3', description='/oj/ > /uj/ following labials')
    
    word.end_rule(id='final obstruent devoicing')
    
    return word


def Oil2OldFrench(word: Reflex, **kwargs):
    # OLD FRENCH, c. 1100
    word.set_stage('Old French')

    # Tautosyllabic vowel + glide sequences coalesce to diphthongs
    word.set_rule(
        patterns=[fr'([{VOWELS}]̃?ː?)j', fr'([{VOWELS}]̃?ː?)w'],
        repls=[r'\1i̯', r'\1u̯'],
        # syl_type='CLOSED',
        # coda_glide_as_open=False,
        exception=['ai̯ˈ[uy]'],
        id='diphthong coalescence',
        description='Tautosyllabic vowel + glide sequences coalesce to diphthongs'
    )

    # De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʤ', 's', 'z', 'ʃ', 'ʒ', 'f', 'v', 'm', 'n', 'ɲ', 'l', 'r'], description='De-geminate consonants')


    # /ũi̯/ merged with /õi̯/
    word.sub('ũi̯', 'õi̯', description='/ũi̯/ merged with /õi̯/')
    # /u/ > /y/ (except before a nasal + consonant)
    word.sub('u(?!̃?j?[mnɲŋ][^ˈaeɛəioɔuymnɲŋ]|̯)', 'y', description='/u/ > /y/')

    # /ʝ/ > /j/
    word.sub('ʝ', 'j')
    # Intervocalic /ʤ/ > /j/ adjacent to stressed close/close-mid front vowels
    # NB: required to distinguish <mege> vs. <foie>
    word.multisub(
        patterns=[
            rf'(ˈ[eiy])ʤ(?=[{VOWELS}])',
            rf'([{VOWELS}])ʤ(?=ˈ[eiy])',
        ],
        repls=[r'\1j', r'\1j'],
        description='Intervocalic /ʤ/ > /j/ adjacent to stressed close/close-mid front vowels',
        uncertain=True
    )

    # /ɡ/ > /ɣ/ between high(-mid) front vowels
    word.sub('(?<=[iyeɛ])ɡ(?=ˈ?[iyeɛ])', 'ɣ', description='/ɡ/ > /ɣ/ between high(-mid) front vowels')

    # /aː/ > /ɛː/ (not before nasals or palatals)
    word.sub('aː(?![mnɲʎj]|.ʲ|.̯)', 'ɛː')

    # Lenition of pre-consonantal /ð, ɣ/ > /j/
    word.sub(r'(?<=[aeɛəioɔuy])[ðɣ](?=[^ˈaeɛəioɔuy]([aeɛəioɔuy]|$))', 'j',
             exception=['jˈ?[aeɛəioɔuy]j'], description='Lenition of pre-consonantal /ð, ɣ/ > /j/')

    # Loss of dental fricatives /θ, ð/
    word.multisub(
        patterns=[
            'a(?=[θð]ˈ[aeɛioɔuy])',  # where this results in /aV/, /a/ > /ə/ (unless the following vowel is itself /ə/)
            'jˈ?e(?=[θð][aeɛəioɔuy])', # /jeV/ resulting from deleted dental > /ejV/ (unsure but seems to work, e.g. soie)
            '[θð]'], # deleted elsewhere
        repls=['ə', 'ej', ''],
        description='Loss of dental fricatives /θ, ð/ and vowel shifts around deletion'
    )

    # Post-tonic /a/ > /ə/ (not nasal /ã/ nor before approximants # diphthong /aw/)
    word.sub(r'(ˈ.+)a(?![̃wjrlʎ])', r'\1ə', description='Unstressed /a/ > /ə/')

    # /ʎ/ > /l/ after /p, k, ɡ, f/
    word.sub('(?<=[pkɡf])ʎ', 'l', description='/ʎ/ > /l/ after /p, k, ɡ, f/')

    # Final /f, p, k/ deleted before coronals /t, ʦ, s/
    word.sub('[fpk](?=[tʦs]$)', '', description='Final /f, p, k/ deleted before coronals /t, ʦ, s/')

    # Velar fricatives > /w/ after /o/
    # uncertain, seems to be shared with Romansch
    word.sub('(?<=o)[ɣx]', 'w', description='Velar fricatives > /w/ after /o/', uncertain=True)

    # Loss of remaining palatal and velar fricatives
    word.sub('[ɣxç]', '', description='Loss of velar fricatives /ɣ, x, ç/')

    # /n/ deleted in syllable coda following /r/
    word.sub_syl('rn', 'r', description='/n/ deleted in syllable coda following /r/')

    # Stressed vowel changes before /r/
    word.sub('ˈɛjr', 'jˈɛr', description='Metathesis: /ɛjr/ > /jɛr/') # as with /ajr/ after palatalization spreading

    # /a/ > /ɛ/ after palatals in countertonic (unstressed) open syllables, not immediately followed by another vowel
    word.sub_syl(r'^([ʃʒʧʤ])a(?![ˈaeɛioɔuy])', r'\1ɛ', syl_type='OPEN', use_context=True, illegal_coda=['f', 'v'], description='/a/ > /ɛ/ after palatals in countertonic open syllables')

    # /ii̯/ > /ei̯/
    word.sub(r'i(ː)?i̯', r'e\1i̯', description='Lowering of /i/ to /e/ before /j~i̯/', uncertain=True)

    # Resulting hiatus of double vowels simplified
    word.sub(rf'([{VOWELS}])(ˈ?)\1(?!.̯)', r'\2\1', description='Simplification of double vowels in hiatus')

    # Insertion of /v/ to break hiatus when V1 is (back) rounded (before other vowels too?)
    word.sub(r'([oɔu])(ˈ?[eɛ])', r'\1v\2', description='Insertion of /v/ to break hiatus when first vowel is rounded')

    # /ei̯/ > /oi̯/ (not when nasal and not before /ʎ/, e.g. <oreille>)
    word.sub(r'ei̯(?!ʎ)', r'oi̯', description='/ei̯/ > /oi̯/')
    # /wo/ > /we/
    word.sub(r'w(ˈ)?o(?!̃)', r'w\1e', description='/wo/ > /we/')
    # /wõ/ > /õ/
    word.sub(r'w(ˈ)?õ', r'\1õ', description='/wõ/ > /õ/')

    # /ou̯/ > /eu̯/ except before labials
    word.sub('ou̯(?![pfvwm])', 'eu̯', description='/ou̯/ > /eu̯/')

    word.end_rule(id='diphthong coalescence')
    # /ai̯/ > /ɛ/ before /w, r/
    # e.g. <eau> (aiue > eue > eaue > eau)
    word.sub('ai̯(?=[wr])', 'ɛ', description='/ai̯/ > /ɛ/ before /w, r/')

    # /l/ > /ɫ/ > /w~u̯/ in syllable coda before another consonant
    word.sub_syl(f'([{VOWELS}].*)l(?=[{CONSONANTS}])', r'\1u̯', use_context=True, description='/l/ > /ɫ/ > /w~u̯/ in syllable coda before another consonant')

    # /weu̯/ dissimilates to /jeu̯/ (via intermediate /ɥeu̯/) except after labials and velars (which later > /eu̯/)
    word.multisub(
        patterns=[
            r'(?<![pbmfvkɡ])w(ˈ?e)(w|u̯)',
            # resulting /j/ assimilated into /ʤ/
            'ʤj(ˈ?e)(w|u̯)',
        ],
        repls=[
            r'j\1\2',
            r'ʤ\1\2',
        ],
        description='Dissimilation: /weu̯/ > /ɥeu̯/ > /jeu̯/'
    )

    # Unstressed /e/ > /ə/ (except before a palatal or /r/?)
    # nasalization lost
    word.sub_syl('(?<!ˈ)[eɛ]̃?(?![ːʧʤʦʣjʎɲ]|(r[^ˈaɑeɛəioɔuy])|i̯)', 'ə', syl_type='ALL', use_context=True, description='Unstressed /e/ > /ə/')

    return word

def Old2LateOldFrench(word: Reflex, **kwargs):
    # LATE OLD FRENCH, c. 1250–1300
    word.set_stage('Late Old French')

    # Nasal vowel shifts in stressed, early closed syllables (Vulgar Latin: CˈVCV, Gallo-Romance: CˈVC) unless preceded by palatal sonorant
    word.multisub(
        patterns=[
            rf'(?<![jʎɲ])ˈ[eɛ]̃(?=[{CONSONANTS}][{CONSONANTS}])',
        ],
        repls=[r'ˈã'],
        syl_type='CLOSED',
        use_context=True,
        description='Nasal vowel shifts in stressed, late closed syllables: /Cɛ̃C, CẽC/ > /CãC/'
    )

    # /i/ inserted to break up /Crj/
    word.sub(rf'(?<=[{CONSONANTS}])rj', 'rij', description='/i/ inserted to break up /Crj/')

    # Verbal infinitives in /-vrə/ lose the /v/ > /-rə/
    if VERB_TAG in word.pos:
        word.sub('vrə$', 'rə', description='Verbal infinitives in /-vrə/ > /-rə/')

    # /ŋk/ reduces to /ŋ/
    word.sub('(?<!ĩ)ŋk$', 'ŋ', description='Final /ŋk/ reduces to /ŋ/')

    # /l/ > /u̯~w/ in certain closed syllables, then deleted after high vowels
    word.multisub(
        patterns=[
            r'(?<![jˈ])(ˈ)?el$',
            r'al(?!$)',
            r'([ɔoɛuiy])l',
        ],
        repls=[
            r'\1eu̯',
            r'au̯',
            r'\1u̯',
        ],
        use_context=True,
        syl_type='CLOSED',
        exception=['jˈ?ɛu̯'], # blocked if preceded by /j/
        description='/l/ > /ɫ/ > /w~u̯/ in certain closed syllables'
    )
    word.sub(r'(?<=[iuy])(w|u̯)', r'', description='/w~u̯/ deleted after high vowels')

    # /eu̯, weu̯/ > /œː/
    word.sub(r'w?(ˈ)?eu̯', r'\1œː', description='/eu̯, weu̯/ > /œː/')
    # /we/ > /œː/
    # NB: unsure if it merged with /eu̯/ first
    word.sub(r'w(ˈ)?e(̃?)', r'\1œ\2ː', description='/we/ > /œː/')

    if not word.in_region(Wallonia):
        # /kw, ɡw/ > /k, ɡ/
        word.sub('(?<=[kɡ])w', '', description='/kw, ɡw/ > /k, ɡ/')

        # Rising diphthongs emerge
        word.multisub(
            patterns=[r'(ˈ?)yi̯', r'(ˈ?)ui̯', r'(ˈ?)ỹi̯', r'(ˈ?)õi̯', r'y(ˈ?)e'],
            repls=[r'ɥ\1i', r'w\1i', r'ɥ\1ĩ', r'w\1ĩ', r'ɥ\1e'],
            description='Rising diphthongs emerge: /yj, ỹj, uj, õj/ > /ɥi, ɥĩ, wi, wĩ/'
        )

        # /o/ > /u/ (not when in a diphthong)
        word.sub('o(?![jw]|[iu]̯)', 'u', description='/o/ > /u/')
        # Oral /o/ elsewhere merges with /ɔ/
        word.sub('o(?!̃)', 'ɔ', description='/o/ merges with /ɔ/')

    # Word final /rm, rn/ > /r/
    word.sub('(?<=r)[mn]$', '', description='Word final /rm, rn/ > /r/')

    word.sub_nsyl(r'(?<!j)(ˈ)?ar$', r'\1ajr', n_syl=1, op='=', description='/ar/ > /ajr/ in monosyllabic words')

    # /ɛ/ > /e̯a/ before /w~u̯/, but not after glides
    word.multisub(
        patterns=['(?<![jw])ˈɛ(?=w|u̯)', '(?<![jwˈ])ɛ(?=w|u̯)'],
        repls=['e̯ˈa', 'e̯ˈa'],
        description='/ɛ/ > /e̯a/ before /w/',
    )

    # /ɔu̯/ > /ou̯/ > /u/
    word.sub('ɔ(w|u̯)', 'u', description='/ɔu̯/ > /ou̯/ > /u/')

    # Apical /s/ > /z/ intervocalically
    word.sub('(?<=[aeɛioɔuy])s(?=[aeɛioɔuy])', 'z', description='/s/ > /z/ intervocalically')

    # Simplification of hiatus and double vowels (except when second vowel is schwa, that is deleted later)
    word.multisub(
        patterns=[
            r'(i̯?)(ˈ)?a(?!w|u̯)',
            rf'ə(ˈ[{VOWELS}]̃?)(?!.̯)',
            rf'ə(ˈ[{VOWELS}]̃?)',
            rf'ə([{VOWELS}]̃?)(?!̯[^ˈ{VOWELS}])',
        ],
        repls=[
            r'\1j\2a',
            r'\1ː',
            r'\1',
            r'\1',
        ],
        description='Resolution of hiatus and double vowels'
    )

    # /oi̯/ merged with /ɔi̯/
    # (or the other way around, unsure; then both > /wɛ/)
    word.sub('oi̯', 'ɔi̯', description='/oi̯/ merged with /ɔi̯/')
    # /ɔi̯/ > /wɛ/
    word.sub(r'(ˈ)?[ɔo](ː)?i̯(?!ʎ)', r'w\1ɛ\2', description='/ɔi̯/ > /wɛ/')

    # Cluster simplification
    word.sub(fr'jr(?=[{CONSONANTS}])', 'r', 'Cluster simplification')

    #/ai̯/ > /a/ ~ /ɛ/
    word.sub(r'a(j|i̯)(?=ɲ)', r'a', description='/ai̯/ > /a/') #montagne
    word.sub(r'a(̃)?(ː)?(j|i̯)(?!ʎ)', r'ɛ\1\2', description='/ai̯/ > /ɛ/') #chaîne, ail

    # /ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/
    # /ʤ, ʧ/ remain in Wallonia
    patterns = ['ʦ', 'ʣ|dz']
    repls = ['s̪', 'z̪']
    if not word.in_region(Wallonia):
        patterns.extend(['ʧ', 'ʤ'])
        repls.extend(['ʃ', 'ʒ'])
    word.multisub(
        patterns=patterns,
        repls=repls,
        description='Spirantization: /ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/'
    )

    # /ʎ/ lost word finally except after /e, i/
    word.sub(r'(?<![ieɛaœyː])(ː)?ʎ$', r'\1', description='/ʎ/ lost word finally except after front vowels')

    # Learned borrowings from Latin
    word = LatinLearnedBorrowing(
        word,
        etyma=[
            "ɫˈakʊ̃ː", # LAKE <lacum>
            "lʲˈiːbɛrʊ̃ː", # FREE <līberum>
        ]
    )

    return word


def Oil2Walloon(word: Reflex, **kwargs):
    word.set_stage('Walloon')

    # Long nasal vowels shortened
    word.sub('̃ː', '̃', description='Long nasal vowels shortened')

    # Apical /s/ <s> and dental/alveolar /s/ <c, ç> merged
    word.sub(r'([sz])̪', r'\1', description='Apical coronals /s, z/ <s, z> and dental coronals /s̪, z̪/ <c, ç, z> merged')    

    # /sk/ > /ʃ/
    word.sub('sk', 'ʃ')

    # Final /r/ deleted after /e/ in polysyllabic words
    word.sub_nsyl('(?<=e)r$', '', n_syl=1, op='>', description='Final /r/ deleted after /e/ in polysyllabic words')

    # /ỹi̯/ > /œ̃/
    word.sub('ỹi̯', 'œ̃')
    # /yi̯/ > /y/
    word.sub('yi̯', 'y')
    # /y/ > /u/ before labials and /l/
    word.sub('y(?=̃?[pbfvmwl])', 'u', description='/y/ > /u/ before labials and /l/')

    # /ou̯/ > /uː/
    word.sub('ou̯', 'uː')
    
    # Stressed /je/ > /iː/ (not when nasal and not before /l/)
    word.sub('i?jˈe(?!̃|l)', 'ˈiː', description='Stressed /je/ > /iː/')

    # /ũ/ > /õ/ > /ɔ̃/
    word.sub('ũ', 'õ', description='/ũ/ > /õ/')
    word.sub('õ', 'ɔ̃', description='/õ/ > /ɔ̃/')
    # /o/ > /ɔ/
    word.sub('o', 'ɔ')
    # /ɔ/ > /wa/ before /r/
    word.sub(r'(ˈ?)ɔ(?=r)', r'w\1a', description='/ɔ/ > /wa/ before /r/')

    # Denasalization of nasal vowels in open syllables
    word.sub_syl('̃', '', syl_type='OPEN', description='Denasalization of nasal vowels in open syllables')

    # /ɡw/ > /w/
    word.sub('ɡw', 'w')

    # /e̯au̯/ > /ja/
    word.sub(r'e̯ˈau̯', r'jˈa', description='/e̯au̯/ > /ja/')
    # /au̯/ > /oː/
    word.sub('au̯', 'oː')

    # Most remaining final consonants are deleted (not /f, k, l, ʎ, j, w/)
    word.sub('[ptz]?s?$', '', description='Deletion of most final consonants')

    # /ʎ/ > /j/
    word.sub('ʎ', 'j')
    
    # Elision of /ə/
    word.sub('ə', '', description='Elision of /ə/')
    # /e/ > /ɛ/ in closed syllables
    word.sub_syl('e(?!̃)', 'ɛ', syl_type='CLOSED', description='/e/ > /ɛ/ in closed syllables')
    # /ẽ/ > /ɛ̃/
    word.sub('(?<!j)ˈẽ', 'ˈɛ̃', description='/ẽ/ > /ɛ̃/')
    # /jẽ/ > /ẽ/
    word.sub('jˈẽ', 'ˈẽ', description='/jẽ/ > /ẽ/')
    # /ĩ/ > /ẽ/
    word.sub('ĩ', 'ẽ')
    
    # /œːj/ > /ɔːj/
    word.sub('œːj', 'ɔːj')
    
    # /œː/ > /øː/
    word.sub('œː', 'øː')
    
    # /øː/ > /uː/ before /v, f, w/
    word.sub('øː(?=[wfv])', 'uː', description='/øː/ > /uː/ before /v, f, w/')

    # Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub(r'(̃ː?)[nmɲŋ]', r'\1', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    # /VrC/ > /VːC/
    word.sub_syl(
        rf'([{VOWELS}]̃?)r(?=[{CONSONANTS}])',
        r'\1ː',
        syl_type='CLOSED',
        exception=['əː'],
        description='/VrC/ > /VːC/'
    )

    # /l/ > /w/ in syllable coda after low vowels
    word.sub_syl(rf'([aoɔ][ː̯̃]*)l', r'\1w', syl_type='CLOSED', description='/l/ > /w/ in syllable coda')

    # Elsewhere /ɛa/ > /ɛː/
    word.sub('ɛa', 'ɛː')

    # /aw/ > /ɔː/
    word.sub('(?<![eɛ])aw', 'ɔː')
    # /aː/ > /ɔː/
    word.sub('(?<![eɛ])aː', 'ɔː')
    
    # /ã/ > /ɑ̃/
    word.sub('ã', 'ɑ̃')

    # Voicing assimilation
    word.multisub(
        patterns=[r'([ptksʃʧ])v'],
        repls=[r'\1f'],
        description='Voicing assimilation'
    )
    
    # Subsequent resolution of certain final consonant clusters
    word.multisub(
        patterns=[r'([pbtdfvsz])r$', r'([ɡk])l$'],
        repls=[r'\1', r'\1'],
        description='Resolution of certain final consonant clusters'
    )
    
    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʤ', 'v', 'z', 'ʒ'], description='Final obstruent devoicing')

    # /r/ > /ʀ/
    word.sub('r', 'ʀ')

    return word


def Old2MiddleFrench(word: Reflex, **kwargs):

    # MIDDLE FRENCH, c. 1500
    word.set_stage('Middle French')

    # Borrowings from Occitan
    word = word.loan_from(
        etyma=[
            "apˈɪkʊɫãː", # BEE <apiculam> > Occitan <abelha>
        ],
        patterns=[
            'β',
            'a$',
        ],
        repls=[
            'b',
            'ə',
        ],
        source=OldOccitan,
        description='Borrowed from Occitan'
    )

    # Learned borrowings from Latin
    word = LatinLearnedBorrowing(
        word,
        etyma=[
            "ɔkkˈiːdɛrɛ", # KILL <occīdere>
        ]
    )

    # /ɔː/ > /o/
    word.sub('ɔː', 'o', description='/ɔː/ > /o/')

    # /au̯/ > /o/
    word.sub('(ˈ)?a(w|u̯)', r'\1o', description='/au̯/ > /o/')
    # /e̯o/ > /o/
    word.sub('e̯(ˈ)?o', r'\1o', description='/e̯o/ > /o/')

    # /ũ/ > /õ/ > /ɔ̃/
    word.sub('ũ', 'ɔ̃', description='/ũ/ > /õ/ > /ɔ̃/')

    # /je/ > /e/ after palatal and dental consonants
    # NB: not when nasal (e.g. <chien>, <chienne>)
    # NB: seemingly not when followed by /l/
    word.sub('([ʃʒɲʎ]|[sz]̪)j(ˈ)?e(?!̃|l)', r'\1\2e', description='/je/ > /e/ after palatal consonants')
    # by analogy, /je/ > /e/ in all verbal infinitives
    # due to /je/ > /e/ in verbs such as <chacier>, <mangier>, <changier>
    if word.is_pos(VERB_TAG):
        word.sub('jˈer$', 'ˈer', description='/je/ > /e/ in all verbal infinitives')

    # Verbal infinitives in -er lose final /r/
    if word.is_pos(VERB_TAG) and word.is_morph(INFINITIVE_TAG):
        word.sub('(?<=e)r$', '', description='Verbal infinitives in -er lose final /r/')
    else:
        # Final /r/ deleted after /e/ in polysyllabic words
        word.sub_nsyl('(?<=e)r$', '', n_syl=1, op='>', description='Final /r/ deleted after /e/ in polysyllabic words')

    # /e/ > /ɛ/ in closed syllables
    # NB: not when nasal, nor before /s/ (e.g. <chez>, <nez>)
    word.sub_syl('e(?!̃|s)', 'ɛ', syl_type='CLOSED', description='/e/ > /ɛ/ in closed syllables')

    # /mn/ > /n/
    word.sub('mn', 'n')

    # Denasalization of nasal vowels in open syllables
    word.sub_syl('̃', '', syl_type='OPEN', description='Denasalization of nasal vowels in open syllables')

    # /ɛe/ > /ɛː/
    # e.g. <chaîne>
    word.sub(r'ɛ(ˈ?)e', r'\1ɛː', description='/ɛe/ > /ɛː/')

    # Loss of distinctive stress
    word.sub('ˈ', '', description='Loss of distinctive stress')

    # /ei̯/ > /ɛ/
    word.sub('e(̃)?(ː)?(j|i̯)', r'ɛ\1\2', description='/ei̯/ > /ɛ/')

    # Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub(r'(̃ː?)[nmɲŋ]', r'\1', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    # Apical /s/ <s> and dental/alveolar /s/ <c, ç> merged
    word.sub(r'([sz])̪', r'\1', description='Apical coronals /s, z/ <s, z> and dental coronals /s̪, z̪/ <c, ç, z> merged')

    return word

def Middle2ModernFrench(word: Reflex, **kwargs):

    # EARLY MODERN FRENCH, c. 1700
    word.set_stage('Early Modern French')

    # reintroduced Germanic /h/ elided
    word.sub('h', '', description='Elision of reintroduced Germanic /h/')

    # /wɛ/ > /wa/ (not nasalized) [not in Québec or Caribbean French]
    if word.in_region(Paris):
        word.sub('wɛ(?!̃)', 'wa', description='/wɛ/ > /wa/')

    # Raise /ɛ, œ/ > /e, ø/ word-finally
    word.multisub(
        patterns=['(?<!w)ɛ$', 'œ$'],
        repls=['e', 'ø'],
        description='Raise /ɛ, œ/ > /e, ø/ word-finally'
    )

    # Most remaining final consonants are deleted (not /f, k, l, ʎ, j, w/)
    word.sub('[ptz]?s?$', '', description='Deletion of most final consonants')

    # /ɛu̯/ > /ø/ in late closed syllables
    word.sub('ɛ(w|u̯)(?=($|[ptkbdɡfvszʃʒnmŋlʎrjw]))', 'ø', description='/ɛu̯/ > /ø/ in late closed syllables')

    # MODERN FRENCH, c. 2000
    word.set_stage('Modern French')

    # /r/ > /ʁ/
    word.sub('r+', 'ʁ', description='/r/ > /ʁ/')

    # /(j)ʎ/ > /j/
    word.sub('(?<!^)j?ʎ', 'j', description='Merger of /ʎ/ with /j/')
    # /ʎ/ > /lj/
    word.sub('ʎ', 'lj')

    # Elision of final /ə/ except where a 3-consonant cluster at the end of the word would be produced
    word.sub('(?<![ptkbdɡfθsʃvðzʒʁljwmnɲŋ][ptkbdɡfθsʃvðzʒʁljwmnɲŋ][ptkbdɡfθsʃvðzʒljwmnɲŋ])ə$', '', exception=['^[^aeɛioɔuy]$'], description='Elision of final /ə/ except after illicit consonant clusters')

    # /ɛ/ > /e/ in word-medial open syllables
    word.sub_syl('ɛː?(?=[^̃]+)', 'e', syl_type='OPEN', coda_glide_as_open=False, description='/ɛ/ > /e/ in word-medial open syllables')

    # Loss of long vowels except /ɛː/
    word.sub('(?<!ɛ)ː', '', description='Loss of long vowels except /ɛː/')

    # Nasal vowel lowering
    word.multisub(
        patterns=['ỹ', '[ie]̃'],
        repls=['œ̃', 'ɛ̃'],
        description='Nasal vowel lowering: /ỹ, ĩ~ẽ/ > /œ̃, ɛ̃/'
    )

    # Metropolitan French: not in Belgium, Switzerland, Quebec
    if word.in_region(Paris):
        # /ɛː/ > /ɛ/
        word.sub('ɛː', 'ɛ', description='Metropolitan merger of /ɛː/ with /ɛ/')

    # Lower vowels in closed syllables: /e, ø/ > /ɛ, œ/ (not /o/ > /ɔ/)
    word.sub_syl(r'e([^̃])', r'ɛ\1', syl_type='CLOSED', illegal_coda=['k'], coda_glide_as_open=False, description='Vowel lowering in closed syllables: /e, ø/ > /ɛ, œ/')
    word.sub_syl(r'ø([^̃])', r'œ\1', syl_type='CLOSED', illegal_coda=['k'], coda_glide_as_open=False, description='Vowel lowering in closed syllables: /e, ø/ > /ɛ, œ/')

    if word.in_region(Paris) and not word.in_region(Caribbean):
        word.set_stage('Modern Metropolitan French')
        # /œ̃/ > /ɛ̃/
        word.sub('œ̃', 'ɛ̃', description='Metropolitan merger of /œ̃/ with /ɛ̃/')

        # /ɑ/ > /a/ (not /ɑ̃/)
        word.sub('ɑ(?!̃)', 'a', description='Metropolitan merger of /ɑ/ with /a/')

        # /ã/ > /ɑ̃/
        word.sub('ã', 'ɑ̃', description='Metropolitan backing: /ã/ > /ɑ̃/')

        # /ə/ > /ø/
        # word.sub('ə', 'ø', description='')

        # Word final /ɔ, œ/ > /o, ø/
        word.sub('ɔ$', 'o', description='Metropolitan merger of word final /ɔ/ with /o/')
        word.sub('œ$', 'ø', description='Metropolitan merger of word final /œ/ with /ø/')

    return word


def French2HaitianCreole(word: Reflex, **kwargs):
    word.set_stage('Haitian Creole')
    
    # /ɑ/ merged with /a/
    word.sub('ɑ', 'a')
    # /ə/ > /e/
    word.sub('ə', 'e')
    
    # Stress fixed on final syllable
    word.transform(shiftStress, n_syl=-1, description='Stress fixed on final syllable')
    
    # /y, ø, œ/ unround to /i, e, ɛ/
    word.multisub(
        patterns=['y', 'ø', 'œ'],
        repls=['i', 'e', 'ɛ'],
        description='/y, ø, œ/ unround to /i, e, ɛ/'
    )
    
    # /ʁ/ lost in syllable coda
    word.sub_syl(rf'([{VOWELS}].*)ʁ', r'\1', description='/ʁ/ lost in syllable coda')
    # /ʁ/ > /ɣ/
    word.sub('ʁ', 'ɣ')
    # /ɣ/ > /w/ before rounded vowels
    word.multisub(
        patterns=['ɣ[wɥ]', 'ɣ(?=ˈ?[ɔou])'],
        repls=['w', 'w'],
        description='/ɣ/ > /w/ before rounded vowels'
    )
    
    # Unstressed /ɛ, ɔ/ > /e, o/
    word.multisub(
        patterns=['(?<!ˈ)ɛ(?!̃)', '(?<!ˈ)ɔ(?!̃)'],
        repls=['e', 'o'],
        description='Unstressed /ɛ, ɔ/ > /e, o/'
    )

    return word


def French2Quebecois(word: Reflex, **kwargs):
    word.set_stage('Québécois French')
    word.set_property("illegal_onset", [fr'ʁ[{CONSONANTS}]'])

    # Vowels except /a/ lengthen in closed syllables before voiced fricatives
    # NB: also occurs allophonically in Metropolitan French, though currently omitted
    # in Quebec the long [ɛː] is then diphthongized, hence differentiation here
    word.sub_syl(
        fr'([{VOWELS}])(?=[vzʒʁ])',
        r'\1ː',
        syl_type='CLOSED',
        illegal_onset=word.illegal_onset,
        exception=['aː'], # /a/ does not lengthen
        description='Vowels lengthen in closed syllables before voiced fricatives'
    )

    # /ɛː/ diphthongizes to /æɪ̯/ (blocked before /v/ but not /vʁ/)
    word.sub('ɛː', 'æɪ̯', exception=['æɪ̯v(?!ʁ)'], description='/ɛː/ diphthongizes to /æɪ̯/')
    # /oː/ diphthongizes to /oʊ̯/
    word.sub('oː', 'oʊ̯', description='/oː/ diphthongizes to /oʊ̯/')
    # /æɪ̯/ lowers to /æɛ̯/ before tautosyllabic /ʁ/
    word.sub_syl('æɪ̯(?=ʁ)', 'æɛ̯', illegal_onset=word.illegal_onset, description='/æɪ̯/ lowers to /æɛ̯/ before tautosyllabic /ʁ/')
    # /ɔː/ diphthongizes to /ɑɔ̯/ before tautosyllabic /ʁ/
    word.sub_syl('ɔː(?=ʁ)', 'ɑɔ̯', illegal_onset=word.illegal_onset, description='/ɔː/ diphthongizes to /ɑɔ̯/ before tautosyllabic /ʁ/')
    # /œ/ diphthongizes to /aœ̯/ before tautosyllabic /ʁ/
    word.sub_syl('œː(?=ʁ)', 'aœ̯', illegal_onset=word.illegal_onset, description='/œː/ diphthongizes to /aœ̯/ before tautosyllabic /ʁ/')
    # Long high vowels /i, u, y/ diphthongize to /ɪi̯, ʊu̯, ʏy̯/
    word.multisub(
        patterns=['iː', 'uː', 'yː'],
        repls=['ɪi̯', 'ʊu̯', 'ʏy̯'],
        description='Long high vowels /i, u, y/ diphthongize to /ɪi̯, ʊu̯, ʏy̯/'
    )

    # /ø/ diphthongizes to /øʏ̯/
    word.sub('ø', 'øʏ̯', description='/ø/ diphthongizes to /øʏ̯/')
    
    # /ɛ̃, ɔ̃, œ̃/ diphthongize to /ẽɪ̯̃, ɒ̃ʊ̯̃, œ̃ʏ̯̃/
    word.multisub(
        patterns=['ɛ̃', 'ɔ̃', 'œ̃'],
        repls=['ẽɪ̯̃', 'ɒ̃ʊ̯̃', 'œ̃ʏ̯̃'],
        description='/ɛ̃, ɔ̃, œ̃/ diphthongize to /ẽɪ̯̃, ɒ̃ʊ̯̃, œ̃ʏ̯̃/'
    )
    
    # /ɑ̃/ > /ã/
    word.sub('ɑ̃', 'ã')
    
    # /t, d/ > /ʦ, ʣ/ before high front vowels
    word.multisub(
        patterns=['t(?=ˈ?[iɪyʏjɥ])', 'd(?=ˈ?[iɪyʏjɥ])'],
        repls=['ʦ', 'ʣ'],
        description='/t, d/ > /ʦ, ʣ/ before high front vowels'
    )
    
    # Short /i, y, u/ > /ɪ, ʏ, ʊ/ in closed syllables
    word.multisub(
        patterns=[r'i(?!ː|.?̯)', r'y(?!ː|.?̯)', r'u(?!ː|.?̯)'],
        repls=['ɪ', 'ʏ', 'ʊ'],
        syl_type='CLOSED',
        illegal_coda=['v'],
        illegal_onset=word.illegal_onset,
        description='/i, y, u/ laxen to /ɪ, ʏ, ʊ/ in closed syllables'
    )
    
    # /ə/ > /œ/
    word.sub('ə', 'œ')
    
    return word


ProtoOilArpitan = Lect(
    name = "Proto-Oïl-Arpitan",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, OilArpitan]
)

OldFrench = Lect(
    name = "Old French",
    ancestor = ProtoOilArpitan,
    innovations = [Oil2EarlyOldFrench, Oil2OldFrench],
    regions = [Francia],
)

MiddleFrench = Lect(
    name = "Middle French",
    ancestor = OldFrench,
    innovations = [Old2LateOldFrench, Old2MiddleFrench]
)

ModernFrench = Lect(
    name = "Modern French",
    ancestor = MiddleFrench,
    innovations = [Middle2ModernFrench],
)

StandardParisianFrench = Dialect(
    ModernFrench,
    name = "Standard Parisian French",
    regions = [Paris],
)

Quebecois = Dialect(
    ModernFrench,
    name = "Québécois French",
    innovations = [Middle2ModernFrench, French2Quebecois],
    regions = [Quebec]
)

HaitianCreole = Lect(
    name = "Haitian Creole",
    ancestor = ModernFrench,
    innovations = [French2HaitianCreole],
    regions = [Caribbean]
)

Walloon = Lect(
    name = "Walloon",
    ancestor = OldFrench,
    innovations = [Old2LateOldFrench, Oil2Walloon],
    regions = [Wallonia]
)

FrancoProvencal = Lect(
    name = "Franco-Provençal",
    ancestor = ProtoOilArpitan,
    innovations = [OilArpitan2FrancoProvencal],
    regions = [Savoy]
)
