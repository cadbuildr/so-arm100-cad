"""One printed part with a servo pocket: the base."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from so_arm100 import Base

show(Base())
