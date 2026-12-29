"""The cables: plugged in at both ends, as long as they are sold, clear of the parts, over the whole range."""

import csv
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from cadbuildr.electronics.cables import plug, section
from cadbuildr.foundation.interfaces.connect import spec_of

from so_arm100 import Follower, Leader, Pose
from so_arm101.cables import routes
from so_arm101.checks import cable_contacts, posed, rest, solids

ARMS = [Follower, Leader]
JOINTS = ("pan", "lift", "elbow", "wrist", "roll")
#: The arm stretched out and folded; the cables have to be clear of the parts in all of them.
POSES = [
    Pose(),
    Pose(lift=-25, elbow=20, wrist=65),
    Pose(pan=60, lift=50, elbow=-45, wrist=-50, roll=30),
    Pose(pan=-60, lift=-50, elbow=45, wrist=50, roll=-60),
]

#: Volume in mm3 that a cable or its plug may share with a part. The plugs of the elbow servo
#: press on the wall below them, and in its groove the three wires of a cable lie in a row,
#: where the round bundle they are drawn as is wider.
ALLOWED = {
    ("BUS-ELBOW", "upper_arm"): 21.0,
    ("BUS-WRIST", "upper_arm"): 21.0,
    ("BUS-WRIST", "lower_arm"): 60.0,
    ("BUS-WRIST", "cable_screw_1"): 5.0,
}

made = lru_cache(maxsize=None)(lambda make, pose: make(pose))


@pytest.mark.parametrize("make", ARMS)
def test_every_plug_fits_its_socket(make):
    arm, taken = made(make, Pose()), Counter()
    for cable in make.CABLES:
        for tip in (cable.a, cable.b):
            if tip.plug is None:
                assert cable.length is None  # the open end of a tail
                continue
            port = spec_of(next(i for i in arm.parts_by_name[tip.on].interfaces if i.anchor.name.value == tip.port))
            assert port.kind in (tip.plug, *plug(tip.plug).fits)
            taken[tip.on, tip.port] += 1
    assert set(taken.values()) == {1}, "two plugs in one socket"


@pytest.mark.parametrize("make", ARMS)
def test_every_servo_is_on_the_bus(make):
    links = [(c.a.on, c.b.on) for c in make.CABLES if c.length]
    assert links[0][0] == "board"
    assert all(before[1] == after[0] for before, after in zip(links, links[1:]))
    assert [b for _, b in links] == [f"servo_{j}" for j in (*JOINTS, "grip")]


@pytest.mark.parametrize("make", ARMS)
def test_every_cable_reaches_over_the_whole_range(make):
    short = []
    for joint in JOINTS:
        low, high = make.limits[joint]
        for angle in np.linspace(low, high, 9):
            found = routes(posed(make, Pose(**{joint: float(angle)})), make.CABLES)
            short += [(name, joint, round(float(angle))) for name, route in found.items() if not route.reaches]
    assert short == []


@pytest.mark.parametrize("make", ARMS)
def test_a_cable_keeps_its_length_and_its_bends(make):
    low, high = make.limits["roll"]
    for pose in [*POSES, Pose(roll=low), Pose(roll=high)]:
        arm = made(make, pose)
        assert arm.harness.findings() == [], pose
        for cable, run in zip(make.CABLES, arm.harness.runs):
            if cable.length:
                assert run.length == pytest.approx(cable.length, abs=2), (run.name, pose)


@pytest.mark.parametrize("make, pose", [(m, p) for m in ARMS for p in POSES])
def test_no_cable_goes_through_a_part(make, pose):
    assert cable_contacts(made(make, pose), allowed=ALLOWED) == {}


@pytest.mark.parametrize("make", ARMS)
def test_the_cables_to_the_table_lie_on_it(make):
    arm = made(make, Pose())
    table = solids(rest(make))["base"][0][:, 1].min()
    for cable, run in zip(make.CABLES, arm.harness.runs):
        if cable.length is None:
            over = min(p[1] for p in arm.cable_routes[cable.name].points) - table - run.section.od / 2
            assert 0 <= over < 1, cable.name


@pytest.mark.parametrize("make", ARMS)
def test_an_arm_without_cables(make):
    assert len(made(make, Pose()).components) == len(rest(make).components) + 1


def test_the_bill_of_materials_counts_the_cables():
    for make, column in ((Follower, "follower.csv"), (Leader, "leader.csv")):
        with open(Path(__file__).parent.parent / "bom" / column, newline="") as f:
            listed = {row["description"]: int(row["quantity"]) for row in csv.DictReader(f)}
        runs = list(zip(make.CABLES, made(make, Pose()).harness.runs))
        bought = Counter(run.section.pn_for(run.cut_length) for cable, run in runs if cable.length)
        assert bought == {"FEETECH-5264-3P-15CM": listed["Servo bus cable, 15 cm, 3-pin plugs"]}
        tails = Counter(section(cable.kind).name for cable, _ in runs if not cable.length)
        assert tails == {"dc-power-cable": listed["Power supply for the servos"], "usb-c-cable": listed["USB-C cable"]}
        assert all(plug(c.a.plug).depth > 0 for c, _ in runs)
