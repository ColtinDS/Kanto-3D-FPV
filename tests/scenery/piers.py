"""Ferry gates are north entrances. Check each one and the split pier."""

import struct

from tests.emulator.probe import scene
from tests.emulator.run import capture
from tests.scenery.facades import first, geom

for n, x, y in [
    (12, 12, 18),
    (13, 10, 8),
    (49, 12, 13),
    (15, 10, 28),
    (16, 12, 14),
    (18, 11, 23),
    (17, 16, 13),
]:
    w, h, cell, doors = geom(3, n)
    assert cell(x, y) & 1023 in (0x2B5, 0x2F9, 0x2E4)
    pts = [(x + int(n == 15), k) for k in range(max(0, y - 6), y + 1) if not cell(x, k) & 3072]
    a, px, py = first(3, n, pts, 0)
    s = scene(a)
    assert struct.unpack_from("<hh", a, s + 66028 + 8 * 24) == (x + 7, y + 7)
    assert a[s + 1448 + 199 * 256 + 16] == 9
    capture("pier10_%d" % n)
    print(n, px, py)
a, x, y = first(3, 46, [(12, 8), (12, 6), (10, 7)], 2)
assert struct.unpack_from("<hh", a, scene(a) + 66028 + 8 * 24) == (19, 5)
capture("pier10_reverse")
