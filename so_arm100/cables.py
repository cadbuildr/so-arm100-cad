"""The cables of the SO-100: the same chain as on the SO-101, on another way through the parts.

The cable from the shoulder to the elbow runs through the clip on the upper arm. The one
from the elbow to the wrist lies in a groove of the lower arm, where a screw keeps it.
"""

from __future__ import annotations

from .shared import cables

Tip = cables.Tip

_KEPT = {c.name: c for c in cables.CABLES}


def _tail(name, kind, port, connector, along, elbow=()) -> cables.Cable:
    """A cable that leaves the board to the side, drops to the table and stops behind the arm."""
    x, y, z = along[-1]
    a = Tip("board", port, along, "base", connector, elbow=elbow)
    return cables.Cable(name, kind, a, Tip("base", ((x, y, z - 65.0), (0.0, 0.0, 1.0)), plug=None))


#: The same for both arms, from the control board to the hand.
WIRING = (
    _KEPT["BUS-PAN"],
    cables.bus(
        "BUS-LIFT",
        Tip(
            "servo_pan",
            "socket_2",
            ((8.7, 25.3, 27.7), (13.3, 23.5, 27.1), (18.2, 26.1, 27.5), (22.1, 33.2, 22.6), (32.5, 43.5, 28.3)),
            "base",
        ),
        Tip("servo_lift", "socket_2", ((-36.0, 88.4, 24.9), (-31.0, 85.5, 28.5)), "shoulder"),
    ),
    cables.bus(
        "BUS-ELBOW",
        Tip("servo_lift", "socket_1", ((-46.6, 86.2, 23.8),), "shoulder"),
        Tip(
            "servo_elbow",
            "socket_1",
            (
                (-35.1, 26.2, -20.3),
                (-27.7, 26.1, -20.1),
                (-7.9, 25.9, -19.6),
                (18.5, 25.7, -18.8),
                (36.8, 25.7, -26.84),
                (37.4, 25.8, -28.4),
            ),
            "upper_arm",
        ),
    ),
    cables.bus(
        "BUS-WRIST",
        Tip("servo_elbow", "socket_2"),
        Tip(
            "servo_wrist",
            "socket_1",
            (
                (-56.3, -33.4, -21.0),
                (-54.3, -39.4, -21.6),
                (-41.5, -41.8, -20.2),
                (-33.1, -43.6, -16.3),
                (-26.1, -46.3, -14.5),
                (-4.8, -45.5, -19.4),
                (6.0, -41.4, -20.7),
                (22.6, -37.6, -20.7),
                (33.7, -37.6, -25.5),
            ),
            "lower_arm",
        ),
    ),
    cables.bus("BUS-ROLL", Tip("servo_wrist", "socket_2"), Tip("servo_roll", "socket_2", ((-15.2, 8.9, 17.8), (29.2, 11.0, 8.7)), "wrist")),
    cables.bus(
        "BUS-GRIP",
        Tip("servo_roll", "socket_1", ((-14.5, -8.8, 14.4), (-4.8, -20.0, 9.2)), "wrist"),
        Tip("servo_grip", "socket_1", ((-3.8, 26.0, 20.0), (10.8, 27.4, 12.8)), "roll"),
    ),
    _tail("POWER", "dc-power-cable", "port_J-DC", "barrel-5.5x2.1-elbow", ((-27.2, 2.2, -33.9),), elbow=(0.0, -1.0, 0.0)),
    _tail("USB", "usb-c-cable", "port_J-USB", "usb-c", ((-46.0, 73.95, -30.0), (-46.0, 2.0, -30.0))),
)
