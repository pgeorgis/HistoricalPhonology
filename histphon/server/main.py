import os
import sys
from pathlib import Path

from fastapi.params import Query
from fastapi import FastAPI

file_dir = Path(os.path.dirname(os.path.abspath(__file__)))
root_path = file_dir.parent.parent.resolve()
sys.path.insert(0, root_path.as_posix())

phonUtils_path = (root_path / "phonUtils").resolve()
sys.path.insert(1, phonUtils_path.as_posix())

from histphon.reconstruction import Lect
from histphon.server.dto import LectsDto, DatasetsDto, ReconstructionsDto
from histphon.server.mapper import map_raw_traces_to_dto
from histphon.server.utils import get_dataset_names, get_dataset_test_params
from histphon.test_reconstruction import run_test, Args


datasets = get_dataset_names(root_path)

app = FastAPI(
    title="HistoricalPhonology",
    summary="HistoricalPhonology REST API",
    root_path="/api"
)

@app.get("/datasets")
def get_datasets() -> DatasetsDto:
    return DatasetsDto(datasets=get_dataset_names(root_path))

@app.get("/datasets/{dataset}/lects")
def get_dataset_lects(dataset: str) -> LectsDto:
    ancestral_tree, _ = get_dataset_test_params(dataset, root_path)
    lects = []

    def extract_lects(tree):
        if isinstance(tree, dict):
            for value in tree.values():
                extract_lects(value)
        elif isinstance(tree, Lect):
            lects.append(tree.name)

    extract_lects(ancestral_tree)
    return LectsDto(lects=lects)

@app.get("/datasets/{dataset}/tree")
def get_ancestral_tree(dataset: str) -> dict:
    ancestral_tree, _ = get_dataset_test_params(dataset, root_path)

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

    tree = strip_lects(ancestral_tree)
    return tree

@app.get("/datasets/{dataset}/reconstruction")
def run_reconstruction(
        dataset: str,
        langs: list[str] | None = Query(
            default=None,
            description="List of target languages to include in the test. If not provided, all languages in the dataset will be used.",
        ),
) -> ReconstructionsDto:
    ancestral_tree, data_path = get_dataset_test_params(dataset, root_path)
    test_results = run_test(
        Args(
            file=data_path,
            langs=langs,
            log_to_file=False,
        ),
        ancestral_tree=ancestral_tree,
    )
    return map_raw_traces_to_dto(test_results)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app)
