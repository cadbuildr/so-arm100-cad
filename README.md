# SO-100 robot arm

Parametric Python CAD of the **SO-100**, the open source robot arm designed by
[RobotStudio in collaboration with Hugging Face](https://github.com/TheRobotStudio/SO-ARM100):
the follower, which does the work, and the leader, which you move by hand. Fourteen
printed parts, the servos, and six joints you can pose.

![The follower and the leader](preview.png)

[Project page](https://cadbuildr--so-arm100.cadbuildr.io/) ·
[Turn it around in 3D](https://hub.cadbuildr.com/projects/cadbuildr/so-arm100) ·
[Original project](https://github.com/TheRobotStudio/SO-ARM100)

The SO-100 is the first arm of the family. If you are about to build your first one, look at
the [SO-101](https://github.com/cadbuildr/so-arm101-cad) too: it is its successor.

## Install

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/cadbuildr/so-arm100-cad && cd so-arm100-cad
uv sync
uv run pytest
```

## Usage

```python
from cadbuildr.foundation import show
from so_arm100 import Follower, Leader, Pose, UpperArm

show(Follower())                                             # every joint at zero
show(Follower(Pose(lift=-25, elbow=20, wrist=65, grip=35)))  # angles in degrees
show(Leader(Pose(pan=30)))

show(UpperArm(clearance=0.1))                                # one part, looser pocket
show(Follower(clearance=0.1))                                # the same for the whole arm
show(Follower(longer_upper=40, longer_lower=30))             # longer links, in mm
```

**A longer arm.** `longer_upper` and `longer_lower` add up to 60 mm to the upper and the
lower arm, and everything behind them moves out. The bus cable along a link grows by the
same length: the 15 cm cable that comes with a servo is then too short there, and you have
to make one. A longer arm lifts less, bends more and tips over sooner. How much is not
worked out here, and software set up for the standard arm needs the new lengths.

**A warning you can ignore.** Building a part prints "BooleanOperation replaces the solid
built so far", with a list of dropped operations. Nothing is dropped: every shape is in the
finished part.

**If your servos do not fit.** They are pressed into their pockets, with 0.035 mm of room
per side. If your printer makes tight pockets, pass a larger `clearance`.

## Joints

| Joint | Range in degrees |
|---|---|
| `pan` | -114.6 to 114.6 |
| `lift` | -100 to 97.4 |
| `elbow` | -90 to 90 |
| `wrist` | -110.5 to 101.5 |
| `roll` | -180 to 180 |
| `grip`, follower | -11 (shut) to 114 |
| `grip`, leader's trigger | 0 to 45 |

Ranges and directions come from the original's robot description (URDF), with two ends a
little earlier, where parts meet: the lift stops 3 degrees before the upper arm reaches the
control board, and the gripper where it is shut. Zero is where it is on the SO-101, with the
upper arm up and the forearm level, so the same pose gives the same shape. The trigger's
range is that of the SO-101. An angle outside its range is refused.

The ranges are per joint: some combinations drive the arm into itself or the table. With the
other joints at zero, the hand reaches the shoulder between 80 and 90 degrees of `elbow`,
and at 90 the forearm touches the upper arm.

## Parts

| Printed part | In the code |
|---|---|
| Base, and the cap of its bearing | `Base()`, `BearingCap()` |
| Base motor holder | `BaseMotorHolder()` |
| Shoulder bracket | `ShoulderBracket()` |
| Motor holder, one for the shoulder and one for the wrist | `MotorHolder()` |
| Upper arm, lower arm | `UpperArm()`, `LowerArm()` |
| Wrist | `Wrist()` |
| Plate for the control board | `WavesharePlate()` |
| Hand with the fixed finger, moving jaw (follower) | `FollowerHand()`, `MovingJaw()` |
| Hand, handle and trigger (leader) | `LeaderHand()`, `Handle()`, `Trigger()` |

The plate, the handle and the trigger are the same on both arms of the family: they come
from the [so-arm101](https://github.com/cadbuildr/so-arm101-cad) package, as do the servo
seat, the screw holes and the cable routing.

| Bought part in the model | Library class |
|---|---|
| Feetech STS3215 servo | `cadbuildr_vendor_feetech.Sts3215` |
| Its output horn and its idler horn | `Sts3215Horn`, `Sts3215IdlerHorn` |
| The screws of its case, its horns and its mounting holes | `Sts3215CaseScrew`, `Sts3215HornScrew`, `Sts3215MountScrew` |
| The bus cable between the servos | `cadbuildr_vendor_feetech.cables.STS3215_CABLE` |
| Waveshare Bus Servo Adapter (A) | `cadbuildr.vendors.waveshare.BusServoAdapter` |
| Its four spacers and four screws | `cadbuildr.stdlib.fasteners.HexStandoff`, `PanHeadScrew` |

The full shopping list is in [bom/bom.csv](bom/bom.csv).

Good to know before you build:

- Nothing has been printed from this model yet.
- Curved faces are made of short flat steps, 16 for a quarter of a circle.
- For the leader, the
  [assembly guide](https://huggingface.co/docs/lerobot/so100) has you take the gears out of
  the servos. The model shows closed servos.
- Not in the model: power supplies and table clamps. The power and USB cables stop after
  a short piece.

## The assembly

`so_arm100/arm.py` fastens every part and every screw through an interface: a screw to its
hole, a servo to its seat, a horn to the part it turns. The output horns are the only joints
that move. The shoulder also turns on a nub in the front of the base. The horn it turns in
is the idler horn of the roll servo, which has no other use for it.

The original names no screw sizes, so they are chosen here: the M2 x 6 and M3 x 6 of the
SO-101 fit the holes, and so does an M3 x 6 for the screw that holds the cable in the lower
arm.

The wrist is thicker under the four screws of its idler horn, so an M3 x 6 goes only 1.3 mm
into the thread there. M3 x 7 is the better length if you can get it. M3 x 8 is too long: it
reaches the case of the servo.

Six bus cables make one chain: from the control board to the servo in the base, then from
servo to servo up to the hand. Each is the 15 cm cable that comes with a servo. The route is
chosen here, through the clip of the upper arm and the groove of the lower arm. In the
narrow end of the groove the three wires lie in a row; the model draws a round bundle, which
is wider than the groove there.

The plugs of the elbow servo press on the wall below them: as drawn, it stands 0.7 mm higher
than the lower edge of a plug. How far a plug stands out of the servo is an estimate. If
yours are in the way, file the edge of that wall down.

`Follower(cables=False)` leaves the cables out.

`tests/test_fasteners.py` checks that every hole has its screw and every screw enough thread,
`tests/test_cables.py` that the cables reach over the whole range of every joint and run
clear of the parts, and `tests/test_assembly.py` where every joint stands, with a search for
clashes at both ends of each range and in a few working poses. A few parts are pressed
together and share a little volume there; the test lists them.

Not remade: the `Optional` folder, the print gauges and the simulation models of the
original repository.

## Credits and licence

The SO-100 is designed by RobotStudio in collaboration with Hugging Face
([TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100), Apache-2.0).
This is an independent remake, not made, reviewed or endorsed by its authors. No original
file is bundled. Apache-2.0; see [LICENSE](LICENSE) and [NOTICE](NOTICE).
