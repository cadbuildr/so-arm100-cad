"""The assembled arms: every joint stands where the robot description has it, and nothing clashes."""

import re
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

import so_arm100
from so_arm100 import Follower, Leader, Pose
from so_arm101 import checks

# Joints at the zero pose, from the robot description (URDF) of the SO-100, mm from the
# lift joint: (up, forward) of a point of the axis, the axis itself, and which of the two counts.
URDF = {
    "shoulder": ((None, -30.6), (0, 1, 0)),
    "upper_arm": ((0.0, 0.0), (-1, 0, 0)),
    "lower_arm": ((112.57, 28.0), (-1, 0, 0)),
    "wrist": ((117.77, 162.9), (-1, 0, 0)),
    "roll": ((117.77, None), (0, 0, 1)),
    "jaw": ((137.97, 247.4), (1, 0, 0)),
}


def test_the_joints_stand_where_the_robot_description_has_them():
    arm = checks.rest(Follower)
    start = checks.world(arm, "upper_arm", "drive")[0]
    for name, (centre, axis) in URDF.items():
        at, along = checks.world(arm, name, "drive")
        for apart, expected in zip((at - start)[1:], centre):
            assert expected is None or abs(apart - expected) < 0.35, name
        assert abs(np.dot(along, axis)) > 0.9999, name


def test_a_positive_angle_turns_the_published_way():
    at = lambda **angles: checks.world(checks.posed(Follower, Pose(**angles)), "roll", "drive")[0]  # noqa: E731
    rest = at()
    for joint in ("lift", "elbow", "wrist"):
        assert at(**{joint: 20})[1] < rest[1] - 5, joint
    turned = [at(pan=20)[0], at(pan=-20)[0]]
    assert turned[0] * turned[1] < 0 and abs(turned[0]) > 5


@pytest.mark.parametrize("make", [Follower, Leader])
def test_a_pose_turns_the_links_about_their_joints(make):
    """All joints at one end, at the other, and in between: the other tests rely on it."""
    ends = [Pose(**{joint: limits[k] for joint, limits in make.limits.items()}) for k in (0, 1)]
    for pose in (*ends, Pose(pan=35, lift=-48, elbow=27, wrist=-61, roll=74, grip=19)):
        built, turned = checks.frames(make(pose, cables=False)), checks.frames(checks.posed(make, pose))
        assert built.keys() == turned.keys()
        for name, (rot, pos) in built.items():
            assert np.allclose(rot, turned[name][0], atol=1e-5) and np.allclose(pos, turned[name][1], atol=2e-3), (name, pose)


@pytest.mark.parametrize("arm", [Follower, Leader])
def test_a_joint_stops_at_the_end_of_its_range(arm):
    for joint, (low, high) in arm.limits.items():
        for beyond in (low - 1, high + 1):
            with pytest.raises(ValueError):
                arm(Pose(**{joint: beyond}))


# Volume in mm3 that two parts may share, where they are pressed together.
PRESSED = {
    ("servo_lift", "shoulder_holder"): 4.0,
    ("servo_wrist", "wrist_holder"): 4.0,
    ("lower_arm", "wrist_holder"): 0.5,
    ("servo_roll", "wrist"): 1.0,
    ("handle", "roll"): 30.0,
    ("jaw", "servo_grip"): 2.5,  # with the gripper shut
    **{("board_plate", f"board_spacer_{k}"): 7.5 for k in range(1, 5)},  # hexagons in round holes
}


def contacts(arm, moved=None, together=False):
    return checks.contacts(arm, PRESSED, moved, together)


# At the very end of the elbow's range the two links touch, see
# test_a_full_fold_needs_the_upper_arm_out_of_the_way.
FREE_ELBOW = 80.0
FOLLOWER_POSES = [
    Pose(lift=-25, elbow=20, wrist=65, grip=35),  # the views
    Pose(lift=-95, elbow=85, wrist=60),
    Pose(lift=-26, elbow=56, wrist=59, roll=2.8, grip=7.3),  # picking near the base
    Pose(pan=90, lift=24, elbow=-2, wrist=69, roll=2.8, grip=30),  # and far from it
    Pose(pan=-60, lift=40, elbow=-60, wrist=-40, roll=90, grip=100),
    Pose(pan=60, lift=-60, elbow=-90, wrist=90, roll=-90, grip=-10),
]


def test_everything_bought_is_the_part_of_its_library():
    arm = checks.rest(Follower)
    made = {name.rstrip("_1234").rsplit("_", 1)[0]: type(part).__module__ for name, part in arm.parts_by_name.items()}
    supplied = ("servo", "horn", "idler_horn", "case_screw", "mount_screw", "horn_screw", "idler_screw", "centre_screw")
    assert {made[n].split(".")[0] for n in supplied} == {"cadbuildr_vendor_feetech"}
    assert type(arm.parts_by_name["bearing_horn"]) is type(arm.parts_by_name["idler_horn_lift"])
    assert type(arm.parts_by_name["board"]).__module__.startswith("cadbuildr.vendors.waveshare")


