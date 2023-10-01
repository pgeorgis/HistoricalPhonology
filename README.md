# HistoricalPhonology


## Table of Contents
* [Introduction](#introduction)
* [Setup](#setup)

# Introduction
This package introduces a number of tools for reconstructing, tracing, and testing historical sound changes from an ancestral variety to one or more daughter languages or dialects. 

These tools operate on phonetic transcriptions of words transcribed in the International Phonetic Alphabet (IPA). Sound changes are defined as regular expression transformations that are grouped into stages of linguistic evolution, associated with a phylogenetic innovation or regional feature, which are then applied in sequence and/or as recurring rules or constraints.

These tools can be used by linguists to:
- Validate proposed sound changes on large sets of lexical data
- Validate reconstructed or historical word forms
- Trace the phonological history of individual word forms
- Validate phylogenetic groupings on the basis of shared sound changes
- Automatically reconstruct intermediate (possibly unattested) historical varieties
- Identify irregular or borrowed forms
- Identify errors or inconsistencies in IPA transcriptions

Four example datasets with sound changes are included:
- Romance, with Latin as the ancestral variety
- Slavic, with Proto-Slavic as the ancestral variety
- Germanic, with Proto-Germanic as the ancestral variety
- Sinosphere (Sinitic + Sino-Korean, Sino-Japanese, and Sino-Vietnamese), with Classical Chinese as the ancestral variety

# Setup 
When setting up for the first time, please create and activate the virtual environment (venv) and install required packages. After the initial set up, only activation of the venv is required. 

- Create the virtual environment:

`python3 -m venv venv`

- Activate virtual environment:

`source venv/bin/activate`

- Install required packages:

`venv/bin/pip3 install -r requirements.txt`
