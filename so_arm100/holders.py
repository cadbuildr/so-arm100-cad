"""Motor holders: the frames that close the open cradles over a servo."""

from __future__ import annotations

import math

from .shared import SIDE, TOP, DovetailSlot, Frame, X, Y, Z, about, add, corners, holders, loft, make_anchor, neg


class MotorHolder(holders.MotorHolder):
    """Ring that slides over a cradle and holds its servo with two screws per side.

    The axes are those of the lower arm it closes. The shoulder and the wrist use the same ring.

    Args:
        clearance: room around the servo, per side.
    """

    designation = "SO-100 motor holder"

    ROOF = 270.0

    def __init__(self, clearance: float = holders.CLEARANCE):
        super().__init__("any", clearance)

    def _thin(self) -> list:
        """The last bit of the lip slopes, and ends round."""
        x = self.X1
        return corners([(-34.2, -44.0), (-27.0, -45.72, 2.0), (x, -47.2), (x + 1, -47.2), (x + 1, -43.0), (-34.2, -43.0)])


class BaseMotorHolder(holders.BaseMotorHolder):
    """Frame that locks the base servo in the base, held by one screw per side.

    The axes are those of the base.

    Args:
        clearance: room beside the servo covers, per side.
    """

    designation = "SO-100 base motor holder"

    CORNER_R = 2.9
    SLOT = ((-20.9, 8.0), (-19.6, 8.0), (-18.4, 9.16), (-17.2, 9.16))  # height and half width
    SLOT_END = 53.54
    BOARD_Y = 62.65  # middle of the board, when its plate is home
    FAR_R = 10.0  # the low part has round corners, seen from above

    def _slot(self) -> None:
        """A slot under the floor, open at the far end, that clears the ribs of the base."""
        end, y0, y1, w, low = self.SLOT_END, self.Y0, self.Y1, self.HALF, self.BOTTOM
        levels = []
        for z, half in self.SLOT:
            start = end + (1.16 if half < 9 else 0.0)
            levels.append(([(-half, start), (half, start), (half, 80.0), (-half, 80.0)], z))
        add(self, loft(self, TOP, levels, cut=True))
        floor = self.add_anchor(make_anchor("board", (0.0, self.BOARD_Y, self.SLOT[-1][0]), z_axis=Z, x_axis=neg(Y)))
        self.offer(DovetailSlot(name="board"), floor)
        # round corners: the two far ones from above, and the lower edges of both ends
        r = self.FAR_R
        centre = (w - r, y1 - 7.5)
        reach = w - r + math.sqrt(r * r - 7.5**2)
        outside = [about((w, centre[1]), centre, (reach, y1), ccw=True), (reach, y1), (reach, y1 + 1), (w + 1, y1 + 1), (w + 1, centre[1])]
        for frame in (TOP, Frame(x=neg(X), y=Y)):
            add(self, frame.prism(self, outside, -30.0, 30.0, cut=True))
        r = self.CORNER_R
        for end, inward in ((y0, 1), (y1, -1)):
            foot, side = (end + inward * r, low), (end, low + r)
            curve = about(foot, (foot[0], side[1]), side, ccw=inward < 0)
            add(
                self,
                SIDE.prism(self, [curve, side, (end - inward, side[1]), (end - inward, low - 1), (foot[0], low - 1)], -30, 30, cut=True),
            )

    def _clip(self) -> None:
        """No clip: the cable runs along the base."""