def test_the_shared_parts_come_in_through_one_module_only():
    package = Path(so_arm100.__file__).parent
    users = [p.name for p in package.glob("*.py") if re.search(r"^(from|import) (so_arm101|cadbuildr_vendor)", p.read_text(), re.M)]
    assert users == ["shared.py"]


def place(arm, name, anchor):
    return checks.world(arm, name, anchor)[0]


def test_the_horns_stand_on_the_servos():
    """The output horn rests on the tip of the spline; the idler horn stays on its boss."""
    arm = checks.rest(Follower)
    for joint in ("pan", "lift", "elbow", "wrist", "roll", "grip"):
        assert np.linalg.norm(place(arm, f"horn_{joint}", "spline") - place(arm, f"servo_{joint}", "servo_output")) < 0.15, joint
        if joint != "roll":
            assert np.linalg.norm(place(arm, f"idler_horn_{joint}", "bore") - place(arm, f"servo_{joint}", "idler_seat")) < 0.35, joint


def test_the_bearing_is_on_the_axis_of_the_base_joint():
    arm = checks.rest(Follower)
    centre, axis = checks.world(arm, "shoulder", "drive")
    apart = place(arm, "bearing_horn", "bore") - centre
    assert np.linalg.norm(np.cross(apart, axis)) < 0.15


def test_the_board_lines_up_with_the_holes_of_its_plate():
    arm = checks.rest(Follower)
    where = checks.frames(arm)
    (rot, pos), (turn, start) = where["board"], where["board_plate"]
    plate = arm.parts_by_name["board_plate"]
    x, y = plate.HOLES
    holes = [turn @ (sx * x, sy * y, 4 - plate.SPACER) + start for sx in (1, -1) for sy in (1, -1)]
    for k in range(1, 5):
        at = rot @ np.array(arm.parts_by_name["board"].anchor(f"mount_{k}_under").frame.position, float) + pos
        assert min(np.linalg.norm(at - hole) for hole in holes) < 0.01


def ends(arm):
    for joint, (low, high) in arm.limits.items():
        yield Pose(**{joint: low})
        yield Pose(**{joint: FREE_ELBOW if joint == "elbow" else high})


@pytest.mark.parametrize("pose", [Pose(), *ends(Follower), *FOLLOWER_POSES], ids=str)
def test_the_follower_is_free_of_clashes(pose):
    assert contacts(checks.posed(Follower, pose)) == {}


def test_the_jaw_swings_freely_from_shut_to_open():
    for angle in range(-10, 111, 10):
        assert contacts(checks.posed(Follower, Pose(grip=angle))) == {}, angle


@pytest.mark.parametrize("pose", [Pose(), *ends(Leader), Pose(lift=-20, elbow=35, wrist=20)], ids=str)
def test_the_leader_is_free_of_clashes(pose):
    assert contacts(checks.posed(Leader, pose)) == {}


@pytest.mark.parametrize("arm", [Follower, Leader])
def test_a_full_fold_needs_the_upper_arm_out_of_the_way(arm):
    """Ranges are per joint, as published: at the end of the elbow's, the hand meets the shoulder."""
    assert contacts(checks.posed(arm, Pose(lift=-100, elbow=85))) == {}
    assert ("lower_arm", "upper_arm") in contacts(checks.posed(arm, Pose(lift=-100, elbow=90)))


@pytest.mark.parametrize("arm", [Follower, Leader])
def test_the_parts_of_a_link_fit_together(arm):
    assert contacts(checks.rest(arm), together=True) == {}


@pytest.mark.parametrize("name, by", [("servo_elbow", (0, 0, 2)), ("jaw", (3, 0, 0)), ("upper_arm", (2, 0, 0))])
def test_a_part_out_of_place_is_caught(name, by):
    arm, moved = checks.rest(Follower), {name: np.array(by, float)}
    assert any(name in pair for together in (True, False) for pair in contacts(arm, moved, together))


def test_the_clearance_reaches_every_pocket_of_the_arm():
    tight, loose = checks.rest(Follower), Follower(clearance=0.2, cables=False)
    for name in ("base", "shoulder", "upper_arm", "lower_arm", "wrist", "roll", "wrist_holder"):
        a, b = (checks.build(arm.parts_by_name[name])[0] for arm in (tight, loose))
        assert len(a) != len(b) or np.abs(np.sort(a, axis=0) - np.sort(b, axis=0)).max() > 0.1, name


def test_six_servos_bring_all_the_horns():
    count = Counter(type(part).__name__ for part in checks.rest(Leader).parts_by_name.values())
    assert count["Sts3215"] == 6 and count["Sts3215Horn"] == 6 and count["Sts3215IdlerHorn"] <= 6
