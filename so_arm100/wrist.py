"""Wrist: turns on the lower arm and holds the servo that rolls the gripper."""

from __future__ import annotations

import math
from dataclasses import replace

from .shared import CLEARANCE, SIDE, STS3215, TOP, Frame, Printed, ServoSeat, X, Y, Z, about, add, arc, common, driven, front, horn_holes, loft, neg, rect, rounded, wrist  # fmt: skip

DOWN = ((13.85, 3.4), (17.54, 12.7), (8.31, 16.45), (11.13, 23.5))  # flank of a tine, y and z: foot, centre of the hollow, its top, disc


class Wrist(wrist.Wrist):
    """Yoke around the wrist servo with the roll servo hanging below it.

    Part frame: x along the wrist joint, z up through it (the joint is at z = 28),
    y across. The roll servo goes in from +x and has its output toward -z. The
    front tine is a spool: the cable of the arm winds in its groove as the wrist turns.

    Args:
        clearance: room around the roll servo, per side.
    """

    designation = "SO-100 wrist"

    EDGE_R = 0.8  # outer edges of both tines
    #: The narrow foot of the back tine: x, and its half width at the levels of z in FOOT_Z.
    FOOT_Z = (-6.9, -4.0, 0.0, 3.0, 4.5, 6.2, 8.25, 9.5, 11.0, 12.5)
    FOOT = (
        (-28.2, (9.6, 9.15, 7.36, 6.02, 5.6, 5.1, 4.9, 5.1, 5.6, 6.2)),
        (-27.0, (9.7, 9.45, 7.86, 6.46, 5.85, 5.27, 4.95, 5.15, 5.65, 6.25)),
        (-25.0, (10.86, 10.1, 8.42, 6.9, 6.13, 5.57, 5.45, 5.61, 6.0, 6.45)),
        (-22.0, (11.72, 11.0, 9.38, 7.78, 6.72, 6.0, 5.72, 5.77, 6.1, 6.68)),
        (-19.0, (12.58, 11.84, 10.26, 8.68, 7.56, 6.66, 6.13, 6.06, 6.23, 6.67)),
        (-16.0, (13.37, 12.55, 11.05, 9.6, 8.74, 7.51, 6.73, 6.55, 6.55, 6.65)),
        (-14.0, (13.8, 13.05, 11.8, 10.6, 9.8, 7.7, 6.0, 5.6, 5.5, 5.5)),
        (-12.0, (14.13, 13.5, 12.45, 11.4, 10.83, 0.6, 0.5, 0.5, 0.5, 0.5)),
    )
    #: Its round back (x, z), from the bottom up.
    BACK = ((-22.0, -15.4), (-23.99, -13.34), (-25.33, -11.17), (-26.42, -8.86), (-27.25, -6.44), (-27.79, -3.96), (-28.05, -1.42), (-28.05, 1.13),
            (-27.8, 3.66), (-27.34, 6.16), (-27.1, 8.35))  # fmt: skip
    #: The groove of the spool: radius and x.
    GROOVE = ((11.86, 25.0), (5.0, 32.0), (5.0, 32.8), (12.0, 32.8), (12.0, 36.0), (25.81, 36.0), (25.81, 35.2), (24.6, 35.12), (23.1, 34.78),
              (21.1, 33.85), (19.34, 32.45), (12.71, 25.59), (12.35, 25.36), (12.0, 25.29))  # fmt: skip

    def __init__(self, clearance: float = CLEARANCE):
        Printed.__init__(self)
        self._body()
        self._tines()
        fit = replace(STS3215, screw_web=2.5, bottom_relief=(18.0, STS3215.bottom_relief[1]))
        seat = ServoSeat(Frame((self.SERVO[0], 0.0, self.SERVO[1]), neg(Y), neg(X)), fit, clearance)
        self._pads()
        self._servo_room(seat)
        add(self, front(self, [(3.35, 4.3), (3.4, 4.3), (3.95, 4.8), (3.95, 5.65), (3.35, 5.65)], -3.5, 3.5))  # the front of the collar
        self._horns()
        # windows on both sides
        window = [(17.68, -12.82), (27.2, -4.25), (27.2, 0.0), (22.95, 0.0), (13.2, -8.78)]
        for down in (0.0, 13.79):
            add(self, front(self, [(x, z - down) for x, z in window], -20, 20, cut=True))
        # the step for the cover of the servo is wider at the front
        add(self, TOP.prism(self, rect(30.06, 36.0, -9.0, 9.0), 1.0, 3.4, cut=True))
        # the ceiling rises at the back of the hatch
        add(self, front(self, [(-11.92, 1.45), (-9.7, 3.5), (-9.7, 1.45)], -8.0, 8.0, cut=True))
        seat.interface(self, "top")  # the screws are on the side of the output

    def _pads(self) -> None:
        """Flat pads on both sides, and a collar around the cable hole in the ceiling."""
        pad = [(-9.3, -19.24), (-6.48, -19.24), (-6.48, -20.6), (-3.05, -20.6), (-2.3, -19.64), (-0.7, -19.64), (-0.7, -20.04), (9.62, -20.04), (9.38, -6.48),
               (7.63, -6.48), (7.63, -5.76), (1.12, -5.76), (0.4, -6.48), (0.13, -6.48), (0.02, -1.98), (-1.5, -1.98), (-1.5, -6.48), (-2.3, -6.48), (-2.3, -7.08),
               (-3.47, -7.08), (-3.53, -5.48), (-6.48, -5.48), (-6.48, -7.08), (-9.3, -7.08)]  # fmt: skip
        # the ceiling is flat between the tines
        flat = [(-12.6, 5.9), (-11.5, 5.55), (-10.17, 5.28), (-8.0, 5.17), (-3.0, 5.26), (0.0, 5.44), (4.5, 5.65), (4.5, 9.0), (-12.6, 9.0)]
        add(self, front(self, flat, -4.6, 4.6, cut=True))
        for side in (1, -1):
            add(self, front(self, pad, *sorted((side * 14.0, side * 16.0))))
        add(self, TOP.disc(self, (0, 0), 3.95, 4.0, 5.78))
        add(self, TOP.disc(self, (0, 0), 1.4, 1.0, 9.0, cut=True))

    def _tines(self) -> None:
        e, out, joint = self.EDGE_R, self.OUTER, self.JOINT_Z
        foot, centre, hollow, disc = DOWN

        def side(p) -> tuple:
            return (-p[0], p[1])

        top = [about(disc, (0.0, joint), side(disc), ccw=True)]
        # front tine: a disc on a neck that spreads to the full width of the body
        neck = [
            *top,
            side(disc),
            about(side(hollow), side(centre), side(foot)),
            side(foot),
            (-foot[0], 1.6),
            (foot[0], 1.6),
            about(foot, centre, hollow),
            hollow,
        ]
        add(self, rounded(self, SIDE, neck, self.INNER, self.END_X, e, high=False))
        spool = Frame((0.0, 0.0, joint), Y, Z)
        add(self, spool.turned(self, list(self.GROOVE), cut=True))
        # back tine: the same disc on a narrower neck
        waist = (6.35, 11.68)
        add(self, rounded(self, SIDE, [*top, side(disc), side(waist), waist], -out, -self.INNER_LOW, e, high=False))

        def section(widths) -> list:
            half = list(zip(widths, self.FOOT_Z))
            return [*half, *(side(p) for p in reversed(half))]

        low = -self.INNER_LOW
        hollow = arc((low, 12.26), (-15.56, 8.59), (-12.75, 6.01))  # between the tine and the ceiling
        room = [*self.BACK, (-self.OUTER, 13.0), (low, 13.0), hollow, (-12.75, 6.01), (-12.1, 5.72), (-12.1, -15.4)]
        add(self, common(loft(self, SIDE, [(section(widths), x) for x, widths in self.FOOT]), front(self, room, -20, 20)))

    def _horns(self) -> None:
        r, seat = STS3215.horn_disc_r, self.INNER
        for side in (1, -1):
            # z points out of the tine on both sides, x is up
            frame = Frame((0.0, 0.0, self.JOINT_Z), Y if side > 0 else neg(Y), Z)
            add(self, frame.disc(self, (0, 0), r, 10.0, seat, cut=True))
            add(self, frame.prism(self, rect(-15, 15, -7.4, 15), 10.0, seat, cut=True))
            # the screw of the horn slides in from +y
            add(self, frame.disc(self, (0, 0), 4.2, seat - 1, seat + 2.0, cut=True))
            add(self, frame.prism(self, rect(*sorted((0.0, side * 15.0)), -3.1, 3.1), seat - 1, seat + 2.0, cut=True))
            name, web = ("horn", 3.0) if side < 0 else ("idler_horn", 4.74)
            horn_holes(self, frame, seat, self.END_X if side > 0 else self.OUTER, web=web, roof=None, radii=(1.6, 2.7), name=name)
            if side > 0:  # the seats of these four are cones
                reach = STS3215.horn.pcd / 2 * math.sqrt(0.5)
                for u in (-reach, reach):
                    for v in (-reach, reach):
                        add(self, frame.cone(self, (u, v), 1.55, seat + 3.55, 2.69, seat + 4.76, cut=True))
        # the joint can be seen through the spool
        add(self, SIDE.disc(self, (0, self.JOINT_Z), 1.6, seat, 40.0, cut=True))
        driven(self, (0.0, 0.0, self.JOINT_Z), neg(X), neg(Z))
