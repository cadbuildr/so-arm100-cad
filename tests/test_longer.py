"""Longer links: the joints move apart by what is added, and the cables follow."""

import numpy as np
import pytest

from so_arm100 import Follower, Leader, LowerArm, Pose, UpperArm
from so_arm100.cables import WIRING
from so_arm101 import checks
from so_arm101.cables import ALONG, cables_for, routes
from test_assembly import contacts
from test_cables import ALLOWED, JOINTS, POSES

UPPER, LOWER = 40.0, 30.0


class LongFollower(Follower):
    CABLES = cables_for(UPPER, LOWER, WIRING)

    def __init__(self, pose=Pose(), cables=True):
        super().__init__(pose, cables=cables, longer_upper=UPPER, longer_lower=LOWER)


class LongLeader(Leader):
    CABLES = cables_for(UPPER, LOWER, WIRING)

    def __init__(self, pose=Pose(), cables=True):
        super().__init__(pose, cables=cables, longer_upper=UPPER, longer_lower=LOWER)


LONG = [LongFollower, LongLeader]


@pytest.mark.parametrize("cls", [UpperArm, LowerArm])
def test_a_link_has_a_longest(cls):
    for more in (-1.0, 61.0):
        with pytest.raises(ValueError):
            cls(longer=more)


def test_the_joints_move_apart():
    short, long = checks.rest(Follower), checks.rest(LongFollower)
    at = lambda arm, name: checks.world(arm, name, "drive")[0]  # noqa: E731
    for near, far, more in (("upper_arm", "lower_arm", UPPER), ("lower_arm", "wrist", LOWER)):
        gap = [np.linalg.norm((at(arm, far) - at(arm, near))[1:]) for arm in (short, long)]
        assert gap[1] - gap[0] == pytest.approx(more, abs=1.5), far


@pytest.mark.parametrize("make", LONG)
def test_the_cables_reach_and_are_longer_only_along_the_links(make):
    more = {ALONG["upper_arm"]: UPPER, ALONG["lower_arm"]: LOWER}
    for short, long in zip(Follower.CABLES, make.CABLES):
        assert (long.length or 0) - (short.length or 0) == more.get(long.name, 0), long.name
    for joint in JOINTS:
        for angle in np.linspace(*make.limits[joint], 9):
            found = routes(checks.posed(make, Pose(**{joint: float(angle)})), make.CABLES)
            assert [name for name, route in found.items() if not route.reaches] == [], (joint, angle)


@pytest.mark.parametrize("make", LONG)
def test_the_long_arm_is_free_of_clashes(make):
    for pose in POSES:
        assert contacts(checks.posed(make, pose)) == {}, pose
    assert contacts(checks.rest(make), together=True) == {}


@pytest.mark.parametrize("pose", POSES[:2], ids=str)
def test_its_cables_are_clear_of_the_parts(pose):
    arm = LongFollower(pose)
    assert arm.harness.findings() == []
    assert checks.cable_contacts(arm, allowed=ALLOWED) == {}
