"""Shoulder: the bracket that turns on the base and carries the shoulder servo."""

from __future__ import annotations

import math

from .shared import (
    CLEARANCE, FRONT, TOP, Frame, Printed, X, Y, Z, about, add, arc, common, corners, front, inset, loft, offset, rect, round_edge, rounded, shoulder,
    teardrop,
)  # fmt: skip


class ShoulderBracket(shoulder.ShoulderBracket):
    """Fork around the base servo with a cradle for the shoulder servo on top.

    Part frame: y up along the base joint, whose axis stands at x = -12; the
    shoulder servo lies across, its output along z. A nub under the lower arm
    turns in the bearing of the base.

    Args:
        clearance: room around the shoulder servo, per side.
    """

    designation = "SO-100 shoulder bracket"

    HUB_TOP = 59.4
    HUB_R = 6.0  # round edge of the hub on the upper arm
    NOSE_R = 5.0
    LEDGES = (11.5, 43.9)  # both arms are thicker beside the horns
    GROOVE = (8.5, 45.9)  # and hollow on the side of the cable
    GROOVE_R = 2.0
    APEX, INNER, OUTER = (-29.98, 1.07), (-38.45, 13.62), (-19.89, 10.56)  # corners of the hollow
    BEHIND = ((-29.70, -4.23), (-35.55, -12.90), (-53.30, -19.71))

    def __init__(self, clearance: float = CLEARANCE):
        Printed.__init__(self)
        self._body()
        self._foot()
        self._room()
        self._hollows()
        self._horns()
        self._nub()
        self._cradle(clearance)

    def _body(self) -> None:
        shelf, top, lap = self.SHELF, self.HUB_TOP, 48.0
        add(self, rounded(self, FRONT, self.plan(), -shelf + 6.6, -self.BOTTOM, self.EDGE_R, low=False))
        behind = common(front(self, self.plan(), lap, shelf + 1.0), front(self, rect(-70, -31.5, -30, 30), lap - 1, shelf + 2))
        add(self, behind)
        # the hub around the upper horn: it slopes down toward the front and the cradle
        cut = -36.0
        flank = 10.17 + (-28.42 - cut) * (self.HALF_WIDTH - 10.17) / (53.3 - 28.42)
        tip, waist = (-15.71, 11.41), (-28.42, 10.17, self.NECK_R)
        half = corners([(tip[0], -tip[1]), tip, waist, (cut, flank), (cut, -flank), (waist[0], -waist[1], waist[2])])
        outline = [arc(half[0], (self.AXIS_X + self.TIP_R, 0.0), tip), *half[1:]]
        hub = rounded(self, FRONT, outline, -top, -lap, self.HUB_R, high=False)
        side = corners([(-40, lap - 1), (0.0, lap - 1), (0.0, 52.41, 4.2), (-12.25, top), (-21.65, top), (-26.25, shelf), (-40, shelf)])
        add(self, common(hub, TOP.prism(self, side, -30, 30)))
        add(self, FRONT.disc(self, (self.AXIS_X, 0.0), self.TIP_R, -self.LOWER, -self.BOTTOM))  # its edge is sharp round the tip
        # the tip of the lower arm slopes too
        add(self, TOP.prism(self, [(-6.13, self.BOTTOM - 1.0), (5.0, self.BOTTOM - 1.0), (5.0, 12.455), (0.0, 6.5)], -30, 30, cut=True))

    def _room(self) -> None:
        """Room for the base servo and its horns."""
        c, (w0, w1), (low, high) = self.AXIS_X, self.WEB, self.LEDGES
        near, mid, far = self.BEHIND
        front_of = [
            arc(self.APEX, (-30.0, -1.6), near),
            near,
            mid,
            far,
            (far[0], -45.0),
            (40.0, -45.0),
            (40.0, 45.0),
            (far[0], 45.0),
            (far[0], 19.71),
        ]
        front_of += [arc((-39.39, 14.37), (-38.84, 14.05), self.INNER), self.INNER]
        lean = 10.55 / 7.11  # the underside of the upper arm is thicker behind this line

        def ahead(x):
            return [(x, 0.0), (x - 25.0 / lean, -25.0), (30.0, -25.0), (30.0, 25.0), (x - 25.0 / lean, 25.0)]

        rise = (-20.88 + 22.45) / 1.3
        add(
            self,
            front(self, self.before_ridge(0), w0, w1, cut=True),
            front(self, front_of, low, w0 + 1.0, cut=True),
            front(self, front_of, w1 - 1.0, high, cut=True),
            front(self, rect(-17.4, 30, -40, 40), self.LOWER, low + 1.0, cut=True),
            FRONT.disc(self, (c, 0.0), 10.1, -low - 1.0, -self.LOWER, cut=True),
            loft(self, FRONT, [(ahead(-20.88), -45.2), (ahead(-22.45 - rise), 1.0 - high)], cut=True),
            TOP.prism(self, [(-18.8, 45.0), (30, 45.0), (30, self.UPPER), (-17.4, self.UPPER), (-18.6, 45.2)], -40, 40, cut=True),
            FRONT.disc(self, (c, 0.0), 10.1, -self.UPPER, -43.0, cut=True),
        )

    def _hollows(self) -> None:
        """A hollow in both arms on the side of the cable, with round edges."""
        r = self.GROOVE_R
        end_in, end_out = (-39.39, 14.37), (-18.73, 11.10)
        outline = [
            self.APEX, about(self.OUTER, (-18.52, 9.11), end_out), end_out, (-18.0, 26.0), (-36.0, 26.0),
            about(end_in, (-40.11, 12.50), self.INNER), self.INNER,
        ]  # fmt: skip
        w0, w1 = self.WEB
        # the flank of the arms along the hollow, from its inner to its outer corner
        flank = [(-38.6, 14.07), (-34.0, 12.31), (-29.19, 10.46), (-28.4, 10.24), (-27.69, 10.18), (-27.25, 10.20), (-19.6, 11.0)]
        for (floor, out), end in zip(((self.GROOVE[0], 1), (self.GROOVE[1], -1)), (w0 - 1.0, w1 + 1.0)):
            turn = [math.pi / 2 * k / 16 for k in range(17)]
            rings = [(r * (1 - math.sin(a)), floor + out * r * (1 - math.cos(a))) for a in turn]
            rings.append((0.0, end))
            sections = [(inset(outline, i) if i else outline, -y) for i, y in rings]
            add(self, loft(self, FRONT, sorted(sections, key=lambda e: e[1]), cut=True))
            # ... and where it runs out through the flank
            rings = [(r * (1 - math.cos(a)), floor - out * r * (1 - math.sin(a))) for a in turn]
            rings = [(0.0, rings[0][1] - out * 0.01), *rings, (r, floor + out * 0.3)]
            sections = [([*offset(flank, -i), (-19.6, 20.0), (-38.6, 20.0)], -y) for i, y in rings]
            add(self, loft(self, FRONT, sorted(sections, key=lambda e: e[1]), cut=True))
        # the thick part of the lower arm has a round edge along the hollow
        (ax, az), (bx, bz) = self.APEX, self.OUTER
        size = math.hypot(bx - ax, bz - az)
        along = ((bx - ax) / size, 0.0, (bz - az) / size)
        add(self, round_edge(self, (ax, self.LEDGES[0], az), along, Y, (-along[2], 0.0, along[0]), 1.0, size))

    def _horns(self) -> None:
        super()._horns()
        # the two screws at the front are deep in the hub: a driver reaches them from the front
        x, z, r = -7.05, 4.95, 3.8
        for side in (1, -1):
            room = [(30.0, z - r), (30.0, 30.0), (x - r, 30.0), about((x - r, z), (x, z), (x, z - r), ccw=True), (x, z - r)]
            room = [(p[0], side * p[1], *(side * b for b in p[2:])) for p in room]
            add(self, front(self, room, 49.9, self.HUB_TOP + 1, cut=True))
            # the edge beside it is round
            wall, r1, sections = x - r, 1.5, []
            for y, edge in (
                (49.95, 12.0),
                (52.4, 12.0),
                (54.0, 11.76),
                (56.0, 11.11),
                (57.2, 10.4),
                (58.0, 9.67),
                (59.0, 8.0),
                (59.5, 6.9),
            ):
                corner = [(wall + 0.1, edge - r1), about((wall, edge - r1), (wall - r1, edge - r1), (wall - r1, edge), ccw=True), (wall - r1, edge),
                          (wall - r1, edge + 2.0), (wall + 0.1, edge + 2.0)]  # fmt: skip
                sections.append(([(p[0], side * p[1], *(side * b for b in p[2:])) for p in corner], -y))
            add(self, loft(self, FRONT, sections[::-1], cut=True))

    def _nub(self) -> None:
        """A nub on the axis, in a round recess, that turns in the bearing of the base."""
        down = Frame((self.AXIS_X, 0.0, 0.0), X, Z)  # its z runs down
        add(self, down.turned(self, [(3.0, -1.7), (4.55, -1.7), (4.55, 1.0), (2.62, 1.0)], cut=True))
        add(self, down.turned(self, [(0.0, -2.0), (3.04, -2.0), (2.55, 1.5), (0.0, 1.5)]))
        add(self, down.prism(self, teardrop(0, 0, 1.0), -self.LOWER, 2.5, cut=True))

    def _lip(self) -> None:
        """The wall on the side of the case bottom slopes back."""
        # the servo slides in past both walls
        add(self, front(self, rect(-51.85, -30.0, 16.2, 18.2), 82.5, 90.0, cut=True))
        add(self, front(self, rect(-49.6, -30.0, -16.7, -16.0), self.FLOOR, 90.0, cut=True))
        slant = (42.5 - 36.88) / (84.4 - 60.9)
        at = lambda y: -36.88 - (y - 60.9) * slant  # noqa: E731
        add(self, TOP.prism(self, [(at(57.0), 57.0), (0.0, 57.0), (0.0, 90.0), (at(90.0), 90.0)], 13.5, self.CRADLE_HALF + 1, cut=True))
