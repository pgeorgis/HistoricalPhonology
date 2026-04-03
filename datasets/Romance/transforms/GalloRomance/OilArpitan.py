from datasets.Romance.transforms.GalloRomance.GalloRomance import (
    GalloRhaetian, GalloRoman)
from datasets.Romance.transforms.regions import (Caribbean, Paris, Quebec,
                                                 Wallonia)
from histphon.constants import CONSONANTS, PRONOUN_TAG, VERB_TAG, VOWELS
from histphon.reconstruction import Lect, Dialect, Reflex
from phonUtils.phonUtils.phonTransforms import (degeminate, finalDevoicing,
                                                shiftStress)


def OilArpitan(word: Reflex, **kwargs):
    word.set_stage('Oïl-Arpitan')

    # Certain personal pronouns lose stress/become unstressed
    if PRONOUN_TAG in word.pos:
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
        patterns=[r'([ieɛy]ː?)c$', 'c$', r'([aeɛioɔuyw]ː?)t$'], # [aoɔuw]c$
        repls=[r'\1ç', 'x', r'\1θ'],
        description='Lenition of final postvocalic coronal stops: /t, c/ > /θ, x, ç/'
    )

    # Second lenition: intervocalic /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/
    word.multisub(
        patterns=[
            # /ð/ > ∅ between vowels, or between a vowel and a glide or liquid
            '(?<=[aeɛəioɔuwː])ð(?=ˈ?[aeɛəioɔujwrl])',

            # /ð/ > /j/ following obstruents, and followed by a vowel
            '(?<=[^lrnmŋɲjw])ð(?=ˈ?[aeɛəioɔu])',

            # /ɡ/ > /ɣ/ intervocalically (+ liquids/glides), except before stressed back vowels
            '(?<=[aeɛəioɔujwrlː])ɡ(?!w?ˈ[aoɔu])',

            # /d/ > /ð/ intervocalically, except before stressed /a, o/
            '(?<=[aeɛəioɔuwrː])d(?=[aeɛəioɔujwrl]|ˈ[eɛiu])',

            # /b/ > /β/ intervocalically, except before stressed back vowels
            # '(?<=[aeɛəioɔujwː])b(?=[aeɛəioɔujwrl]|ˈ[eɛi])',
        ],
        repls=['', 'j', 'ɣ', 'ð'], # 'β'],
        exception=[r'[rl][jɣðβ][rl]'],
        description='Gallo-Romance second lenition: /b, d, ɡ, ð/ > /β, ð, ɣ, j~∅/'
    )

    # /ʧr, ʤr/ > /tr, dr/ (e.g. plaindre, naître, tordre, vaincre)
    word.multisub(
        patterns=['ʧr', 'ʤr'],
        repls=['tr', 'dr'],
        description='/ʧr, ʤr/ > /tr, dr/'
    )

    # Fortition: /ʝ/ > /ʤ/
    word.sub('ʝ', 'ʤ', description='Fortition: /ʝ/ > /ʤ/')

    # /ɔ/ raised to /o/ before /β/
    word.sub('ɔ(?=[βv])', 'o', description='/ɔ/ raised to /o/ before /β~v/')

    # /β/ > /w/ in syllable coda
    word.sub_syl('(?<=[aeɛəioɔu])β(?![jr])', 'w', syl_type='CLOSED', illegal_onset=[r'[βðɣ][rl]'], use_context=True, description='/β/ > /w/ in syllable coda')

    # /β/ > /v/, except after /r, l/ (or all consonants?) > /b/
    word.multisub(
        patterns=['(?<=[rl])β', 'β'],
        repls=['b', 'v'],
        description='/β/ > /v/'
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

    # /aw/ > /ɔ/ (later lengthened before /v, z/)
    word.sub('aw', 'ɔ', description='/aw/ > /ɔ/')

    # /w/ > /v/ in syllable coda
    word.sub_syl('w$', 'v', syl_type='CLOSED', coda_glide_as_open=False, description='/w/ > /v/ in syllable coda')

    # Palatalization spreading
    # /jC/ > /jCʲ/
    word.sub('(?<=j[ptkbdɡfvθðshvzrlmnŋ])', 'ʲ', description='Palatalization spreading: /jC/ > /jCʲ/')

    # Palatalization spreading: /VCʲ/ > /VjCʲ/
    # /j/ ejected onto end of preceding Gallo-Roman open syllable (marked by long vowel) when preceding a palatalized consonant, unless the preceding syllable onset already has /j/ or another palatal
    word.sub(r'(^|[^j])(ˈ?[aeɛoɔu]ː)(?=.ʲ)', r'\1\2j', exception=[r'[jʎɲʧʤ]ˈ?([aeɛəioɔu]ː?)+j(.ʲ|ʎ)'], description='Palatalization spreading: /VCʲ/ > /VjCʲ/')

    # Single (but not double) /ʦʲ, ʣʲ/ always (not only after long vowels) eject a preceding /j/ (unless preceded by a palatal)
    word.sub(r'([aeɛəioɔu]ː?)([ʦʣ])ʲ(?!\2)', r'\1j\2ʲ', exception=[r'[jʎɲʧʤ]ˈ?[aeɛəioɔu]ː?j[ʦʣ]'], description='Palatalization spreading: /ʦʲ, ʣʲ/ eject /j/ onto preceding syllable')

    # /dz/ coalesces to /ʣ/
    word.sub('dz', 'ʣ', description='/dz/ coalesces to /ʣ/')

    # Simplify triphthongs (middle vowel deleted, first glide vocalizes)
    word.multisub(
        patterns=['(j|i̯)ˈe(j|i̯)', '(w|u̯)ˈu(j|i̯)'],
        repls=['ˈi', r'ˈu\2'],
        description='Triphthong simplification: /jej, wuj/ > /i, uj/'
    )

    # /ɛj, je/ raised and simplified to /i, iː/ before palatals (unsure - also /je/ ?)
    word.multisub(
        patterns=[r'ɛ(ː?)j(?=[ʦʣʧʤ]|.ʲ)', r'j(ˈ)?e(ː)?(?=[ʦʣʧʤ]|.ʲ)'],
        repls=[r'i\1', r'\1i\2'],
        description='/ɛj, je/ raised and simplified to /i/ before palatals',
        uncertain=True
    )

    # Metathesis of /j/ and /a/ before /rʲ/: /ajrʲ/ > /jarʲ/
    word.sub(r'(ˈ)?a(ː)?jrʲ', r'j\1a\2rʲ', description='Metathesis of /aj/ before /rʲ/: /ajrʲ/ > /jarʲ/')

    # Word medial palatalized labials become affricates
    # /pʲ, fʲ/ > /ʧ/
    # /bʲ, vʲ/ > /ʤ/
    # /mʲ/ > /nʤ/
    word.multisub(
        patterns=['(?<=.)[pf][jʲ](?=.+)', '(?<=.)[bv][jʲ](?=.+)', '(?<=.)m[jʲ](?=.+)', 'mʤ'],
        repls=['ʧ', 'ʤ', 'nʤ', 'nʤ'],
        description='Word medial palatalized labials become affricates: /pʲ~fʲ, bʲ~vʲ, mʲ/ > /ʧ, ʤ, nʤ/'
    )

    # Bartsch's law: /j/ ejected onto beginning of following late open syllable (indicated by long vowel) with stressed /a/
    word.multisub(
        patterns=[r'([tkdɡʦʣfvθðszr]ʲ)ˈaː', r'([ʧʤ])ˈaː'],
        repls=[r'\1jˈeː']*2,
        description="Bartsch's law: /Cʲaː/ > /Cʲjæː/ > /Cʲjeː/"
    )

    # Lenition of velar fricative /ɣ/ > /j/ intervocalically after non-back vowels
    word.multisub(
        patterns=[r'([aeɛəiy]ː?)ɣ(?=[rwl][ˈaeɛəiy])', r'([aeɛəiy]ː?)ɣ(?=ˈ?[aeɛəiy])'],
        repls=[r'\1j', r'\1j'],
        description='Lenition of velar fricative /ɣ/ > /j/ or even elision intervocalically after non-back vowels'
    )
    # /v/ also weakens to /j/ before another obstruent
    word.sub('v(?=[pbtdkɡfvszʃʒh])', 'j', description='/v/ weakens to /j/ before another obstruent', uncertain=True)


    # Other patalized consonants lose palatalization
    word.sub('ʲ', '', description='Loss of remaining palatalization')

    # Shortening of vowels which has been lengthened in stressed open syllables
    word.sub('ː', '', description='Loss of Gallo-Romance vowel length')

    # /ɔ/ lengthened to /ɔː/ before /v, z/ (or all voiced fricatives?)
    word.sub('ɔ(?=[vðzʒɣ])', 'ɔː', description='/ɔ/ lengthened before voiced fricatives')

    # /j/ inserted between /i/ and /a/ in hiatus
    word.sub(r'i(ː)?(ˈ)?a', r'i\1j\2a', description='/j/ inserted between /i/ and /a/ in hiatus', uncertain=True)

    # Second unstressed vowel loss: loss of intertonic (unstressed and in an interior syllable) vowels
    word.sub(r'([aeɛəioɔu].*[^ˈ])([aeɛəioɔu])([^̯].*[aeɛəioɔu])', r'\1\3', exception=[r'[^ˈaeɛioɔu̯ːwj]{4,}'], description='Second intertonic vowel loss')

    # Diphthongization of /e, o, a/ > /ei̯, ou̯, ae̯/ in stressed, open syllables, not followed by a palatal sound or glide
    word.multisub(
        patterns=[
            r'ˈeː?(?=[^mnɲŋʎjʃʒʧʤʣʦw][aeɛəioɔur]|$)',
            r'ˈoː?(?=[^mnɲŋʎjʃʒʧʤʣʦwv][aeɛəioɔur]|$)',
            r'ˈaː?(?=[^mnɲŋʎjʃʒʧʤʣʦw][aeɛəioɔur]|$)'
        ],
        repls=[r'ˈei̯', r'ˈou̯', r'ˈae̯'],
        syl_type='OPEN',
        use_context=True,
        illegal_onset=[r'[bdɡβðɣmn]r'],
        exception=['(j|i̯)ˈe(j|i̯)', '(w|u̯)ˈo(w|u̯)'], # e.g. pied, œuvre
        description='Diphthongization of /e, o, a/ > /ei̯, ou̯, ae̯/ in stressed, open syllables, not followed by a palatal sound or glide'
    )
    # The same diphthongization of /e, o/ > /ej, ow/ occurs in words ending in a single consonant (except nasals, palatals, glides)
    # also not with /os/, which derives from plurals
    word.multisub(
        patterns=[r'(?<!j)ˈe([^mnɲŋʎjʃʒʧʤʣʦwˈaeɛəioɔuy])$', r'(?<!w)ˈo([^smnɲŋʎjʃʒʧʤʣʦwˈaeɛəioɔuy])$'],
        repls=[r'ˈei̯\1', r'ˈou̯\1'],
        description='Diphthongization of /e, o/ > /ei̯, ou̯/ in words ending in a single consonant'
    )

    # /a/ > /ɑ/ before /s/ in tonic and pretonic syllables
    word.multisub(
        patterns=['ˈas', 'as(?=.*ˈ)'],
        repls=['ˈɑs', 'ɑs'],
        description='/a/ > /ɑ/ before /s/'
    )

    # Final obstruent devoicing
    word.transform(finalDevoicing, phones=['b', 'd', 'ɡ', 'ʣ', 'ʤ', 'v', 'ð', 'z', 'ʒ'], description='Final obstruent devoicing')

    # /jʦ, jʣ/ > /js, jz/
    word.multisub(
        patterns=[r'(j|i̯)ʦ', r'(j|i̯)ʣ'],
        repls=[r'\1s', r'\1z'],
        description='/jʦ, jʣ/ > /js, jz/'
    )
    if word.in_region(Wallonia):
        # /js, jz/ > /jʃ, jʒ/
        word.multisub(
            patterns=[r'(j|i̯)s', r'(j|i̯)z'],
            repls=[r'\1ʃ', r'\1ʒ'],
            description='/js, jz/ > /jʃ, jʒ/'
        )

    # Loss of unstressed post-tonic /o/ (usually from Latin accusative plural /osː/) (unsure of timing/placement)
    word.sub(r'(ˈ.+)o', r'\1', description='Loss of unstressed post-tonic /o/')

    # /ɲs, ʎs/ > /ɲts, ʎts/ # e.g. yeux
    word.sub('(?<=[ɲʎ])s', 'ʦ', description='/t/ epenthesis between /ɲ, ʎ/ and /s/')

    # /a, e/ > /aj, ej/ before single nasals, unless preceded by palatal or glide
    word.sub(r'(?<![jʎɲʃʒʧʤʣʦw])ˈ([ae)])(?=[mn][^mn]?.*$)', r'ˈ\1j', exception=[r'j[mn][mn]'], description='/a, e/ > /aj, ej/ before single nasals, unless preceded by palatal or glide')

    # /u/ > /uj/ before /nC/
    word.sub('(?<![jʎɲʃʒʧʤʣʦ])ˈu(?=n[^ˈaeɛəioɔuy])', 'ˈuj', description='/u/ > /uj/ before /nC/')

    # /ɲ, ʎ/ depalatalize to /(j)n, l/ in syllable coda
    word.multisub(
        patterns=[r'(^.*jˈ?[aeɛəioɔu].*)ɲ(.*)$', r'(^.*[aeɛəioɔu].*)ɲ(.*)$', r'(^.*[aeɛəioɔu].*)ʎ(.+)$'],
        repls=[r'\1n\2', r'\1jn\2', r'\1l\2'],
        syl_type='CLOSED',
        description='/ɲ, ʎ/ depalatalize to /(j)n, l/ in syllable coda'
    )

    # /u/ > /uj/ before /NC/ (needed for <point> but unsure still)
    word.sub('u(?=[mnɲŋ][^ˈaeɛəioɔuy]($|[ˈaeɛəioɔuy]))', 'uj', description='/u/ > /uj/ before /NC/', uncertain=True)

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
        repls=['ã', 'ẽ', 'ɛ̃', 'õ', 'õ', 'ĩ', 'ũ', 'ỹ'],
        description='Vowel nasalization'
    )

    # /ae̯/ > /ɛ/
    word.sub('ae̯', 'ɛ', description='/ae̯/ > /ɛ/')

    # Loss of /s, z/ before another consonant (passing first through /h/), lengthens preceding vowel
    # /s, z/ > /h/ > /ː/
    if not word.in_region(Wallonia):
        word.sub('(?<=[aɑeɛəioɔuy])[sz](?=[^ˈaɑeɛəioɔuys])', 'h', description='Pre-consonantal /s, z/ debuccalize to /h/')
        word.sub('(?<=[aɑeɛəioɔuy])h(?=[^ˈaɑeɛəioɔuy])', 'ː', description='Loss of pre-consonantal /h/, lengthens preceding vowel')

    return word

