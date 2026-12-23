"""Walk through an emulator-only selection of camera positions on live maps."""

import sys

from tests.emulator.maps import field, load
from tests.emulator.probe import pos, pose, scene, snapshot, u16, v
from tests.emulator.run import capture, run

label = "side-"


def dump(a):
    t = scene(a)
    for m in [
        0x2,
        0x3,
        0x284,
        0x2AD,
        0x2A5,
        0x2A0,
        0x298,
        0x291,
        0x289,
        0x2A4,
        0x29C,
        0x294,
        0x28B,
        0x2C8,
        0x2C0,
        0x2B8,
        0x2B0,
    ]:
        n = a[t + 8 + 416 + m]
        if not n:
            continue
        p = t + 1448 + (n - 1) * 256
        items = set(a[p : p + 256])
        lookup = {v: "0123456789abcdefghijklmnopqrstuvwxyz"[i] for i, v in enumerate(sorted(items))}
        print(hex(m), " ".join(k + ":" + hex(v) for v, k in lookup.items()))
        for y in range(16):
            print("".join(lookup[b] for b in a[p + 16 * y : p + 16 * y + 16]))


def place(name, city, x, y, turns):
    load(3, city, x, y)
    if city == 15:
        run(310)
        for j in range(90):
            if field(snapshot()):
                break
            run(4, "B" if j % 3 else "A")
            run(20)
        run(30)
        x -= 1
    else:
        run(410)
    run(4, "R SEL")
    run(110)
    for _ in range((turns + (pose(snapshot())[6] >> 14) - 1) % 4):
        run(4, "LEFT")
        run(55)
    run(55)
    for attempt in range(9):
        a = snapshot()
        if (
            pose(a)[6:] == (((1 - turns) & 3) * 16384, 120, 0)
            and u16(a, scene(a) + 57812) == 120
            and not v(a, "complete")
        ):
            break
        run(20)
    else:
        raise AssertionError((name, pose(a)))
    capture(label + name)
    assert pos(a) == (x, y, 3, city) and v(a, "visible") == 1, (name, pos(a))
    if "details" in sys.argv:
        dump(a)


if __name__ == "__main__":
    for case in [
        ("gate", 0, 12, 5, 2),
        ("grass", 0, 12, 2, 2),
        ("path", 0, 12, 3, 2),
        ("exit", 0, 12, 0, 2),
        ("edge", 0, 12, 1, 2),
        ("route", 19, 12, 39, 2),
        ("row", 0, 10, 5, 2),
        ("west", 0, 2, 6, 1),
        ("east", 0, 12, 6, 3),
        ("front", 0, 7, 10, 2),
        ("sign", 0, 9, 15, 2),
        ("signback", 0, 9, 8, 0),
        ("lane", 0, 11, 10, 2),
        ("lab", 0, 10, 12, 1),
        ("labfront", 0, 16, 15, 2),
        ("redback", 0, 7, 2, 0),
        ("opposite", 0, 11, 6, 1),
        ("labside", 0, 21, 12, 3),
    ]:
        place(*case)
