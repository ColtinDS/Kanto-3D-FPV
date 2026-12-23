"""Extra views with a wide forest canopy, interiors and cave walls."""

from tests.emulator.maps import load, verify
from tests.emulator.probe import pos, snapshot
from tests.emulator.run import run

samples = [
    (1, 0, 7, 43),
    (1, 63, 13, 10),
    (1, 109, 10, 17),
    (1, 121, 55, 10),
    (4, 0, 4, 6),
    (4, 1, 4, 5),
    (4, 3, 6, 9),
    (5, 4, 5, 6),
    (1, 1, 8, 34),
    (5, 0, 7, 6),
]
for g, i, x, y in samples:
    load(g, i, x, y)
    run(340)
    run(4, "R SEL")
    run(93)
    for _ in range(2):
        run(4, "LEFT")
        run(49)
    run(12, "", f"room9_{g}_{i}")
    a = snapshot()
    print(pos(a), verify(a, 1))
