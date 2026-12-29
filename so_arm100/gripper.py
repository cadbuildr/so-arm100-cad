"""Moving jaw of the follower's gripper."""

from __future__ import annotations

from .shared import gripper


class MovingJaw(gripper.MovingJaw):
    """Fork on the horns of the gripper servo with a curved finger.

    Part frame: z along the joint, the finger points toward -y and grips on -x.
    """

    designation = "SO-100 moving jaw"

    SHOULDER_R = 4.2
    FOOT, RISE = 25.284, 0.268
    EDGE_DEEP = 2.98
