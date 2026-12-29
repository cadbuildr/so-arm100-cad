"""Base: two feet that lie on the table, the housing of the first servo, and the cap that
closes the bearing of the shoulder."""

from __future__ import annotations

import math

from cadbuildr.foundation.interfaces import PlaneFace

from .shared import (
    CLEARANCE, FRONT, SIDE, STS3215, TOP, Frame, HornMount, Printed, ScrewHole, ServoSeat, X, Y, Z, about, add, arc, base, common, corners, front, loft,
    make_anchor, neg, rect, rounded, teardrop,
)  # fmt: skip

#: Lower bearing of the shoulder, seen from the front (x, z).
BEARING = (0.0, 45.2)
SEAT_R, BORE_R = 10.05, 5.0  # room for the disc of the horn and for its boss
#: Screws of the cap (x, y), and the height of the joint between cap and base.
CAP_SCREWS = ((8.237, 11.0), (-8.237, 11.0))
CAP_JOINT = 50.2


class Base(base.Base):
    """Lies on the back of its feet, on the print bed and on the table.

    Part frame: x to the right, y up along the base joint, z forward along the feet.
    The servo lies in the housing, its case end at z = 10 and its output toward +y.

    Args:
        clearance: room around the base servo, per side.
    """

    designation = "SO-100 base"

    THICK, FACE = 16.0, 17.8  # front of the feet, and of the block around the bearing
    BOTTOM_R = 2.5  # round edge along the table
    OPENING_Y, OPENING_TOP = -5.0, 10.0  # the opening in front of the servo runs through the back
    LIP = (38.0, 59.6)
    HEADS = (((31.75, -7.5), 13.656, 52.0), ((27.78, 62.27), 13.0, 38.0))  # screw, start of its cone, slope of the cone
    BLOCK_R = 13.207
    LEDGE = -14.6  # the grooves stop here, above the table
    ROOF = ((9.2, 16.92), 27.88)  # of the front room: where it leaves the walls, and its ridge
    ROOF_R = 4.0

    def __init__(self, clearance: float = CLEARANCE):
        Printed.__init__(self)
        self._feet()
        self._block()
        self._housing(ServoSeat(Frame((0.0, self.SERVO_MIDDLE, self.SERVO_FLOOR), neg(X), Z), clearance=clearance))
        self._outlet()
        self._grooves()
        for side in (1, -1):
            self._windows(side, self.THICK + 0.02)
            self._foot_screws(side)
        # two small windows beside the bearing
        for side in (1, -1):
            small = [(9.86, 28.74), (12.28, 32.93), (11.21, 34.78)]
            add(self, front(self, [(side * x, z) for x, z in small][::side], self.BACK, self.THICK + 0.02, cut=True))
        r, b = self.BOTTOM_R, self.BOTTOM
        low = self.LEDGE - b
        edge = (r - math.sqrt(r * r - (r - low) ** 2), self.LEDGE)
        middle = (r - r * math.cos(math.radians(60)), b + r - r * math.sin(math.radians(60)))
        add(self, SIDE.prism(self, [(-1, b - 1), (r, b - 1), arc((r, b), middle, edge), edge, (-1, self.LEDGE)], -45, 45, cut=True))

    def _feet(self) -> None:
        r, slope = self.CORNER_R, math.sqrt(3.0)
        right, top, waist, neck = 55.46, 71.0, 43.27, 11.478
        half = [
            (waist, self.BOTTOM, r), (waist, 0.0, 2.5), (right, (right - waist) * slope, r), (right, 30.49, r),
            (right - (top - 30.49) / slope, top, r), (neck + (top - CAP_JOINT) / slope, top, r), (neck, CAP_JOINT, 2.5),
        ]  # fmt: skip
        outline = corners([*half, *((-p[0], *p[1:]) for p in reversed(half))])
        add(self, rounded(self, FRONT, outline, -self.THICK, 0.0, self.EDGE_R, high=False))

    def _block(self) -> None:
        """What stands out around the bearing, with its seat and the holes for the cap."""
        (cx, cz), r, top = BEARING, self.BLOCK_R, CAP_JOINT
        foot, side = (9.2, 25.78), (12.89, 42.32)
        outline = [
            (-foot[0], 22.0), (foot[0], 22.0), foot, about(side, BEARING, (r, cz), ccw=True), (r, cz), (r, top), (-r, top),
            about((-r, cz), BEARING, (-side[0], side[1]), ccw=True), (-side[0], side[1]), (-foot[0], foot[1]),
        ]  # fmt: skip
        add(self, front(self, outline, self.BACK + 1.0, self.FACE))

        def slot(radius):
            return [about((-radius, cz), BEARING, (radius, cz), ccw=True), (radius, cz), (radius, top + 5), (-radius, top + 5)]

        add(self, front(self, slot(BORE_R), -1.0, self.FACE + 1, cut=True), front(self, slot(SEAT_R), self.THICK, self.FACE + 1, cut=True))
        add(self, TOP.prisms(self, [teardrop(x, y, 0.75) for x, y in CAP_SCREWS], top - 12.0, top + 1, cut=True))
        for k, (x, y) in enumerate(CAP_SCREWS, 1):
            anchor = self.add_anchor(make_anchor(f"cap_screw_{k}", (x, y, top), z_axis=Z))
            self.offer(ScrewHole(size="M2", depth=12.0, thread=True), anchor, group="cap_threads")
        self.offer(PlaneFace(name="cap"), self.add_anchor(make_anchor("cap", (0.0, CAP_SCREWS[0][1], top), z_axis=Z, x_axis=X)))
        # an idler horn lies in the seat, its hub up
        bearing = self.add_anchor(make_anchor("bearing", (cx, self.THICK, cz), z_axis=Y, x_axis=X))
        self.offer(HornMount(spline=STS3215.spline, style="disc"), bearing)

    def _grooves(self) -> None:
        """The back is hollow between upright ribs."""
        half = self.RIB / 2
        ribs = [k * self.PITCH for k in range(8)]
        ribs[2:] = [self.FIRST_RIB + k * self.PITCH for k in range(6)]
        for a, b in zip(ribs, ribs[1:]):
            for side in (1, -1):
                add(self, front(self, rect(*sorted((side * (a + half), side * (b - half))), self.LEDGE, 72.0), -1.0, self.BACK, cut=True))
        # where a rib runs out in a sharp corner of the outline it ends round
        r = 1.2
        ends = [((16.18, 55.94), 1, 6.0), (((24.11, 69.51)), 1, 3.0), ((31.45, 69.51), -1, 3.0), ((39.39, 55.92), -1, 6.0),
                ((47.33, 42.18), -1, 6.0), ((55.26, 29.87), -1, 5.0)]  # fmt: skip
        for (x, z), out, up in ends:
            c, turn = (x, z), [math.radians(150.0 * k / 12) for k in range(13)]
            bow = [(c[0] + out * r * math.cos(t), c[1] + r * math.sin(t)) for t in turn]
            cut = [(x + out * (r + 0.1), z), *bow, (bow[-1][0], z + up), (x + out * (r + 0.1), z + up)]
            for side in (1, -1):
                add(self, front(self, [(side * u, w) for u, w in cut][:: side * out], -1.0, self.BACK, cut=True))
        for a, b in (((46.02, 9.28), (47.32, 7.03)), ((53.96, 21.64), (54.86, 20.09))):
            for side in (1, -1):
                cut = [a, (a[0], b[1] - 4.0), (b[0], b[1] - 4.0), b]
                add(self, front(self, [(side * u, w) for u, w in cut][::side], -1.0, self.BACK, cut=True))

    def _foot_screws(self, side: int) -> None:
        for (x, z), start, slope in self.HEADS:
            lean, end = math.tan(math.radians(slope)), self.THICK + 0.5
            hole = teardrop(side * x, z, self.FOOT_SCREW_R)
            wide = teardrop(side * x, z, self.FOOT_SCREW_R + (end - start) * lean)
            add(self, front(self, hole, -1.0, self.THICK + 1, cut=True), loft(self, FRONT, [(wide, -end), (hole, -start)], cut=True))

    def _outlet(self) -> None:
        """The end wall holds the cable of the first servo in a slot with two bends."""
        floor, top, end = 23.2, 30.95, 74.0
        cap = [(-11.0, 20.0), (11.0, 20.0), about((9.52, 25.32), (0.0, 18.66), (5.30, 29.0), ccw=True), (5.30, 29.0),
               (1.5, top), (-1.5, top), about((-5.30, 29.0), (0.0, 18.66), (-9.52, 25.32), ccw=True), (-9.52, 25.32)]  # fmt: skip
        w = 4.12 + math.sqrt(8.0)
        plan = [
            (-12.0, 63.1), (12.0, 63.1), (12.0, 71.9), about((w, 72.0), (4.12, 71.0), (4.12, end), ccw=True), (4.12, end),
            about((-4.12, end), (-4.12, 71.0), (-w, 72.0), ccw=True), (-w, 72.0), (-12.0, 71.9),
        ]  # fmt: skip
        side = [(63.0, 12.5), (69.0, 17.5), (71.9, 20.47), (end + 0.1, 22.7), (end + 0.1, 32.0), (63.0, 32.0)]
        add(self, common(common(front(self, cap, 63.0, end + 0.1), TOP.prism(self, plan, 10.0, 32.0)), SIDE.prism(self, side, -12.0, 12.0)))
        c, d = (1.55, 69.29), (-1.8, 72.8)
        slot = [
            (13.0, 61.0), (13.0, 64.9), (5.35, 64.9), about((0.55, 67.28), c, (0.0, 70.92), ccw=False),
            about((0.0, 70.92), d, (0.8, 72.8), ccw=True), (0.8, 72.8), (0.8, 75.0), (-0.8, 75.0),
            about((-0.8, 72.8), d, (-1.11, 72.08), ccw=False), about((-1.11, 72.08), c, (-0.84, 66.27), ccw=True),
            (-0.84, 66.27), (2.04, 63.99), (2.23, 63.6), (2.23, 61.0),
        ]  # fmt: skip
        add(self, TOP.prism(self, slot, floor, 40.0, cut=True))
        # the slot leans to one side at the mouth, so the cable stays in
        add(self, front(self, [(0.9, 28.8), (1.5, top), (-0.7, top), (-0.7, 30.43)], 72.3, end))
        add(self, front(self, [(-0.75, 28.1), (-0.75, 32.0), (-2.32, 32.0), (-2.32, 29.72)], 72.3, end + 1.0, cut=True))

    def _front_room(self) -> None:
        """In front of the servo: closed by a roof below the bearing, open behind it."""
        (x, z), ridge = self.ROOF
        c, low, deep = (10.25, 12.4), 10.3, 28.2
        wall = [(-x, z), about((-11.86, 13.75), (-c[0], c[1]), (-c[0], low), ccw=True), (-c[0], low), (-9.5, low), (-9.5, 0.0), (9.5, 0.0),
                (9.5, low), about((c[0], low), c, (11.86, 13.75), ccw=True), (11.86, 13.75), (x, z)]  # fmt: skip
        add(self, front(self, [*wall, (0.0, ridge)], -1.0, deep, cut=True))
        add(self, front(self, rect(-x, x, z - 1.0, CAP_JOINT + 5), self.FACE, deep, cut=True))
        # the front edge of the roof is round
        r, up = self.ROOF_R, math.hypot(x, ridge - z) / x
        sections = []
        for k in range(17):
            a = math.pi / 2 * k / 16
            lift = r * (1 - math.cos(a)) * up
            sections.append(
                ([(-x, z - 2.0), (x, z - 2.0), (x, z + lift), (0.0, ridge + lift), (-x, z + lift)], self.FACE - r + r * math.sin(a))
            )
        sections.append((sections[-1][0], self.FACE + 1.0))
        add(self, loft(self, FRONT, [(o, -y) for o, y in reversed(sections)], cut=True))

    def _cable_holes(self) -> None:
        r, lip = 6.5, 1.2
        for wall, out in ((28.2, -1), (35.2, 1)):
            add(self, self._cone_hole(-3.0, r, wall, out, lip))
        add(self, front(self, teardrop(0, -3.0, r), 28.0, 35.4, cut=True))
        z = 2.71
        add(self, self._cone_hole(z, r, 57.3, -1, lip), front(self, teardrop(0, z, r), 57.0, 67.0, cut=True))
        add(self, front(self, rect(-3.53, 3.53, 8.4, 10.5), 57.2, 63.1, cut=True))
        # toward the end of the housing the hole widens, less at its bottom than at its top
        root = math.sqrt(2.0)
        sections = []
        for k in range(17):
            y = 66.0 + 6.0 * math.sin(math.pi / 2 * k / 16)
            wide = 6.0 - math.sqrt(max(0.0, 36.0 - (y - 66.0) ** 2))
            low = 3.0 - math.sqrt(max(0.0, 9.0 - max(0.0, y - 69.0) ** 2))
            bottom, tip = z - r - low, z + root * (r + wide)
            big = (tip - bottom) / (1 + root)
            sections.append((teardrop(0, bottom + big, big), y))
        sections.append((sections[-1][0], self.END_Y + 1.0))
        add(self, loft(self, FRONT, [(o, -y) for o, y in reversed(sections)], cut=True))

    def _cone_hole(self, z: float, r: float, wall: float, out: int, lip: float):
        """The mouth of a cable hole, widened at 45 degrees where it leaves a wall."""
        ends = [(teardrop(0, z, r + lip + 0.5), -(wall + out * 0.5)), (teardrop(0, z, r), -(wall - out * lip))]
        return loft(self, FRONT, sorted(ends, key=lambda e: e[1]), cut=True)

    def _clip(self) -> None:
        """No clip: the cable lies in the front room."""


