# HistoricalPhonology

A Python framework for modeling regular sound change. Sound changes are written programmatically as code, run on reconstructed or attested ancestral forms, and the predicted outcomes are checked against real descendant forms. Each derivation is traced step by step.

The repository has two parts:

- **`histphon`**, the framework: an engine for defining lects (languages, dialects, historical stages), chaining their sound changes along a family tree, applying those changes to IPA transcriptions, and testing the results.
- **`datasets`**, worked examples: large derivations for **Romance** (from Latin), **Germanic** (from Proto-Germanic), **Balto-Slavic** (from Proto-Balto-Slavic and Proto-Slavic) and **Sinitic** (from Old and Middle Chinese, including also loanwords into Sino-Xenic).

## Table of Contents

* [Introduction](#introduction)
* [Setup](#setup)
* [Running a reconstruction](#running-a-reconstruction)
  * [Command-line options](#command-line-options)
* [Output: logs and accuracy](#output-logs-and-accuracy)
* [Input data format](#input-data-format)
* [Modeling sound changes](#modeling-sound-changes)
  * [Stages and lects](#stages-and-lects)
  * [Regions and areal changes](#regions-and-areal-changes)
  * [`Reflex` API](#reflex-api)
* [Ancestral tree](#ancestral-tree)
* [Adding a new dataset](#adding-a-new-dataset)
* [Other tools](#other-tools)

## Introduction
This framework provides tools for reconstructing, tracing, and testing historical sound changes from an ancestral variety to one or more daughter languages or dialects. 

These tools operate on phonetic transcriptions of words transcribed in the International Phonetic Alphabet (IPA). Sound changes are defined as regular expression transformations that are grouped into stages of linguistic evolution, associated with a phylogenetic innovation or regional feature, which are then applied in sequence and/or as recurring rules or constraints.

These tools can be used by linguists to:
- Validate proposed sound changes on large lexical datasets
- Validate reconstructed (possibly unattested) or historical word forms against attested descendents and posited sound changes
- Trace the phonological history of individual words
- Validate phylogenetic groupings on the basis of shared sound changes
- Identify irregular forms and loanwords
- Catch errors or inconsistencies in IPA transcriptions

Four example datasets with sound changes are included:
- Romance, with Latin as the ancestor
- Balto-Slavic, with Proto-Balto-Slavic and Proto-Slavic as ancestors
- Germanic, with Proto-Germanic as the ancestor
- Sinosphere (Sinitic + Sino-Korean, Sino-Japanese, and Sino-Vietnamese), with Classical Chinese as the ancestor

## Setup

Dependencies are managed with [uv](https://docs.astral.sh/uv/).

1. Install uv, if not already installed:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   (or `brew install uv`)

2. Clone the repository with its submodule:

   ```bash
   git clone --recurse-submodules https://github.com/pgeorgis/HistoricalPhonology.git
   ```

3. From the project root, run the setup script:

   ```bash
   ./setup.sh
   ```

   Add `--server` to also install the REST API dependencies (FastAPI, uvicorn).

If commands are prefixed with `uv run`, activating the project's virtual environment is unnecessary. To activate it anyway, run `source .venv/bin/activate`.

## Running a reconstruction

Each sample dataset has an entry-point script, `datasets/<Name>/<Name>Reconstruction.py`. Run it from the project root:

```bash
uv run python datasets/Romance/RomanceReconstruction.py
```

With no arguments it derives every word in the dataset's data file for every daughter lect, from every ancestral stage that has its own column in the file. It compares the predictions with the attested forms and writes logs to `datasets/<Name>/test/`.

### Command-line options

| Option | Description |
| --- | --- |
| `-l`, `--langs LANG [LANG ...]` | Only these daughter lects (names as in the data file header / ancestral tree) |
| `-g`, `--group GROUP [GROUP ...]` | Only the lects in a subgroup of the tree, e.g. `"Ibero-Romance"` |
| `-c`, `--concepts C [C ...]` | Only these concepts (case-insensitive) |
| `-w`, `--words FORM [FORM ...]` | Trace the given IPA forms through the selected lects, print the derivations, and exit |
| `-a`, `--ancestor NAME` | With `-w`: the stage to start the derivation from (default: the root) |
| `-f`, `--file PATH` | Use a different input data file |
| `--sep CHAR` | Field separator of the input file (default `,`) |
| `--exclude_irregular` | Skip reflexes marked irregular (`**`) |
| `--exclude_loanwords` | Skip reflexes marked as loanwords (`*>`) |
| `--warn_unused` | Warn about sound changes that do not affect any word |

Examples:

```bash
# Test only Italian and Romanian
uv run python datasets/Romance/RomanceReconstruction.py -l Italian Romanian

# Test the High German branch for a couple of concepts
uv run python datasets/Germanic/GermanicReconstruction.py -g "High German" -c WOLF HEART

# Trace Latin <vetulum> [wˈɛtʊɫʊ̃ː] 'old' through seven daughter languages
uv run python datasets/Romance/RomanceReconstruction.py \
    -l Nuorese Romanian Italian French Catalan "Castilian Spanish" "European Portuguese" \
    -w wˈɛtʊɫʊ̃ː
```

## Output: logs and accuracy

For each tested lect, the run writes `datasets/<Name>/test/<Lect>/`. It contains:

- **`<Lect>_from_<Ancestor>.log`**, one per ancestral starting point, defined by the posited ancestral tree. For example, Standard German is tested from Proto-Germanic, Proto-West Germanic, Old High German and Middle High German. The header gives the accuracy, the average number of changes per word, and the phone inventory of the attested forms. The rest of the file is a full trace of every word.

  A correct prediction is shown as `>Lect: /form/ <orthography> (N changes)`. An incorrect one is shown as `>Lect: */predicted/ - /attested/ <orthography> [-edit distance]`, followed by the trace of how the wrong form came about. Known loanwords are flagged with `[LOANWORD]`, marked with the prefix `*>` in the input data.

- **`incorrect_forms.tsv`**: a table of every incorrectly predicted form, with the concept, ancestor, etymon, expected and actual IPA, and the Levenshtein distance.

## Input data format

Each dataset has a CSV `datasets/<Name>/data/<Name>Reconstruction.csv`, with one row per etymon (a word in a given concept and morphological form):

```
CONCEPT,POS,MORPHOLOGY,Latin,Nuorese,...,Romanian,...,Italian,...,French,...,Catalan,...,Castilian Spanish,...,European Portuguese,...
OLD,ADJ,MASC.SG,vetulum / wˈɛtʊɫʊ̃ː,becru / bˈekɾu,...,vechi / vˈekʲ,...,vecchio / vˈɛkkjo,...,vieil / vi̯ɛj,...,vell / bˈeʎ,...,viejo / bi̯ˈexo,...,velho / vˈɐjʎu,...
OLD,ADJ,MASC.SG,vetulus / wˈɛtʊɫʊs,,...,,...,,...,vieux / vi̯ø,...,,...,,...,,...
```

- **`CONCEPT`** (required): a gloss for the meaning, e.g. `WATER`.
- **`POS`** and **`MORPHOLOGY`** (optional): part-of-speech and morphological tags, joined with `.`, e.g. `NOUN` and `MASC.SG`. They are passed to the sound changes, so changes can be restricted to e.g. verbs or plural forms (see `histphon/constants.py` for the standard tags).
- Any other column the entry-point script lists in `properties=[...]` is also passed to the sound changes as a property of the word, e.g. `ACCENTUAL CLASS` in Balto-Slavic.
- **Every other column is a lect.** Its header must match the lect's label in the [ancestral tree](#ancestral-tree).

Cell markup:

| Markup | Meaning |
| --- | --- |
| `orthography / ipa` | Orthographic form and IPA transcription, separated by ` / ` |
| `a ~ b` | Alternative forms, in both the orthography and the IPA |
| `*form` | Reconstructed (unattested) form, in the orthography |
| `**form` | Irregular reflex; can be excluded with `--exclude_irregular` |
| `*>form` | Loanword; flagged in the logs, can be excluded with `--exclude_loanwords` |
| `-` in IPA | Morpheme boundary; removed before processing |
| `ˈ` | Primary stress, written before the stressed vowel |

IPA is normalised with `phonUtils` before comparison. An empty cell means no reflex.

## Modeling sound changes

### Stages and lects

A **stage** is a function that receives a `Reflex` (an outcome of an ancestral word at a given point in time) and applies one period's sound changes to it:

```python
from histphon.constants import VOWELS
from histphon.reconstruction import Lect, Reflex

def VulgarLatin2ProtoRomance(word: Reflex, regions=[], **kwargs) -> Reflex:
    word.set_stage('Vulgar Latin/Proto-Romance', add_regions=regions)

    word.multisub(
        patterns=['ae̯', 'oe̯'],
        repls=['ɛː', 'eː'],
        description='Monophthongization: /ae̯, oe̯/ > /ɛː, eː/',
    )
    word.sub(r'([aeɛiouy]̃?)ː', r'\1', description='Loss of vowel length distinctions')
    word.sub('h', '', description='/h/ > ø')
    return word
```

A **`Lect`** ties stages into the family tree. It inherits all of its ancestor's stages and adds its own `innovations`:

```python
Latin = Lect(name="Latin")

ProtoRomance = Lect(
    name="Proto-Romance",
    ancestor=Latin,
    innovations=[VulgarLatin2ProtoRomance],
)
```

Calling `ProtoRomance.reflex("wˈɛtʊɫʊ̃ː")` runs the whole chain and returns a `Reflex`. Its `.form` holds the result and `.trace_changes()` returns the derivation. With `start_from="Old French"`, the derivation starts at an intermediate stage: the earlier stages are not applied to the form, but the rules, constraints and properties they set up are still inherited.

A **`Dialect`** is a copy of another lect with different regions or innovations:

```python
OldCastilian = Dialect(OldSpanish, name="Old Castilian", regions=[Castile])
```

### Regions and areal changes

A `Region` is a node in a geographic hierarchy (`datasets/<Name>/transforms/regions.py`):

```python
Italy = Region(name='Italy')
Tuscany = Region(name='Tuscany', macroregions=[Italy])
```

A lect can belong to regions. Its regions are passed down to every ancestral stage, so a shared stage can vary by area:

```python
if not word.in_region(Tuscany):
    ...
```

### `Reflex` API

Methods for writing sound changes. Most take a `description`, which appears in the trace, and `excepted_etyma`, a list of etyma the change skips.

| Method | Purpose |
| --- | --- |
| `sub(pattern, repl)` | Regex substitution on the current form |
| `multisub(patterns, repls)` | Several substitutions applied in order as one change |
| `sub_syl(pattern, repl, syl_type=...)` | Substitute only within a syllable, or within specified syllable types (`OPEN`, `CLOSED`, `STRESSED` or `UNSTRESSED`) |
| `sub_nsyl(pattern, repl, n_syl, op)` | Substitute only in words of a given length in syllables, e.g. `op='>='` |
| `transform(func)` | Apply a custom Python transformation function to the form |
| `if_inhistory(hist_patterns, stage=..., patterns=..., repls=...)` | Change that applies only if an earlier form (optionally at a given stage) matched a given pattern |
| `set_rule(patterns=..., repls=...)` / `modify_rule(id, ...)` / `end_rule(id)` | Persistent rule, re-applied after every later change until ended |
| `add_illegal_sequence(pattern, repl, description)` | Phonotactic constraint: repairs a sequence whenever a later change produces an illegal sequence |
| `add_irregularity(etyma, patterns, repls)` | Sporadic change limited to specific etyma |
| `loan_from(etyma, source, ...)` | Replace the native development with a borrowing from another lect |
| `loan_into(etyma, target_lects)` | Mark a word as borrowed out of this lect at this point, without undergoing further changes (with `@loanword_source`) |
| `change_morph(...)`, `change_gender(old, new)` | Change morphological tags during the derivation |
| `in_region(*regions)`, `is_pos(*tags)`, `is_morph(*tags)` | Conditions for regional, part-of-speech or morphological changes |
| `matches(regex)`, `count_syllables()` | Inspect the current form |

`histphon.constants` provides sound classes as strings for character classes in patterns, e.g. `rf'[{VOWELS}]'`, `CONSONANTS`, `PLOSIVES`, `SONORANTS`, `NASALS`. All patterns are ordinary Python `re` regexes over IPA characters.

## Ancestral tree

Each entry-point script defines `ancestral_tree`: a nested dict that maps the lect labels used in the data file to `Lect` objects and arranges them into subgroups.

```python
ancestral_tree = {
    "name": "Proto-Germanic",                 # root: an ancestor column in the data file
    "descendants": {
        "East Germanic": {                    # a subgroup, selectable with -g
            "Gothic": Gothic,                 # label -> Lect: a tested daughter lect
        },
        "Northwest Germanic": {
            "lect": ProtoNorthWestGermanic,
            "descendants": {
                "North Germanic": {...},
                "West Germanic": {
                    "name": "Proto-West Germanic",
                    "lect": ProtoWestGermanic,
                    "descendants": {
                        "English": {
                            "name": "Old English",        # intermediate ancestor with its own data column
                            "lect": WestSaxonOldEnglish,
                            "descendants": {
                                "name": "Middle English",
                                "lect": MiddleEnglish,
                                "descendants": {
                                    "Standard Southern British English": StandardSouthernBritishEnglish,
                                    "American English": GeneralAmericanEnglish,
                                    "Scots": Scots,
                                    ...
                                },
                            },
                        },
                        "Frisian": {...},
                        "Low German": {...},
                        "Low Franconian": {...},
                        "High German": {...},
                    },
                },
            },
        },
    },
}
```

Proto-Germanic, Proto-West Germanic, Old English and Middle English all have columns in `GermanicReconstruction.csv`. So Scots, for example, is tested from each of those four starting points, and each one gets its own log (`Scots_from_Proto-Germanic.log`, …, `Scots_from_MiddleEnglish.log`). `-g English` selects every lect under the English subgroup.

- `label: Lect` entries are the tips that get tested.
- A dict with `"name"`, optionally `"lect"`, and `"descendants"` is an intermediate ancestor. If its `name` is a column in the data file, its descendants are also tested from that stage, so you get one log per starting point.
- Other dict keys are subgroup labels that `-g/--group` can select.

## Adding a new dataset

1. Create `datasets/<Name>/` with an empty `__init__.py`.
2. Add `datasets/<Name>/data/<Name>Reconstruction.csv` in the [format above](#input-data-format).
3. Write stages and lects in `datasets/<Name>/transforms/`, plus `regions.py` if needed.
4. Create `datasets/<Name>/<Name>Reconstruction.py` that defines `ancestral_tree` and calls the test runner:

   ```python
   import os, sys
   from pathlib import Path
   sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
   from histphon.test_reconstruction import test_reconstruction

   CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
   ancestral_tree = {...}

   if __name__ == "__main__":
       test_reconstruction(
           data_file=os.path.join(CURRENT_DIR, "data/<Name>Reconstruction.csv"),
           outdir=os.path.join(CURRENT_DIR, "test"),
           ancestral_tree=ancestral_tree,
       )
   ```

The REST API finds any dataset that follows this layout (script, `transforms/` and data file named as above) automatically.

## Other tools

- **CLDF export**: `histphon/reconstruction2cldf.py` converts a dataset CSV into a CLDF-style wordlist (`Language_ID`, `Parameter_ID`, `Form`, `Segments`, `Cognate_ID`, `Loan`, …):

  ```bash
  uv run python -m histphon.reconstruction2cldf -f datasets/Romance/data/RomanceReconstruction.csv -o romance_cldf.tsv
  ```
