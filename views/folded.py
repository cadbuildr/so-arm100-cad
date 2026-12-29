"""The follower folded over its base, as it is put away."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from so_arm100 import Follower, Pose

show(Follower(Pose(lift=-95, elbow=85, wrist=60)))