def Oil2FrancoProvencal(word: Reflex, **kwargs):
    word.set_stage('Franco-Provençal')

    # De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʤ', 's', 'z', 'ʃ', 'ʒ', 'f', 'v', 'm', 'n', 'ɲ', 'l', 'r'], description='De-geminate consonants')

    # Hiatus resolution
    word.set_rule(
        patterns=[
            r'([eɛ])(ˈ[eɛ])',
            'ˈoa',
            'eːˈi'
            ],
        repls=[r'\2',
               'ˈova',
               'ˈej'],
        description='Hiatus resolution'
    )
    
    # Stressed /a/ lengthens before /r, l/
    word.sub('ˈa(?=[rl])', 'ˈaː', description='Stressed /a/ lengthens before /r, l/')

    # /oj, ɔj/ > /we, wɛ/
    word.multisub(
        patterns=[r'(ˈ)?oj', r'(ˈ)?ɔj'],
        repls=[r'w\1e', r'w\1ɛ'],
        description='/oj, ɔj/ > /we, wɛ/'
    )
    # /wɔ/ > /wɛ/ in closed syllables
    word.sub_syl('wˈ[ɔo](?![̃r])', 'wˈe', syl_type='CLOSED', description='/wɔ/ > /we/ in closed syllables')
    # /wo/ simplifies to /oː/ elsewhere
    word.sub('wˈo(?![̃ː])', 'ˈoː', description='/wo/ simplifies to /oː/') 

    # Loss of remaining palatal and velar fricatives
    word.sub('[ɣxç]', '', description='Loss of velar fricatives /ɣ, x, ç/')

    # Postvocalic final /r/ deleted
    word.sub_nsyl(rf'([{VOWELS}]ː?)r$', r'\1', n_syl=1, op='>', description='Postvocalic final /r/ deleted')

    # Loss of dental fricatives  /θ, ð/ in intervocalic and final position with compensatory lengthening
    word.multisub(
        patterns=[rf'([{VOWELS}])ː?[θð]', rf'([jw])[θð]'],
        repls=[r'\1ː', r'\1'],
        description='Loss of postvocalic dental fricatives /θ, ð/ with compensatory lengthening'
    )

    # Cluster reduction
    word.multisub(
        patterns=['[ðθ]?r[ðθ]?'],
        repls=['r'],
        description='Cluster reduction'
    )

    # Hiatus resolution
    word.sub(rf'[{VOWELS}]ː?(ˈ[{VOWELS}])', r'\1', description='Hiatus resolution')

    # /ʦ, ʣ, ʧ, ʤ/ > /s̪, z̪, ʃ, ʒ/
    word.multisub(
        patterns=['ʦ', 'ʣ|dz', 'ʧ', 'ʤ'],
        repls=['s', 'z', 'ʃ', 'ʒ'],
        description='Spirantization: /ʦ, ʣ, ʧ, ʤ/ > /s, z, ʃ, ʒ/'
    ) # dental?

    word.set_rule(
        patterns=[r'(ˈ)?yj', r'(ˈ)?uj', r'(ˈ)?ỹj'],
        repls=[r'w\1i', r'w\1i', r'w\1ĩ'],
        description='Rising diphthongs emerge: /yj, ỹj, uj, ũj/ > /ɥi, ɥĩ, wĩ/'
    )

    # /ũ/ > /ɔ̃/
    word.sub('ũ', 'ɔ̃')

    # /u/ > /y/ (except before a nasal + consonant)
    word.sub('u(?!̃?j?[mnɲŋ][^ˈaeɛəioɔuymnɲŋ]|̯)', 'y', description='/u/ > /y/')

    # /ɔː/ > /uː/
    word.sub('ɔː', 'uː')

    # /aj/ > /ɛ/
    word.sub(rf'a(̃)?(ː)?j(?!ʎ)(?=[{CONSONANTS}]|$)', r'ɛ\1\2', description='/aj/ > /ɛ/')

    # Denasalization of nasal vowels in open syllables
    word.sub_syl('̃', '', syl_type='OPEN', description='Denasalization of nasal vowels in open syllables')

    # Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/
    word.sub(r'(̃j?)[nmɲŋ]', r'\1', description='Loss of nasal consonants after nasalized vowels: /ṼN/ > /Ṽ/')

    # Unstressed /ej/ > /eː/ (uncertain)
    word.sub(r'(?<!ˈ)e(̃)?j', r'e\1ː', uncertain=True, description='Unstressed /ej/ > /eː/')

    # (most?/some dialects) /pʎ, bʎ/ > /pl, bl/ (but not /fʎ, kʎ, ɡʎ/)
    word.sub(r'([pb])ʎ', r'\1l', description='/pʎ, bʎ/ > /pl, bl/') 

    # /ã/ > /ɑ̃/
    word.sub('ã', 'ɑ̃')
    # /aː/ > /ɑː/
    word.sub('aː', 'ɑː')

    # /ũ, uN/ > /õ, oN/ > /ɔ̃, ɔN/
    word.sub('ˈu(?=[̃mnɲŋ])', 'ˈɔ', description='/ũ, uN/ > /õ, oN/ > /ɔ̃, ɔN/')

    # /õj, ɔ̃j/ > /wɛ̃/
    word.sub('ˈ[oɔ]̃j', 'wˈɛ̃', description='/õj, ɔ̃j/ > /wɛ̃/')

    # /ej, ij/ > /eː, iː/
    word.sub(rf'e(i̯|j)(?=$|[{CONSONANTS}])', 'eː', description='/ei̯/ > /eː/')
    word.sub(rf'ij(?=$|[{CONSONANTS}])', 'iː', description='/ij/ > /iː/')

    # /ẽ, ɛ̃/ merged as /ɛ̃/
    word.sub('ẽː?', 'ɛ̃', description='/ẽ(ː), ɛ̃/ merged as /ɛ̃/')
    # /jɛ̃/ > /ĩ/ following palatals
    word.sub(r'(?<=[ʃɲʎ])j(ˈ)?ɛ̃', r'\1ĩ', description='/jɛ̃/ > /ĩ/ following palatals')

    # Unstressed /e/ reduces to /ə/ everywhere
    word.set_rule(patterns=['(?<!ˈ)e(?!ː)'], repls=['ə'], description='Unstressed /e/ reduces to /ə/')
    # Reversal of /e/ and /ɛ/ (similar to Catalan)
    word.multisub(
        patterns=[r'(.+)ˈe(?![j̃l]|$)',
                  'ɛ(?![wŋ̃r])',
                  'ˈə'
                  ],
        repls=[r'\1ˈə', 'e', 'ˈɛ'],
        description='Reversal of /e/ and /ɛ/'
    )

    # Long vowels /eː, iː, uː/ shortened
    word.sub(r'([eiuy])ː', r'\1', description='Long vowels /eː, iː, uː, yː/ shortened')

    # Stressed /a(ː)l, ɔ(ː)l/ > /oː/ before another consonant
    word.sub(fr'ˈ[aɑɔ]ː?l(?=[{CONSONANTS}])', 'ˈoː', description='Stressed /a(ː)l, ɔ(ː)l/ > /oː/ before another consonant')

    # /ou̯/ > /ɔ/ (in some dialects /ø/)
    word.sub('ou̯', 'ɔ')

    # /ɔ/ > /o/ before /r/
    word.sub('ɔ(?=r)', 'o', description='/ɔ/ > /o/ before /r/')

    # Unstressed /a, e, ə/ raise to /i/ adjacent to palatal
    word.sub('([ʃʒʎɲj])[aeə]', r'\1i', description='Unstressed /a, e, ə/ raises to /i/ when preceded by palatal')

    # Intervocalic /r/ > /ʒ/ > /ð/
    word.sub(rf'([{VOWELS}]ː?)[rʁ]+(?=ˈ?[{VOWELS}])', r'\1ʒ', description='Intervocalic /r/ assibilates to /ʒ/')
    # /ʒ/ > /ð/
    word.sub('ʒ', 'ð')

    # Short /o/ > /ɔ/ (except preceding /r/)
    word.sub('o(?![ːrʁð])', 'ɔ', description='Short /o/ > /ɔ/')

    # /r/ > /ʁ/
    word.sub('r+', 'ʁ', description='/r/ > /ʁ/')

    # Loss of many final consonants
    word.multisub(
        patterns=['[pbftdkɡsz]?s?$', r'([rʁ])[mnpbtdkɡsz]s?$'],
        repls=['', r'\1'],
        description='Loss of many final consonants'
    )

    # Unstressed final /o, e/ reduce to /ə/
    word.sub('(?<!ˈ)[oe]$', 'ə', description='Unstressed final /o, e/ reduce to /ə/')
    
    # Final /ʎ/ > /j/
    word.sub('ʎ$', 'j', description='Final /ʎ/ > /j/')

    return word


