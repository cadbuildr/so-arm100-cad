"""The follower arm, reaching for something in front of it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from so_arm100 import Follower, Pose

show(Follower(Pose(lift=-25, elbow=20, wrist=65, grip=35)))
