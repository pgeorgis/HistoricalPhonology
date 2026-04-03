from datasets.Romance.transforms.ItaloDalmatian.ItaloDalmatian import ProtoItaloDalmatian
from histphon.constants import CONSONANTS, VOWELS
from histphon.reconstruction import Lect
from phonUtils.phonUtils.phonTransforms import (degeminate,
                                                unstressedVowelReduction)


def toDalmatian(word, regions=[], **kwargs):
    word.set_stage("Dalmatian")
    
    # /ɪ, ʊ/ merge with /ɛ, ʊ/
    word.sub("ɪ", "ɛ", description="/ɪ/ merges with /ɛ/", uncertain=True)
    word.sub("ʊ", "o", description="/ʊ/ merges with /o/", uncertain=True)
    
    # /au̯/ reanalized as /aw/
    word.sub('au̯', 'aw')

    # /ʎ/ merged with /l/ except intervocalically
    word.sub("ʎ", "l", exception=[rf"[{VOWELS}]lˈ?[{VOWELS}]"], description="/ʎ/ merged with /l/ except intervocalically")
    
    # Stressed /ɛ/ diphthongizes to /je/ except after liquids
    word.sub("(?<![rl])ˈɛ", "jˈe", description="Stressed /ɛ/ diphthongizes to /je/")
    # Stressed /ɔ/ diphthongizes to /wa/ except before nasals
    word.sub("ˈɔ(?![mnɲŋ])", "wˈe", description="Stressed /ɔ/ diphthongizes to /we/")
    
    # Unstressed /ɛ, ɔ/ > /e, o/
    word.transform(unstressedVowelReduction, vowels=['ɛ', 'ɔ'], reduced=['e', 'o'], description='Unstressed /ɛ, ɔ/ > /e, o/')
    
    # Loss of final /e/ 
    word.sub("(?<!ˈ)e$", "", description="Loss of final /e/")
    
    # Stressed /u/ > /oj/
    word.sub("ˈu(?=[mnɲŋ])", "ˈoj", description="Stressed /u/ > /oj/ before nasals")
    # Stressed /a, ɔ/ > /u/ before nasals and /r/
    word.sub("ˈ[aɔ](?=[mnɲŋr])", "ˈu", description="Stressed /a, ɔ/ > /u/ before nasals and /r/")
    # Stressed /a/ > /wa/ before /l/ except following labials
    word.sub("(?<![bfvw])ˈa(?=l)", "wˈa", description="Stressed /a/ > /wa/ before /l/")
    # Stressed /e/ > /ej/ before /n/ in open syllables
    word.sub_syl("ˈe(?=[mnɲŋr].)", "ˈej", 
                 syl_type="OPEN", use_context=True, 
                 description="Stressed /a/ > /u/ before nasals and /r/")
    
    # Stressed /e, ɛ/ > /a/
    word.sub("ˈ[eɛ]", "ˈa", description="Stressed /e, ɛ/ > /a/")
    
    # /j/ epenthesis before stressed initial vowels
    word.sub(rf'^(?=ˈ[{VOWELS}])', 'j', description='/j/ epenthesis before stressed initial vowels')

    # Stressed /o/ diphthongizes to /aw/
    word.sub("ˈo(?!j)", "ˈaw", description="Stressed /o/ diphthongizes to /aw/")

    # Unstressed /aw/ > /o/ or /u/
    word.sub('(?<!ˈ)aw', 'o', description='Unstressed /aw/ > /u/', uncertain=True)
    
    # Stressed /i/ diphthongizes to /aj/
    word.sub("ˈi", "ˈaj", description="Stressed /i/ diphthongizes to /aj/")
    
    # /ʃ/ merges with /s/
    word.sub("ʃ", "s", description="/ʃ/ merges with /s/")
    
    # Degemination of consonants
    word.transform(degeminate, phones=list(CONSONANTS), description='Degemination of consonants')

    # Loss of final /o/ except where it causes illegal final clusters
    word.sub("(?<!ˈ)o$", "",
             exception=[rf"[{CONSONANTS}][{CONSONANTS}][{CONSONANTS}]$",
                        rf"[^{VOWELS}mnŋlrjw][{CONSONANTS}]$"
                        ],
             description="Loss of final /o/")

    
    # /n/ > /ŋ/ word finally
    word.sub('n$', 'ŋ', description='/n/ > /ŋ/ word finally')
    
    return word

Dalmatian = Lect(
    name = "Dalmatian",
    ancestor = ProtoItaloDalmatian,
    innovations = [toDalmatian]
    # not part of Italy region
)