def Oil2OldFrench(word: Reflex, **kwargs):

    # EARLY OLD FRENCH
    word.set_stage('Early Old French')

    # OLD FRENCH, c. 1100
    word.set_stage('Old French')

    # Tautosyllabic vowel + glide sequences coalesce to diphthongs
    word.set_rule(
        patterns=[fr'([{VOWELS}]̃?ː?)j', fr'([{VOWELS}]̃?ː?)w'],
        repls=[r'\1i̯', r'\1u̯'],
        # syl_type='CLOSED',
        # coda_glide_as_open=False,
        id='diphthong coalescence',
        description='Tautosyllabic vowel + glide sequences coalesce to diphthongs'
    )

    # Nasal vowel shifts in stressed, late closed syllables (Vulgar Latin: CˈVCV, Gallo-Romance: CˈVC) unless preceded by palatal sonorant
    word.multisub(
        patterns=[
            r'(?<![jʎɲ])ˈ[eɛ]̃(?=[ptkbdɡʦʣʧʤfvθðszʃʒlʎrmnɲ]($|[^ˈaeɛəioɔuyn]))',
        ],
        repls=[r'ˈã'],
        syl_type='CLOSED',
        use_context=True,
        description='Nasal vowel shifts in stressed, late closed syllables: /Cɛ̃C, CẽC/ > /CãC/'
    )

    # De-geminate consonants
    word.transform(degeminate, phones=['p', 't', 'k', 'b', 'd', 'ɡ', 'ʦ', 'ʣ', 'ʤ', 's', 'z', 'ʃ', 'ʒ', 'f', 'v', 'm', 'n', 'ɲ', 'l', 'r'], description='De-geminate consonants')

    # /ũi̯/ merged with /õi̯/
    word.sub('ũi̯', 'õi̯', description='/ũi̯/ merged with /õi̯/')
    # /u/ > /y/ (except before a nasal + consonant)
    word.sub('u(?!̃?j?[mnɲŋ][^ˈaeɛəioɔuymnɲŋ]|̯)', 'y', description='/u/ > /y/')

    # /ɡ/ > /ɣ/ between high(-mid) front vowels
    word.sub('(?<=[iyeɛ])ɡ(?=ˈ?[iyeɛ])', 'ɣ', description='/ɡ/ > /ɣ/ between high(-mid) front vowels')

    # /aː/ > /ɛː/ (not before nasals or palatals)
    word.sub('aː(?![mnɲʎj]|.ʲ)', 'ɛː')

    # Lenition of pre-consonantal /ð, ɣ/ > /j/
    word.sub(r'(?<=[aeɛəioɔuy])[ðɣ](?=[^ˈaeɛəioɔuy]([aeɛəioɔuy]|$))', 'j',
             exception=['jˈ?[aeɛəioɔuy]j'], description='Lenition of pre-consonantal /ð, ɣ/ > /j/')

    # Loss of dental fricatives /θ, ð/
    word.multisub(
        patterns=[
            'a(?=[θð]ˈ[aeɛioɔuy])',  # where this results in /aV/, /a/ > /ə/ (unless the following vowel is itself /ə/)
            'jˈ?e(?=[θð][aeɛəioɔuy])', # /jeV/ resulting from deleted dental > /ejV/ (unsure but seems to work, e.g. soie)
            r'[eɛ][θð](ˈ?[eɛ])',
            '[θð]'], # deleted elsewhere
        repls=['ə', 'ej', r'\1', ''],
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
    word.sub_nsyl(r'(?<!j)(ˈ)?ar$', r'\1er', n_syl=1, op='>', description='/ar/ > /er/ in polysyllabic words')

    # /a/ > /ɛ/ after palatals in countertonic (unstressed) open syllables, not immediately followed by another vowel
    word.sub_syl(r'^([ʃʒʧʤ])a(?![ˈaeɛioɔuy])', r'\1ɛ', syl_type='OPEN', use_context=True, illegal_coda=['f', 'v'], description='/a/ > /ɛ/ after palatals in countertonic open syllables')

    # /ɛ/ raised to /e/ before schwa
    word.sub('ɛə', 'eə', description='/ɛ/ raised to /e/ before schwa')

    # /ii̯/ > /ei̯/
    word.sub(r'i(ː)?i̯', r'e\1i̯', description='Lowering of /i/ to /e/ before /j~i̯/', uncertain=True)

    # Resulting hiatus of double vowels simplified
    word.sub(r'([aeɛioɔuy])ˈ?\1', r'\1', description='Simplification of double vowels in hiatus')

    # Insertion of /v/ to break hiatus when V1 is (back) rounded (before other vowels too?)
    word.sub(r'([oɔu])(ˈ?[eɛ])', r'\1v\2', description='Insertion of /v/ to break hiatus when first vowel is rounded')

    # /ei̯/ > /oi̯/ (not before /ʎ/, e.g. <oreille>)
    word.sub('ei̯(?!ʎ)', 'oi̯', description='/ei̯/ > /oi̯/')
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

    # Stressed /a/ > /e/ in open syllables not followed by a palatal
    word.sub('ˈa(?=([^̃jʧʤʣʦɲʎ][ˈaeɛəiouy]|$))', 'ˈe', description='Stressed /a/ > /e/ in open syllables not followed by a palatal')

    # Unstressed /e/ > /ə/ (except before a palatal or /r/?)
    # nasalization lost
    word.sub_syl('(?<!ˈ)[eɛ]̃?(?![ːʧʤʦʣjʎɲ]|(r[^ˈaɑeɛəioɔuy])|i̯)', 'ə', syl_type='ALL', use_context=True, description='Unstressed /e/ > /ə/')

    return word

def Old2LateOldFrench(word: Reflex, **kwargs):
    # LATE OLD FRENCH, c. 1250–1300
    word.set_stage('Late Old French')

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
            patterns=[r'(ˈ?)yi̯', r'(ˈ?)ui̯', r'(ˈ?)ỹi̯', r'(ˈ?)õi̯'],
            repls=[r'ɥ\1i', r'w\1i', r'ɥ\1ĩ', r'w\1ĩ'],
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
            rf'ə(ˈ[{VOWELS}]̃?)',
            rf'ə([{VOWELS}]̃?)(?!̯[^ˈ{VOWELS}])',
        ],
        repls=[
            r'\1j\2a',
            r'\1ː',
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

    # Final /r/ deleted after /e/ in polysyllabic words
    word.sub_nsyl('(?<=e)r$', '', n_syl=1, op='>', description='Final /r/ deleted after /e/ in polysyllabic words')

    # /e/ > /ɛ/ in closed syllables
    # NB: not when nasal, nor before /s/ (e.g. <chez>, <nez>)
    word.sub_syl('e(?!̃|s)', 'ɛ', syl_type='CLOSED', description='/e/ > /ɛ/ in closed syllables')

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

    # /ẽ, ɛ̃/ > /ɑ̃/ in (early) closed syllables
    # word.sub('[eɛ]̃(?=[ptkbdɡfvszʃʒnmŋlʎrjw])', 'ɑ̃', description='/ẽ, ɛ̃/ > /ɑ̃/ in (early) closed syllables')
    word.sub(r'[eɛ]̃([^ˈaeɛəioɔuy])(?=[ˈaeɛəioɔuy]|$)', r'ɑ̃\1', description='/ẽ, ɛ̃/ > /ɑ̃/ in (early) closed syllables')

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


OldFrench = Lect(
    name = "Old French",
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, OilArpitan, Oil2OldFrench] # TODO: rethink status of Oil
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
    ancestor = GalloRoman,
    innovations = [GalloRhaetian, OilArpitan, Oil2FrancoProvencal] # TODO: rethink status of Oil
)
