import datetime
import sys
from contextlib import asynccontextmanager

from fastapi.params import Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException

from .dev_notify import notify_ready
from .paths import root_path, phonUtils_path

sys.path.insert(0, root_path.as_posix())
sys.path.insert(1, phonUtils_path.as_posix())

from histphon.reconstruction import Lect
from histphon.server.dto import ConceptsDto, LectsDto, DatasetsDto, ReconstructionsDto, StatusDto
from histphon.server.mapper import map_raw_traces_to_dto
from histphon.server.utils import get_dataset_concepts, get_dataset_names, get_dataset_test_params, get_context_hash
from histphon.test_reconstruction import run_test, Args


datasets = get_dataset_names(root_path)


@asynccontextmanager
async def lifespan(_: FastAPI):
    notify_ready()
    yield


app = FastAPI(
    title="HistoricalPhonology",
    summary="HistoricalPhonology REST API",
    root_path="/api",
    lifespan=lifespan
)

origins = [
    "https://historical-phonology.local",
    "http://localhost:4200",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/datasets")
def get_datasets() -> DatasetsDto:
    return DatasetsDto(datasets=get_dataset_names(root_path))

@app.get("/datasets/{dataset}/lects")
def get_lects(dataset: str) -> LectsDto:
    tree, _ = get_dataset_test_params(dataset)
    results = []

    def extract_lects(subtree, current_key: str):
        if isinstance(subtree, dict):
            for key, value in subtree.items():
                extract_lects(value, key)
        elif isinstance(subtree, Lect):
            results.append(current_key if current_key != 'lect' else subtree.name)

    extract_lects(tree, 'do not care')
    return LectsDto(lects=results)

@app.get("/datasets/{dataset}/concepts")
def get_concepts(dataset: str) -> ConceptsDto:
    return ConceptsDto(concepts=get_dataset_concepts(dataset))

@app.get("/datasets/{dataset}/tree")
def get_ancestral_tree(dataset: str) -> dict:
    tree, _ = get_dataset_test_params(dataset)

    # Strip all fields leading to recursion issues
    def strip_lects(subtree):
        if isinstance(subtree, dict) :
            return {
                key: strip_lects(value) for key, value in subtree.items()
                if key not in ('lect', 'name')
            }
        if isinstance(subtree, Lect):
            return {
                key: strip_lects(value) for key, value in subtree.__dict__.items()
                if key not in ('name', 'stages', 'regions', 'innovations', 'ancestor', 'recipe', 'kwargs')
            }
        return subtree

    tree = strip_lects(tree)
    return tree

@app.get("/datasets/{dataset}/reconstruction")
def run_reconstruction(
        dataset: str,
        langs: list[str] | None = Query(
            default=None,
            description="List of target languages to include in the test. If not provided, all languages in the dataset will be used.",
        ),
        concepts: list[str] | None = Query(
            default=None,
            description="List of concepts to include in the test (case-insensitive). If not provided, all concepts in the dataset will be used.",
        ),
) -> ReconstructionsDto:
    tree, data_path = get_dataset_test_params(dataset)
    start_time = datetime.datetime.now()
    try:
        test_results = run_test(
            Args(
                file=data_path,
                langs=langs,
                concepts=concepts,
                log_to_file=False,
            ),
            ancestral_tree=tree,
        )
        return map_raw_traces_to_dto(test_results, dataset, start_time)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during reconstruction: {str(e)}"
        )

@app.get("/datasets/{dataset}/status")
def get_context_status(dataset: str) -> StatusDto:
    context_hash = get_context_hash(dataset)
    return StatusDto(context_hash=context_hash)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app)
