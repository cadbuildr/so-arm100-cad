"""Write the bills of materials: follower.csv, leader.csv and bom.csv (one of each arm)."""

import csv
from pathlib import Path

HERE = Path(__file__).parent
HEADER = ["part_number", "description", "quantity", "unit", "make", "material", "notes"]
PRINTED = "PLA"
CHECK = "size taken over from the SO-101; look first at what is in the box of your servos"

# part number, description, follower, leader, make or buy, material, notes
ITEMS = [
    ("SO100-01", "Base", 1, 1, "make", PRINTED, "Base"),
    ("SO100-02", "Bearing cap", 1, 1, "make", PRINTED, "BearingCap"),
    ("SO100-03", "Base motor holder", 1, 1, "make", PRINTED, "BaseMotorHolder"),
    ("SO100-04", "Shoulder bracket", 1, 1, "make", PRINTED, "ShoulderBracket"),
    ("SO100-05", "Motor holder", 2, 2, "make", PRINTED, "MotorHolder (one for the shoulder servo, one for the wrist servo)"),
    ("SO100-06", "Upper arm", 1, 1, "make", PRINTED, "UpperArm"),
    ("SO100-07", "Lower arm", 1, 1, "make", PRINTED, "LowerArm"),
    ("SO100-08", "Wrist", 1, 1, "make", PRINTED, "Wrist"),
    ("SO100-09", "Board plate", 1, 1, "make", PRINTED, "WavesharePlate (from the so-arm101 package)"),
    ("SO100-10", "Hand with the fixed finger", 1, 0, "make", PRINTED, "FollowerHand"),
    ("SO100-11", "Moving jaw", 1, 0, "make", PRINTED, "MovingJaw"),
    ("SO100-12", "Hand, leader", 0, 1, "make", PRINTED, "LeaderHand"),
    ("SO100-13", "Handle", 0, 1, "make", PRINTED, "Handle (from the so-arm101 package)"),
    ("SO100-14", "Trigger", 0, 1, "make", PRINTED, "Trigger (from the so-arm101 package)"),
    (
        "STS3215-C001",
        "Feetech STS3215 servo, 7.4 V, gear 1:345",
        6,
        6,
        "buy",
        "",
        "cadbuildr_vendor_feetech.Sts3215, Sts3215Horn and Sts3215IdlerHorn; both horns and the four screws of the case (Sts3215CaseScrew) come with the servo; the idler horn of the roll servo goes into the bearing of the base",
    ),
    ("Bus Servo Adapter (A)", "Waveshare servo control board, 42 x 33 mm", 1, 1, "buy", "", "cadbuildr.vendors.waveshare.BusServoAdapter"),
    (
        "",
        "Hex spacer M2.5 x 6, female-female",
        4,
        4,
        "buy",
        "",
        "cadbuildr.stdlib.fasteners.HexStandoff; pressed into the board plate; size chosen here",
    ),
    (
        "",
        "Pan head screw M2.5 x 4",
        4,
        4,
        "buy",
        "steel",
        "cadbuildr.stdlib.fasteners.PanHeadScrew; holds the control board; size chosen here",
    ),
    (
        "FEETECH-5264-3P-15CM",
        "Servo bus cable, 15 cm, 3-pin plugs",
        6,
        6,
        "buy",
        "",
        "cadbuildr_vendor_feetech.cables.STS3215_CABLE; one comes with each servo; board to servo 1, then servo to servo",
    ),
    (
        "",
        "Power supply for the servos",
        1,
        1,
        "buy",
        "",
        "5.5 x 2.1 mm elbow plug, or a straight one with an elbow adapter; to suit the servo voltage; the 3D model has the plug and the start of its cable",
    ),
    ("", "USB-C cable", 1, 1, "buy", "", "to the computer; the 3D model has the plug and the start of the cable"),
    ("", "Table clamp", 2, 2, "buy", "", "any clamp for the table edge; not in the 3D model"),
    (
        "",
        "Screw M3 x 6",
        51,
        47,
        "buy",
        "steel",
        f"cadbuildr_vendor_feetech.Sts3215HornScrew; horns, 9 per servo or 5 where there is one horn, and one that holds a cable in the lower arm; {CHECK}",
    ),
    (
        "",
        "Screw M2 x 6, self-tapping",
        28,
        29,
        "buy",
        "steel",
        f"cadbuildr_vendor_feetech.Sts3215MountScrew; servos in the prints, base motor holder, bearing cap and handle; {CHECK}",
    ),
]


def write(name: str, count) -> None:
    with open(HERE / name, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["find_number", *HEADER])
        rows = [i for i in ITEMS if count(i)]
        for n, i in enumerate(rows, 1):
            out.writerow([n, i[0], i[1], count(i), "ea", *i[4:]])


write("follower.csv", lambda i: i[2])
write("leader.csv", lambda i: i[3])
write("bom.csv", lambda i: i[2] + i[3])