class BearingCap(Printed):
    """Closes the bearing at the front of the base over the horn of the shoulder.

    Part frame: that of the base.
    """

    designation = "SO-100 bearing cap"

    WIDTH, TOP_Z = 28.834, 59.2
    WEB = 2.0  # plastic under the screw heads

    def __init__(self):
        super().__init__()
        low, high, w = CAP_JOINT, self.TOP_Z, self.WIDTH / 2
        y0, y1 = 2.4, 17.8
        lower, upper = (9.916, 52.8, 2.6), (11.417, 56.2, 3.0)
        a = math.radians(-30.0)
        foot = [(c[0] + c[2] * math.cos(a), c[1] + c[2] * math.sin(a)) for c in (lower, upper)]
        half = [
            about((lower[0], low), lower[:2], foot[0], ccw=True), foot[0], about(foot[1], upper[:2], (w, upper[1]), ccw=True),
            about((w, upper[1]), upper[:2], (upper[0], high), ccw=True), (upper[0], high),
        ]  # fmt: skip
        left = [
            about((-upper[0], high), (-upper[0], upper[1]), (-w, upper[1]), ccw=True),
            about((-w, upper[1]), (-upper[0], upper[1]), (-foot[1][0], foot[1][1]), ccw=True), (-foot[1][0], foot[1][1]),
            about((-foot[0][0], foot[0][1]), (-lower[0], lower[1]), (-lower[0], low), ccw=True), (-lower[0], low),
        ]  # fmt: skip
        add(self, front(self, [*half, *left], y0, y1))
        add(self, FRONT.disc(self, BEARING, SEAT_R, -y1 - 1, -16.0, cut=True))
        holes = [teardrop(x, y, 1.0) for x, y in CAP_SCREWS]
        heads = [teardrop(x, y, 2.0) for x, y in CAP_SCREWS]
        add(self, TOP.prisms(self, holes, low - 1, high + 1, cut=True), TOP.prisms(self, heads, low + self.WEB, high + 1, cut=True))
        for k, (x, y) in enumerate(CAP_SCREWS, 1):
            anchor = self.add_anchor(make_anchor(f"screw_{k}", (x, y, low + self.WEB), z_axis=Z))
            self.offer(ScrewHole(size="M2", depth=self.WEB), anchor, group="screws")
        self.offer(
            PlaneFace(name="underside"), self.add_anchor(make_anchor("underside", (0.0, CAP_SCREWS[0][1], low), z_axis=neg(Z), x_axis=X))
        )
