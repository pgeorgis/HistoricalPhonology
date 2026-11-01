import os
from pathlib import Path

file_dir = Path(os.path.dirname(os.path.abspath(__file__)))
root_path = file_dir.parent.parent.resolve()
phonUtils_path = (root_path / "phonUtils").resolve()
datasets_path = (root_path / "datasets").resolve()
source_path = (root_path / "histphon").resolve()

def check_dataset_files(dataset: str) -> None:
    """Raises FileNotFoundError if the dataset lacks its reconstruction script, transforms or data file."""
    dataset_path = datasets_path / dataset
    module_path = dataset_path / f"{dataset}Reconstruction.py"
    transforms_path = dataset_path / "transforms"
    input_data_path = dataset_path / "data" / f"{dataset}Reconstruction.csv"
    if not module_path.exists() or not module_path.is_file():
        raise FileNotFoundError(f"Reconstruction script not found for dataset '{dataset}'.")
    if not transforms_path.exists() or not transforms_path.is_dir():
        raise FileNotFoundError(f"Transforms directory not found for dataset '{dataset}'.")
    if not input_data_path.exists() or not input_data_path.is_file():
        raise FileNotFoundError(f"Data file not found for dataset '{dataset}'.")
