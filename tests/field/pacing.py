"""Count completed perspectives during camera movement. mGBA emulated frames."""

import sys

from tests.emulator.probe import pose, snapshot, v
from tests.emulator.run import run

assert "pallet" in sys.argv and "fixture" in sys.argv
run(330)
for key, pad in [("R SEL", "UP")]:
    run(4, key)
    run(100)
    last = 0
    count = 0
    for frame in range(240):
        if key == "R SEL":
            pad = "UP" if (frame // 52) % 2 == 0 else "DOWN"
        run(1, pad)
        x = snapshot()
        assert v(x, "visible") == 1
        col = pose(x)[-1]
        if col < last:
            count += 1
        last = col
    print(key, count, "renders over 240 emulated frames")
