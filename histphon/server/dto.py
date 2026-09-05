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
    etymonOrth: str
    oldestEtymon: str
    hyp: str
    orthRefs: list[str]
    phonRefs: list[str]
    stages: list[StageDto]
    changes: int
    distance: int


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


@dataclass(frozen=True)
class ReconstructionsDto:
    context_hash: str
    dataset: str
    start_time: datetime.datetime
    end_time: datetime.datetime
    stages: list[str]
    reconstructions: list[ReconstructionResultDto]

@dataclass(frozen=True)
class StatusDto:
    context_hash: str


@dataclass(frozen=True)
class CommitRequestDto:
    message: str


@dataclass(frozen=True)
class ActionAcceptedDto:
    accepted: bool
