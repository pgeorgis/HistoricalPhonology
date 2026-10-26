import datetime

from histphon.server.dto import (ReconstructionResultDto,
                                 ReconstructionsDto,
                                 AncestorDto,
                                 ConceptDto,
                                 StageDto,
                                 RuleApplicationDto)


def map_stage_to_dto(stage: str, trace: list) -> StageDto:
    return StageDto(
        name=stage,
        rules=[
            RuleApplicationDto(
                old=rule_application["old"],
                new=rule_application["new"],
                description=rule_application["description"]
            ) for rule_application in trace
        ]
    )

def map_concept_to_dto(trace: dict) -> ConceptDto:
    return ConceptDto(
        concept=trace["concept"],
        etymonOrth=trace["etymonOrth"],
        etymonPhon=trace["etymonPhon"],
        oldestEtymon=trace["oldestEtymon"],
        hyp=trace["hyp"],
        orthRefs=trace["orthRefs"],
        phonRefs=list(trace["phonRefs"]),
        stages=[
            map_stage_to_dto(key, trace) for key, trace in trace.get("stages", {}).items()
        ],
        changes=trace["changes"],
        distance=trace.get("distance", 0),
        morphology=trace.get("morphology", ""),
    )

def map_ancestor_to_dto(lect: str, trace: dict) -> AncestorDto:
    summary = trace["summary"]
    return AncestorDto(
        name=lect,
        accuracy=summary["accuracy"],
        average_changes=summary["avg_changes"],
        incorrect_concepts=[
            map_concept_to_dto(concept_trace) for concept_trace in trace['incorrect']
        ],
        correct_concepts=[
            map_concept_to_dto(concept_trace) for concept_trace in trace['correct']
        ],
    )

def map_trace_to_dto(lect: str, trace: dict, fingerprint: str) -> ReconstructionResultDto:
    return ReconstructionResultDto(
        name=lect,
        ancestors=[
            map_ancestor_to_dto(key, trace) for key, trace in trace.items()
        ],
        fingerprint=fingerprint,
    )

def map_raw_traces_to_dto(raw_traces: dict,
                          dataset: str,
                          start_time: datetime.datetime,
                          fingerprints: dict[str, str],
                          ) -> ReconstructionsDto:
    end_time = datetime.datetime.now()
    reconstructions: list[ReconstructionResultDto] = [
        map_trace_to_dto(key, trace, fingerprints.get(key, "")) for key, trace in raw_traces.items()
    ]
    stages: set[str] = set()
    for reconstruction in reconstructions:
        for ancestor in reconstruction.ancestors:
            concepts: list[ConceptDto] = [*ancestor.correct_concepts, *ancestor.incorrect_concepts]
            for concept in concepts:
                for stage in concept.stages:
                    stages.add(stage.name)
    return ReconstructionsDto(
        dataset=dataset,
        start_time=start_time,
        end_time=end_time,
        reconstructions=reconstructions,
        stages=list(stages),
    )
