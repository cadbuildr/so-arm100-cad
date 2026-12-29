"""The follower with an upper arm 40 mm longer and a lower arm 30 mm longer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from so_arm100 import Follower, Pose

show(Follower(Pose(lift=-30, elbow=30, wrist=30), longer_upper=40, longer_lower=30))
