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

def map_concept_to_dto(concept: str, trace: dict) -> ConceptDto:
    return ConceptDto(
        concept=concept,
        etymonPhon=trace["etymonPhon"],
        hyp=trace["hyp"],
        stages=[
            map_stage_to_dto(key, trace) for key, trace in trace.get("stages", {}).items()
        ]
    )

def map_ancestor_to_dto(lect: str, trace: dict) -> AncestorDto:
    return AncestorDto(
        name=lect,
        concepts=[
            map_concept_to_dto(key, concept_trace) for key, concept_trace in trace.items()
        ]
    )

def map_trace_to_dto(lect: str, trace: dict) -> ReconstructionResultDto:
    return ReconstructionResultDto(
        name=lect,
        ancestors=[
            map_ancestor_to_dto(key, trace) for key, trace in trace.items()
        ]
    )

def map_raw_traces_to_dto(raw_traces: dict) -> ReconstructionsDto:
    return ReconstructionsDto(
        reconstructions=[
            map_trace_to_dto(key, trace) for key, trace in raw_traces.items()
        ]
    )
