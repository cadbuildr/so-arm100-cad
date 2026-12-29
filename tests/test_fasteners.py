"""Every screw: one in every hole, its head on its face, enough thread, and free of the rest."""

import csv
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from so_arm100 import Follower, Leader
from so_arm101 import checks

ARMS = [Follower, Leader]
PLASTIC = 1.5  # thread in the holder's or the servo's plastic, in screw diameters

#: The hole each kind of screw cuts or finds its thread in: parts and group of holes there.
RECEIVERS = {
    "holder_screw": ("base", "holder_threads"),
    "cap_screw": ("base", "cap_threads"),
    "cable_screw": ("lower_arm", "cable_screw"),
    "case_screw": ("servo", "case_screws"),
    "mount_screw": ("servo", "mount"),
    "ring_screw": ("servo", "mount"),
    "centre_screw": ("servo", None),
    "horn_screw": ("horn", "screws"),
    "idler_screw": ("idler_horn", "screws"),
    "board_screw": ("board_spacer", None),
    "handle_screw": ("roll", None),
}
#: Volume in mm3 of the thread a screw cuts, at most: the holes are smaller than the screw.
THREAD = 6.0
NARROW_THREAD = {"handle_screw": 8.0, "cable_screw_1": 25.0, "cap_screw_1": 8.0, "cap_screw_2": 8.0}  # in narrower pilot holes
#: The wrist is thicker under these four: they go 1.26 mm into the horn. 2 mm more would reach the servo.
SHORT = "idler_screw_wrist"
#: The heads are 0.1 larger all round than the holes in the plate of the trigger.
TIGHT_HEADS = {("trigger", "horn_screw"): 1.6, ("trigger", "centre_screw"): 1.6}


def kind(name):
    return checks.kind(name, RECEIVERS)


@pytest.mark.parametrize("make", ARMS)
def test_every_connection_holds(make):
    arm = checks.rest(make)
    assert [i for i in arm.check() if i["severity"] in ("error", "warning")] == []


@pytest.mark.parametrize("make", ARMS)
def test_a_screw_in_every_hole_of_the_printed_parts(make):
    arm = checks.rest(make)
    seats = [checks.world(arm, name, "head_seat")[0] for name in checks.screws(arm)]
    empty = []
    for name, part in arm.parts_by_name.items():
        if getattr(part, "procurement", "") != "make":
            continue
        for hole in checks.holes(part):
            if checks.said(hole).get("thread"):
                continue  # the far end of a screw, see the next test
            at, _ = checks.world(arm, name, hole.anchor.name.value)
            if min(np.linalg.norm(at - s) for s in seats) > 0.01:
                empty.append((name, hole.anchor.name.value))
    assert empty == []


@pytest.mark.parametrize("make", ARMS)
def test_every_screw_finds_enough_thread(make):
    arm, used = checks.rest(make), Counter()
    for screw in checks.screws(arm):
        found = checks.landing(arm, screw, RECEIVERS)
        assert found, screw
        part, hole, engaged, room = found
        used[part, hole] += 1
        size = 2 * arm.parts_by_name[screw].body_radius
        if kind(screw) in ("horn_screw", "idler_screw"):
            # aluminium: the disc is 2.5 or 2.1 thick, and the screw goes right through its thread
            assert engaged >= (1.2 if screw.startswith(SHORT) else 2.0) and -1.0 < room, (screw, engaged, room)
        elif kind(screw) == "board_screw":
            assert engaged >= 0.9 * size and room > 0, (screw, engaged, room)
        else:
            assert engaged >= PLASTIC * size and room > 0, (screw, engaged, room)
    assert set(used.values()) == {1}
    for name, part in arm.parts_by_name.items():
        if name.startswith(("horn_", "idler_horn_")) and "screw" not in name:
            assert sum(used[name, h.anchor.name.value] for h in checks.holes(part, "screws")) == 4, name


@pytest.mark.parametrize("make", ARMS)
def test_screws_touch_nothing_but_their_thread(make):
    arm = checks.rest(make)
    found = checks.clashes(checks.solids(arm), checks.link_of(arm), together=True)
    wrong = {}
    for pair, volume in found.items():
        names = [n for n in pair if "screw" in n]
        if not names:
            continue
        screw = names[0]
        other = pair[1] if pair[0] == screw else pair[0]
        receiver = checks.landing(arm, screw, RECEIVERS)[0]
        thread = NARROW_THREAD.get(screw, THREAD)
        allowed = thread if other.split()[0] == receiver else TIGHT_HEADS.get((other, kind(screw)), 0.15)
        if volume > allowed:
            wrong[pair] = volume
    assert wrong == {}


@pytest.mark.parametrize("make, column", [(Follower, "follower.csv"), (Leader, "leader.csv")])
def test_the_bill_of_materials_counts_what_is_there(make, column):
    from cadbuildr.stdlib.fasteners import HexStandoff, PanHeadScrew
    from cadbuildr_vendor_feetech import Sts3215HornScrew, Sts3215MountScrew

    arm = checks.rest(make)
    count = Counter(type(part) for part in arm.parts_by_name.values())
    with open(Path(__file__).parent.parent / "bom" / column, newline="") as f:
        rows = list(csv.DictReader(f))
    listed = {row["description"]: int(row["quantity"]) for row in rows}
    for title, cls in (
        ("Screw M3 x 6", Sts3215HornScrew),
        ("Screw M2 x 6, self-tapping", Sts3215MountScrew),
        ("Pan head screw M2.5 x 4", PanHeadScrew),
        ("Hex spacer M2.5 x 6, female-female", HexStandoff),
    ):
        assert listed[title] == count[cls], title
    assert sum(n for title, n in listed.items() if "STS3215 servo" in title) == sum(name.startswith("servo_") for name in arm.parts_by_name)
    # one row for every kind of printed part, with its number of pieces
    printed = Counter({row["notes"].split(" ")[0]: int(row["quantity"]) for row in rows if row["make"] == "make"})
    assert printed == Counter(type(part).__name__ for part in arm.parts_by_name.values() if getattr(part, "procurement", "") == "make")
    # every servo brings an idler horn, and there is one for each place
    assert sum("idler_horn" in n or n == "bearing_horn" for n in arm.parts_by_name) <= 6
