"""The two long links: upper arm and lower arm."""

from __future__ import annotations

import math

from .shared import FRONT, TOP, Frame, ScrewHole, Y, add, cable_clip, corners, front, links, loft, make_anchor, neg, rect

ALONG = (0.915, 0.0, -0.403)  # the slope of the fork, which the cable follows


class UpperArm(links.UpperArm):
    """Link between the shoulder and the elbow.

    Part frame: x along the link, y up from the print bed, z along the joint axes.
    The elbow servo lies in the cradle at the back; the fork at the front is
    screwed to the horns of the shoulder servo.

    Args:
        clearance: room around the servo, per side. Raise it if servos do not go in.
        longer: mm added between the window and the fork, 0 to 60.
    """

    designation = "SO-100 upper arm"

    OUTER = 35.0
    FLANK = ((-19.46, 25.0), (22.51, 35.0))
    CORNER_R = 0.0
    DIP, WALL_R = 0.0, 5.0

    def _clip(self) -> None:
        """The clip for the servo cable stands on top, along the inside of the fork."""
        across = (ALONG[2], 0.0, -ALONG[0])
        cable_clip(self, Frame((27.69 + self.longer, 24.0, -22.83), ALONG, across), 10.5, ramp=False, height=4.0, gap=1.8)


class LowerArm(links.LowerArm):
    """Link between the elbow and the wrist.

    Part frame: x along the link, y up, z along the joint axes. The wrist servo is
    pushed into the open cradle at the back and held there by a motor holder; the
    fork at the front is screwed to the horns of the elbow servo.

    Args:
        clearance: room around the servo, per side.
        longer: mm added between the window and the fork, 0 to 60.
    """

    designation = "SO-100 lower arm"

    OUTER, UNDER = 35.0, 25.0
    CORNER_R = 5.0
    FLANK = ((-19.4, 25.0), (22.45, 35.0, 5.05))
    FLANK_UNDER = ()
    LEAN = -0.92
    WINDOW_END = -10.85
    CABLE_SCREW = 6.0  # length of the screw beside the groove

    def _cradle_end(self, y0: float, y1: float, half: float) -> list:
        """The round edges on the side of the case end meet the flanks at an angle."""
        wide = half + 1.95  # the flanks are cut off, see _flanks
        upper = [(y1 - 6.0, half - 0.02), (y1, half - 0.02, links.EDGE)]
        lower = [(y0, wide, links.EDGE), (y0 + 6.5, wide)]
        return corners([*((y, -z, *r) for y, z, *r in (*lower, *upper)), *reversed((*lower, *upper))])

    def _flanks(self, back: float, step: float, half: float, r: float = 3.0) -> None:
        """Cut the cradle to its width, with round edges at the back."""
        turn = [math.pi / 2 * k / 16 for k in range(17)]
        edge = [(back + r * (1 - math.cos(a)), half - r * (1 - math.sin(a))) for a in turn]
        for side in (1, -1):
            line = [
                (back - 1.0, half - r - 0.02),
                (back, half - r - 0.02),
                *edge[1:],
                (step - 0.02, half),
                (step - 0.02, half + 5.0),
                (back - 1.0, half + 5.0),
            ]
            add(self, front(self, [(x, side * z) for x, z in line][::side], -45.0, -19.0, cut=True))

    def _below_case(self) -> list:
        """The corner below the servo is bevelled."""
        return [(-54.85, -46.0), (-25.85, -46.0), (-25.85, -44.0), (-54.85, -37.06)]

    def _clearance_cut(self) -> None:
        self._flanks(-53.85, -25.85, 23.0)
        # the bevel runs on to the window, and the pocket is open at the back
        add(self, TOP.prism(self, [(-34.86, -46.0), (-25.85, -46.0), (-25.85, -44.0), (-34.86, -41.844)], -17.0, 0.0, cut=True))
        add(self, TOP.prism(self, rect(-54.85, -52.0, -40.0, -27.95), -18.3, -16.0, cut=True))
        # the closed side of the cradle opens a little toward the beam
        add(self, TOP.prism(self, [(-34.86, -45.0), (-34.86, -41.05), (-31.46, -44.0), (-30.6, -45.0)], 0.0, 16.6, cut=True))

    def _clip(self) -> None:
        """A groove for the servo cable: it gets deeper toward the fork and leaves through the side."""
        more = self.longer
        near, far = 18.1 + more, 22.6 + more
        levels = [(-11.3, -43.85, -22.2, -17.55), (near, -36.84, -21.5, -19.97), (far, -35.9, -21.5, -19.97)]
        side = Frame(x=Y, y=(0.0, 0.0, 1.0))
        add(self, loft(self, side, [([(-46.0, a), (y, a), (y, b), (-46.0, b)], x) for x, y, a, b in levels], cut=True))
        way = [(22.0, -19.97), (22.75, -19.97, 2.0), (35.5, -25.55), (31.9, -25.55), (22.85, -21.5, 2.0), (22.0, -21.5)]
        add(self, front(self, corners([(x + more, *rest) for x, *rest in way]), -46.0, -36.05, cut=True))
        # a screw keeps it there: its head reaches over the groove
        spot, tip = (24.72 + more, -18.22), -36.07
        add(self, FRONT.disc(self, spot, 3.5, 41.0, 46.0, cut=True), FRONT.disc(self, spot, 1.05, -tip, 42.0, cut=True))
        seat = self.add_anchor(make_anchor("cable_screw", (spot[0], tip - self.CABLE_SCREW - 0.05, spot[1]), z_axis=neg(Y)))
        self.offer(ScrewHole(size="M3", depth=self.CABLE_SCREW, thread=True), seat, group="cable_screw")
