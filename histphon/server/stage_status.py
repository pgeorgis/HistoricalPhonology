import dataclasses
import datetime
from typing import TypedDict

import httpx

from histphon.reconstruction import Lect
from histphon.server.config import get_peer_url
from histphon.server.reconstruction_cache import (
    get_cached,
    get_committed_cache_key,
    get_local_cache_key,
    get_staged_cache_key,
)
from histphon.server.utils import get_dataset_test_params
from histphon.test_reconstruction import Args, parse_ancestral_tree, run_test


class ConceptJson(TypedDict):
    concept: str
    oldestEtymon: str
    hyp: str
    distance: int


class AncestorJson(TypedDict):
    name: str
    accuracy: float
    correct_concepts: list[ConceptJson]
    incorrect_concepts: list[ConceptJson]


class ReconstructionResultJson(TypedDict):
    name: str
    ancestors: list[AncestorJson]


class ReconstructionsJson(TypedDict):
    reconstructions: list[ReconstructionResultJson]


LanguageIndex = dict[str, dict[str, AncestorJson]]


@dataclasses.dataclass(frozen=True)
class DirectionStatusDto:
    eligible: bool
    reasons: list[str]


@dataclasses.dataclass(frozen=True)
class StageStatusDto:
    local_to_staged: DirectionStatusDto
    staged_to_committed: DirectionStatusDto


def get_tips(dataset: str) -> dict[str, Lect]:
    tree, _ = get_dataset_test_params(dataset)
    _, tips, _ = parse_ancestral_tree(tree)
    return tips


def get_descendant_closure(tree: dict, lect: str) -> set[str]:
    ancestor_keys, tips, _ = parse_ancestral_tree(tree)
    if lect not in tips:
        raise ValueError(f"Lect '{lect}' not found in this dataset.")
    return {lect} | ancestor_keys.get(lect, set())


def _run_local_reconstruction(dataset: str) -> ReconstructionsJson:
    tree, data_path = get_dataset_test_params(dataset)
    test_results = run_test(
        Args(file=data_path, langs=None, log_to_file=False),
        ancestral_tree=tree,
    )
    from histphon.server.mapper import map_raw_traces_to_dto
    dto = map_raw_traces_to_dto(test_results, dataset, datetime.datetime.now())
    return dataclasses.asdict(dto)  # type: ignore[return-value]


def _fetch_peer_reconstruction(version: str, dataset: str) -> ReconstructionsJson:
    url = f"{get_peer_url(version)}/api/datasets/{dataset}/reconstruction"
    response = httpx.get(url, timeout=180.0)
    response.raise_for_status()
    return response.json()


def fetch_local_reconstruction(dataset: str) -> ReconstructionsJson:
    return get_cached('local', dataset, get_local_cache_key(dataset), lambda: _run_local_reconstruction(dataset))


def fetch_peer_reconstruction(version: str, dataset: str) -> ReconstructionsJson:
    cache_key = get_staged_cache_key() if version == 'staged' else get_committed_cache_key()
    return get_cached(version, dataset, cache_key, lambda: _fetch_peer_reconstruction(version, dataset))


def index_by_language(data: ReconstructionsJson) -> LanguageIndex:
    index: LanguageIndex = {}
    for result in data['reconstructions']:
        index[result['name']] = {ancestor['name']: ancestor for ancestor in result['ancestors']}
    return index


def _concept_forms(ancestor: AncestorJson) -> dict[tuple[str, str], str]:
    forms: dict[tuple[str, str], str] = {}
    for concept in ancestor['correct_concepts'] + ancestor['incorrect_concepts']:
        forms[(concept['concept'], concept['oldestEtymon'])] = concept['hyp']
    return forms


def _concept_correctness(ancestor: AncestorJson) -> dict[tuple[str, str], bool]:
    correctness: dict[tuple[str, str], bool] = {}
    for concept in ancestor['correct_concepts']:
        correctness[(concept['concept'], concept['oldestEtymon'])] = True
    for concept in ancestor['incorrect_concepts']:
        correctness[(concept['concept'], concept['oldestEtymon'])] = False
    return correctness


def _language_unchanged(language: str, source_index: LanguageIndex, target_index: LanguageIndex) -> bool:
    source_scenarios = source_index.get(language, {})
    target_scenarios = target_index.get(language, {})
    if set(source_scenarios) != set(target_scenarios):
        return False
    return all(
        _concept_forms(source_scenarios[name]) == _concept_forms(target_scenarios[name])
        for name in source_scenarios
    )


def _closure_language_improved(language: str, source_index: LanguageIndex, target_index: LanguageIndex) -> bool:
    """True if every ancestor scenario for `language` strictly improves with no concept regression."""
    target_scenarios = target_index.get(language, {})
    source_scenarios = source_index.get(language, {})
    if set(target_scenarios) - set(source_scenarios):
        return False  # a scenario present in target is missing from source: can't confirm improvement
    for name, target_ancestor in target_scenarios.items():
        source_ancestor = source_scenarios[name]
        if source_ancestor['accuracy'] <= target_ancestor['accuracy']:
            return False
        target_correctness = _concept_correctness(target_ancestor)
        source_correctness = _concept_correctness(source_ancestor)
        for key, was_correct in target_correctness.items():
            if was_correct and source_correctness.get(key) is False:
                return False
    return True


def evaluate_direction(closure: set[str], source_index: LanguageIndex, target_index: LanguageIndex) -> DirectionStatusDto:
    all_languages = set(source_index) | set(target_index)
    reasons: list[str] = []

    for language in sorted(all_languages - closure):
        if not _language_unchanged(language, source_index, target_index):
            reasons.append(
                f"'{language}' is affected by this change but is not a descendant of the selected language.",
            )

    for language in sorted(closure):
        if not _closure_language_improved(language, source_index, target_index):
            reasons.append(f"'{language}' does not strictly improve without regressing any concept.")

    return DirectionStatusDto(eligible=len(reasons) == 0, reasons=reasons)


def compute_stage_status(dataset: str, lect: str) -> StageStatusDto:
    tree, _ = get_dataset_test_params(dataset)
    closure = get_descendant_closure(tree, lect)

    local_index = index_by_language(fetch_local_reconstruction(dataset))
    staged_index = index_by_language(fetch_peer_reconstruction('staged', dataset))
    committed_index = index_by_language(fetch_peer_reconstruction('committed', dataset))

    return StageStatusDto(
        local_to_staged=evaluate_direction(closure, local_index, staged_index),
        staged_to_committed=evaluate_direction(closure, staged_index, committed_index),
    )
