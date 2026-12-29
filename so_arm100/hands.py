"""The two hands, turned by the wrist servo: each is the cradle of the last servo.

The follower's hand carries the fixed finger of the gripper, the leader's a dovetail
for the handle.
"""

from __future__ import annotations

import math

from .shared import (
    CLEARANCE, SIDE, STS3215, TOP, Frame, Printed, ScrewHole, X, Z, about, add, common, corners, dims, front, loft, make_anchor, neg, roll,
    screw_hole, teardrop,
)  # fmt: skip

SCOOP = ((20.2, 23.375), 10.5)  # finger room in the front edges of the walls: middle (x, z) and radius


def scoop(z: float) -> float:
    (x, middle), r = SCOOP
    return x - math.sqrt(r * r - (z - middle) ** 2)


class _Hand(roll._RollCradle):
    """What both hands have in common, apart from the cradle itself."""

    WALL_X = (16.0, 16.0)
    ZERO = 0.0
    LEFT = ((13.2, 3.27), (37.95, -5.74))
    SILL = (7.47, (10.75, 16.15), 12.58)  # the low left wall: its start, the end of its slope and of its top
    CHAMFER = 1.03  # inside, on the front edges

    def _fronts(self) -> None:
        low, high = 13.2, 39.0
        levels = [15.0, 17.0, 19.2, 21.0, 23.0, 25.0, 27.0, self.LEAN_Z, 30.0, 32.0, 34.0, 36.0, high]
        plate = self.PLATE[1]
        cuts = ((self.LEFT, 1, [low, *levels]), (self.RIGHT, -1, [plate, 13.75, 14.3, *levels[:1], 16.0, *levels[1:2], 18.0, *levels[2:]]))
        for edge, side, places in cuts:
            add(self, loft(self, TOP, [(self._front(edge, side, z), z) for z in places], cut=True))
        # a low wall stays in front of the left one
        start, slope, end = self.SILL
        foot = SCOOP[0][0] - math.sqrt(SCOOP[1] ** 2 - (13.75 - SCOOP[0][1]) ** 2)
        sill = [
            (2.0, plate - 1),
            (foot, plate - 1),
            about((foot, 13.75), SCOOP[0], (end, slope[1])),
            (end, slope[1]),
            slope,
            (start, low),
            (2.0, low),
        ]
        add(self, front(self, sill, 15.0, self.HALF_Y))
        # both walls are thinner beside the covers of the servo, and bevelled at the front
        add(self, SIDE.prism(self, [(15.0, 14.2), (17.9, 14.2), (17.9, 32.55), (15.0, 32.55)], 2.0, 17.0, cut=True))
        for side in (1, -1):
            bevel = [(14.9, 15.9), (16.1, 15.9), (16.1, 17.1)][::side]
            add(self, TOP.prism(self, [(x, side * y) for x, y in bevel], plate, 19.2, cut=True))
        c = self.CHAMFER
        for (edge, side, _), y in zip(cuts, (17.9, 17.2)):
            levels = [low if side > 0 else 19.2, self.ROOF_Z + 0.6]
            (za, xa), (zb, xb) = edge[-2:]
            at = [xb + (z - zb) * (xb - xa) / (zb - za) for z in levels]
            corner = [
                [(x - 1.2 * c, side * (y - 0.2)), (x + 1, side * (y - 0.2)), (x + 1, side * (y + 1 + 1 / c)), (x, side * (y + 1))]
                for x in at
            ]
            add(self, loft(self, TOP, list(zip(corner, levels)), cut=True))

    def _extras(self) -> None:
        """Nothing stands on the plate or under it."""

    def _front_screws(self) -> None:
        """Two more screws of the servo, below its output, one through each wall."""
        fit = STS3215
        depth = fit.axis_depth - dims.MOUNT_TOP[0][0]
        frame = Frame((self.FLOOR_X, -0.4, self.SERVO_Z), neg(Z), X)
        for k, (face, out) in enumerate(((fit.shell[0], -1), (fit.shell[1], 1)), 1):
            head, at = face + out * fit.screw_web, (fit.screw_pitch / 2, depth)
            add(
                self,
                screw_hole(self, frame, at, fit.screw_r, face - out, head, 90.0),
                screw_hole(self, frame, at, fit.screw_head_r, head, out * 30.0, 90.0),
            )
            anchor = self.add_anchor(make_anchor(f"servo_front_{k}", frame.at(*at, head), z_axis=frame.z if out > 0 else neg(frame.z)))
            self.offer(ScrewHole(size="M2", depth=fit.screw_web), anchor, group="servo_screws")


