"""Every printed part builds as one closed body of the expected size and volume."""

import castiron
import numpy as np
import pytest
import trimesh

import so_arm100 as so
from so_arm101.checks import gaps

# part, size in mm (sorted), volume in mm3
PARTS = [
    (so.Base, (110.92, 74.0, 87.0), 120684),
    (so.BearingCap, (28.83, 15.4, 9.0), 3370),
    (so.BaseMotorHolder, (44.7, 31.4, 80.2), 23803),
    (so.ShoulderBracket, (59.8, 85.9, 46.0), 68605),
    (so.MotorHolder, (28.0, 36.9, 52.4), 13826),
    (so.UpperArm, (142.17, 28.0, 70.0), 126194),
    (so.LowerArm, (130.7, 24.0, 60.0), 97925),
    (so.Wrist, (63.27, 32.0, 74.4), 30472),
    (so.FollowerHand, (65.19, 48.0, 106.38), 56934),
    (so.MovingJaw, (22.3, 92.0, 48.0), 20213),
    (so.LeaderHand, (65.2, 48.0, 43.0), 39792),
]


def mesh_of(part):
    bodies = [
        trimesh.Trimesh(np.reshape(d["vertices"], (-1, 3)), np.reshape(d["triangles"], (-1, 3)), process=False)
        for d in castiron.compile_meshes(part)
    ]
    assert len(bodies) == 1
    bodies[0].merge_vertices(digits_vertex=5)
    return bodies[0]


@pytest.mark.parametrize("cls, size, volume", PARTS, ids=lambda v: getattr(v, "__name__", ""))
def test_part(cls, size, volume):
    mesh = mesh_of(cls())
    assert gaps(mesh) == 0
    assert sorted(mesh.extents) == pytest.approx(sorted(size), abs=0.3)
    assert abs(mesh.volume) == pytest.approx(volume, rel=0.03)


@pytest.mark.parametrize("cls", [so.UpperArm, so.LowerArm])
@pytest.mark.parametrize("more", [40.0, 60.0])
def test_only_the_length_of_a_link_changes(cls, more):
    short, long = mesh_of(cls()), mesh_of(cls(longer=more))
    assert gaps(long) == 0
    assert long.extents - short.extents == pytest.approx((more, 0, 0), abs=0.01)
    assert long.volume > short.volume


SEATS = [
    so.Base,
    so.BaseMotorHolder,
    so.ShoulderBracket,
    so.MotorHolder,
    so.UpperArm,
    so.LowerArm,
    so.Wrist,
    so.FollowerHand,
    so.LeaderHand,
]


@pytest.mark.parametrize("cls", SEATS)
def test_more_clearance_gives_a_roomier_pocket(cls):
    tight, loose = mesh_of(cls()), mesh_of(cls(clearance=0.2))
    if cls is so.MotorHolder:  # a ring around the servo: its wall moves out
        assert max(loose.extents - tight.extents) == pytest.approx(0.165, abs=0.01)
    else:
        assert abs(loose.volume) < abs(tight.volume)
