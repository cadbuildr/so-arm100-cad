"""The leader arm, with a handle and a trigger."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from so_arm100 import Leader, Pose

show(Leader(Pose(lift=-20, elbow=35, wrist=20)))
