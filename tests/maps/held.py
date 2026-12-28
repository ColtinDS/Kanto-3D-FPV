"""Continuous motion starting one tile back, plus the scripted Oak interruption."""

from tests.emulator.maps import load, verify
from tests.emulator.probe import EWRAM, IWRAM, pos, pose, scene, snapshot, u16, v
from tests.emulator.run import capture, run

for n, x, y, k, hold, target in [
    (0, 12, 1, "DOWN", 58, 19),
    # Enter Pallet and take one more step to trigger Oak. The first frame
    # of the town can take longer than the old 56-frame input window.
    (19, 12, 38, "UP", 104, 0),
    (1, 1, 18, "R", 53, 41),
    (41, 46, 8, "L", 49, 1),
]:
    load(3, n, x, y)
    run(405)
    run(4, "R SEL")
    run(100)
    a = snapshot()
    initial = scene(a)
    assert verify(a, 1) == "on" and pos(a)[3] == n
    for f in range(240):
        at_oak = n == 19 and pos(a) == (12, 1, 3, 0)
        run(1, k if f < hold and not at_oak else "")
        a = snapshot()
        assert v(a, "visible") and pose(a)[6] == 16384 and scene(a) == initial
        assert u16(a, 0x400) == 0x1541 and u16(a, 0x40C) == 0x1B8B
        if f in (0, 60, 90, 215):
            capture(f"held{n}_{f}")
    assert pos(a)[3] == target
    if n == 19:
        assert a[IWRAM + 0xF9C] and a[EWRAM + 0x3709C]
    print(n, k, target, pos(a), pose(a)[6])
