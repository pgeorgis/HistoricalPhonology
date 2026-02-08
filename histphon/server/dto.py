import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class LectsDto:
    lects: list[str]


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
    hyp: str
    stages: list[StageDto]


@dataclass(frozen=True)
class AncestorDto:
    name: str
    concepts: list[ConceptDto]


@dataclass(frozen=True)
class ReconstructionResultDto:
    name: str
    ancestors: list[AncestorDto]


@dataclass(frozen=True)
class ReconstructionsDto:
    context_hash: str
    dataset: str
    start_time: datetime.datetime
    end_time: datetime.datetime
    reconstructions: list[ReconstructionResultDto]
