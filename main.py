"""Show the follower arm."""

from cadbuildr.foundation import show

from so_arm100 import Follower, Pose

show(Follower(Pose(lift=-25, elbow=20, wrist=65, grip=35)))
