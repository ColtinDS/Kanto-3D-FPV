"""Traverse directly connected land edges on an offline test copy.
Check every video frame, including the route banner and the first new projection.
Map group 3 contains Kanto and the islands. Excludes surf, warp and ferry travel.
"""

import struct
import sys

import target

from tests.emulator.maps import at, field, load, maps, verify
from tests.emulator.probe import EWRAM, pos, pose, snapshot, sym, u16, u32
from tests.emulator.run import capture, data, run


def group(n):
    return at(at(target.ROM_gMapGroups + 12) + 4 * n)


def hw(n):
    return struct.unpack_from("<ii", data, at(group(n)) & 0xFFFFFF)


def lanes(n):
    m = group(n)
    q = at(m + 12)
    if not q:
        return
    w, h = hw(n)
    for r in range(at(q + 4), at(q + 4) + 12 * at(q), 12):
        d, o, g, t = struct.unpack_from("<iiBB", data, r & 0xFFFFFF)
        if g != 3 or d > 4:
            continue
        w1, h1 = hw(t)

        def tile(i, x, y):
            a = at(at(at(group(i)) + 12) + 2 * (y * hw(i)[0] + x), "H")
            bank = at(at(group(i)) + 16 + 4 * ((a & 1023) >= 640))
            b = at(at(bank + 20) + 4 * ((a & 1023) % 640), "B")
            return (
                not (a & 0xC00)
                and a >> 12 != 1
                and b in [0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
            )

        good = []
        for k in range(max(o, 0), min(w, w1 + o) if d < 3 else min(h, h1 + o)):
            x, y = [(), (k, h - 1), (k, 0), (0, k), (w - 1, k)][d]
            u, v = [(), (k - o, 0), (k - o, h1 - 1), (w1 - 1, k - o), (0, k - o)][d]
            if tile(n, x, y) and tile(t, u, v):
                good.append((x, y, u, v))
        if good:
            yield t, d, good


def check(n, t, d, lane, button):
    x, y, u, vv = lane
    # The script warp entry takes signed bytes. Reach y=159 from Route 18.
    south_edge = (n, t, y) == (35, 36, 159)
    if south_edge:
        load(3, t, u, vv)
    else:
        load(3, n, x, y)
    # At frame 350 this strafe triggers a wild Pidgey in the grass.
    # Start one frame later so the full crossing stays on the field.
    run(351 if (n, t, button) == (0, 19, "R") else 350)
    assert field(snapshot()), ("spawn blocked by event", n, x, y)
    run(4, "R SEL")
    run(85)
    if south_edge:
        run(10, "DOWN")
        run(96)
    edge = [-1, 1, 3, 2, 0][d]
    look = (edge - {"UP": 0, "DOWN": 2, "R": 1, "L": -1}[button]) % 4
    for _ in range((1 - look) % 4):
        run(3, "LEFT")
        run(45)
    a = snapshot()
    assert pos(a) == (x, y, 3, n) and verify(a, 1) == "on" and pose(a)[6] == look << 14
    initial = u32(a, sym["sc"])
    crossed = popup = None
    for f in range(195):
        run(1, button if crossed is None and f < 24 else "")
        a = snapshot()
        if pos(a)[3] == t and crossed is None:
            crossed = f
        assert verify(a, 1) == "on" and u32(a, sym["sc"]) == initial and pose(a)[6] == look << 14, (
            n,
            t,
            f,
            pos(a),
            hex(u16(a, 0x400)),
            pose(a)[6],
        )
        assert u16(a, 0x40C) == 0x1B8B
        if a[EWRAM + 0x204B4 + 12] == 0 and u16(a, EWRAM + 0x204B4 + 18) == 1:
            if popup is None:
                popup = f
            if f == popup + 55 and n in [0, 1, 14, 17, 19, 41, 47, 62, 63]:
                capture(f"cross{n}_{t}_{button}")
    assert crossed is not None and pos(a) == (u, vv, 3, t), (n, t, button, pos(a), lane, crossed)
    assert pose(a)[7:] == (120, 0)
    return (n, t, x, y, u, vv, button, look * 90, crossed, popup, 195)


if __name__ == "__main__":
    a, b = map(int, sys.argv[1:3])
    cases = [
        (n, t, d, good[len(good) // 2]) for i, n, *_ in maps() if i == 3 for t, d, good in lanes(n)
    ]
    tests = [(*row, "DOWN") for row in cases]
    tests += [
        (*row, key)
        for row in cases
        if row[:2] in [(0, 19), (19, 0), (1, 41), (41, 1), (14, 49), (63, 17)]
        for key in ("UP", "L", "R")
    ]
    print("cases", len(tests))
    errors = 0
    with open(f"cross_{a}.tsv", "w") as out:
        for row in tests[a:b]:
            try:
                result = check(*row)
                print(*result, sep="\t", file=out, flush=True)
                print("passed", result, flush=True)
            except AssertionError as e:
                errors += 1
                print("FAILED", row, e, flush=True)
    assert not errors, errors
