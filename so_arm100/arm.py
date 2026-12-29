"""The assembled arms, follower and leader. They are put together like those of the SO-101,
with two differences: the shoulder also turns in a bearing at the front of the base, and
the cables run their own way.
"""

from __future__ import annotations

from .base import Base, BearingCap
from .cables import WIRING
from .gripper import MovingJaw
from .hands import FollowerHand, LeaderHand
from .holders import BaseMotorHolder, MotorHolder
from .links import LowerArm, UpperArm
from .shared import arm, bought, idler_horn
from .shoulder import ShoulderBracket
from .wrist import Wrist

#: Range of each joint in degrees, from the robot description (URDF) of the SO-100, zero in
#: the same place as on the SO-101. Its lift starts at -103, where the upper arm would
#: already be in the control board, and its gripper is shut at -11.
LIMITS = {
    "pan": (-114.6, 114.6),
    "lift": (-100.0, 97.4),
    "elbow": (-90.0, 90.0),
    "wrist": (-110.5, 101.5),
    "roll": (-180.0, 180.0),
    "grip": (-11.0, 114.0),
}


class _Bearing:
    """What the two arms of the SO-100 have in common."""

    NAME = "SO100"
    PARTS = {
        "base": Base,
        "base_holder": BaseMotorHolder,
        "shoulder": ShoulderBracket,
        "shoulder_holder": MotorHolder,
        "upper_arm": UpperArm,
        "lower_arm": LowerArm,
        "wrist_holder": MotorHolder,
        "wrist": Wrist,
    }
    WIRING = WIRING
    CABLES = WIRING
    limits = LIMITS

    def _bearing(self, shoulder) -> None:
        """An idler horn in the front of the base, which a nub of the shoulder turns in,
        and the cap that closes over it. The roll servo has no use for its idler horn."""
        self._put("bearing_horn", idler_horn(), "face", self.base, "bearing")
        cap = self._put("bearing_cap", BearingCap(), "underside", self.base, "cap")
        self._screws("cap_screw", bought.mount_screw, cap, "screws")

    def _wire(self, cables: bool) -> None:
        """The cables, and the screw that holds one of them in the lower arm."""
        self._screws("cable_screw", bought.horn_screw, self.parts_by_name["lower_arm"], "cable_screw")
        super()._wire(cables)


class Follower(_Bearing, arm.Follower):
    """The arm that does the work: a gripper with one fixed and one moving finger.

    Args:
        pose: angle of every joint.
        clearance: room around every servo, per side.
        cables: draw the cables.
        longer_upper: mm added to the upper arm.
        longer_lower: mm added to the lower arm. The cables along both links follow.
    """

    PARTS = {**arm.Follower.PARTS, **_Bearing.PARTS, "roll": FollowerHand, "jaw": MovingJaw}


class Leader(_Bearing, arm.Leader):
    """The arm a person moves: a handle and a trigger in place of the gripper.

    Takes the same arguments as :class:`Follower`.
    """

    PARTS = {**arm.Leader.PARTS, **_Bearing.PARTS, "roll": LeaderHand}
    limits = {**LIMITS, "grip": arm.TRIGGER_LIMITS}
