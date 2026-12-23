"""Compare an actual Route 1 ledge jump and the blocked approach from below."""

from tests.emulator.maps import load
from tests.emulator.probe import pos, snapshot, v
from tests.emulator.run import run

for viewing in (0, 1):
    for start, button in ((4, "UP" if viewing else "DOWN"), (6, "DOWN" if viewing else "UP")):
        load(3, 19, 12, start)
        run(350)
        run(4, "R SEL" if viewing else "")
        run(120)
        a = snapshot()
        assert pos(a) == (12, start, 3, 19) and v(a, "visible") == viewing
        run(14, button)
        run(64)
        a = snapshot()
        print("first person" if viewing else "overhead", start, pos(a))
        assert pos(a) == (12, 6, 3, 19)
