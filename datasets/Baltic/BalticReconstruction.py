import os
import sys
from pathlib import Path
sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.absolute().as_posix())
from histphon.test_reconstruction import test_reconstruction
from datasets.Baltic.transforms.Baltic import Lithuanian, Latvian

lang_functions = {
    "Lithuanian": Lithuanian,
    "Latvian": Latvian,
}

if __name__ == "__main__":
    test_reconstruction(default_file='data/BalticReconstruction.csv', 
                        default_ancestor='Proto-Baltic',
                        lang_functions=lang_functions)