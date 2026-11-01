import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class LectsDto:
    lects: list[str]


@dataclass(frozen=True)
class ConceptsDto:
    concepts: list[str]


@dataclass(frozen=True)
class FingerprintsDto:
    fingerprints: dict[str, str]


@dataclass(frozen=True)
class DatasetsDto:
    datasets: list[str]


@dataclass(frozen=True)
class RuleApplicationDto:
    old: str
    new: str
    description: str


@dataclass(frozen=True)
class StageDto:
    name: str
    rules: list[RuleApplicationDto]


@dataclass(frozen=True)
class ConceptDto:
    concept: str
    etymonPhon: str
    etymonOrth: str
    oldestEtymon: str
    hyp: str
    orthRefs: list[str]
    phonRefs: list[str]
    stages: list[StageDto]
    changes: int
    distance: int
    morphology: str = ""


@dataclass(frozen=True)
class AncestorDto:
    name: str
    accuracy: float
    average_changes: float
    incorrect_concepts: list[ConceptDto]
    correct_concepts: list[ConceptDto]


@dataclass(frozen=True)
class ReconstructionResultDto:
    name: str
    ancestors: list[AncestorDto]
    # Changes whenever anything this lect's reconstruction depends on changes (see fingerprints.py)
    fingerprint: str = ""


@dataclass(frozen=True)
class ReconstructionsDto:
    dataset: str
    start_time: datetime.datetime
    end_time: datetime.datetime
    stages: list[str]
    reconstructions: list[ReconstructionResultDto]