class FollowerHand(_Hand, roll.FollowerRoll):
    """Follower: holds the servo of the gripper and carries its fixed finger.

    Part frame: z along the roll axis, away from the wrist; x toward the opening of
    the cradle, y along the output of the servo it holds.
    """

    designation = "SO-100 follower hand with fixed finger"

    TOP_Z, MIDDLE = 38.0, 0.0
    LIFT = 0.95  # the finger starts this much higher than on the SO-101
    STEPS = tuple((x, z + 0.955) for x, z in roll.FollowerRoll.STEPS)
    WIDTHS = (*((z + 0.95, y) for z, y in roll.FollowerRoll.WIDTHS if z < 101.7), (103.3, 3.17), (104.0, 2.67), (104.5, 2.17), (104.9, 1.6),
              (105.2, 0.95), (105.37, 0.3))  # fmt: skip
    BACK_KNEE = 44.106
    SLANT, SLANT_X, SIDE_R = 0.9005, -16.5, 0.0
    LEFT = ((13.2, 3.58), (38.0, -5.45))
    RIGHT = (
        (11.0, 16.0),
        (13.75, 16.0),
        *((z, scoop(z)) for z in (14.3, 15.0, 16.0, 17.0, 18.0, 19.2)),
        (20.13, 10.21),
        (23.4, 9.15),
        (38.0, 4.41),
    )
    SILL = (7.78, (10.75, 15.88), 12.85)
    BACK_HOLE_R = 7.5

    def __init__(self, clearance: float = CLEARANCE):
        Printed.__init__(self)
        self._cradle(clearance)
        r, top = 3.0, self.TOP_Z
        edge = about((0.0, top - r), (-r, top - r), (-r, top), ccw=True)
        self._slant_edges([(1.0, top - r), edge, (-r, top), (-r, top + 1), (1.0, top + 1)], -24.6, -17.5)
        # where the finger grows out of them they are fuller
        flare = [(36.0, 17.01, 17.74, 18.56, 19.73), (37.0, 16.9, 17.4, 18.05, 18.9), (38.0, 16.34, 16.6, 16.92, 17.2), (38.7, 15.8, 15.95, 16.1, 16.2),
                 (39.4, 15.0, 15.05, 15.1, 15.15)]  # fmt: skip
        for side in (1, -1):
            levels = []
            for z, *half in flare:
                plan = [(-20.98, 14.0), *zip((-20.98, -22.35, -23.52, -24.84), half[::-1]), (-24.84, 14.0)]
                levels.append(([(x, side * y) for x, y in plan][::side], z))
            add(self, loft(self, TOP, levels))
        # the front edges of the top are round too
        for x, (y0, y1) in ((-7.55, (-16.0, 25.0)), (2.23, (-25.0, -16.0))):
            tip = (x + 2.82, top - r + 1.03)
            curve = about(tip, (x, top - r), (x, top), ccw=True)
            add(self, front(self, [curve, (x, top), (x, top + 1), (x + 9, top + 1), (x + 9, tip[1])], y0, y1, cut=True))
        self._finger()
        self._finger_holes()
        self._front_screws()
        # holes along and across the back, to sew or screw on a cover
        r = self.HOLE_R
        for y in (13.05, -12.35):
            for z in (32.925, 13.875):
                add(self, SIDE.disc(self, (y, z), r, self.BACK_X - 1, self.FLOOR_X + 1, cut=True))
        for z in (34.2, 21.5, 8.8):
            add(self, front(self, teardrop(-30.2, z, r, 0.0), -17, 17, cut=True))

    def _half_back(self) -> list:
        half = 16.0
        return [(self.SLANT_X - (self.HALF_Y - half) / self.SLANT, half, 10.0), (self.BACK_X, half, 3.0)]


class LeaderHand(_Hand, roll.LeaderRoll):
    """Leader: holds the servo of the trigger; the handle slides on the dovetail."""

    designation = "SO-100 leader hand"

    RIGHT = ((11.0, 16.0), (13.75, 16.0), *((z, scoop(z)) for z in (14.3, 15.0, 16.0, 17.0, 18.0)), *roll.LeaderRoll.RIGHT[3:])

    def __init__(self, clearance: float = CLEARANCE):
        super().__init__(clearance)
        self._front_screws()
        # the lower edge is sharp behind the hub
        y, (z0, _), r = self.HALF_Y, self.PLATE, self.EDGE_R
        back = [(self.SLANT_X + 2.5, y), (self.SLANT_X + 2.5, -y), (-15.2, -22.6), (-31.54, -11.37), (-34.27, -8.39), (-35.2, -4.6),
                (-35.2, 4.6), (-34.27, 8.39), (-31.54, 11.37), (-15.2, 22.6)]  # fmt: skip
        section = corners([(-y, z0, r), (y, z0, r), (y, 8.2), (-y, 8.2)])
        add(self, common(TOP.prism(self, back, z0, 8.2), SIDE.prism(self, section, -40.0, 0.0)))
