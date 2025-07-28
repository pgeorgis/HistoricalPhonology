import os
import sys
from pathlib import Path

sys.path.append(Path(os.path.dirname(os.path.abspath(__file__))).parent.parent.parent)

from histphon.reconstruction import Region

Beijing = Region(name='Beijing')
Sichuan = Region(name='Sichuan')
