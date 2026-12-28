"""Inspect the complete indoor statue inventory in a live first-person scene."""
import struct
from collections import Counter

import target

from tests.emulator.maps import at, data, maps
from tests.emulator.probe import EWRAM, scene, shot, u32
from tests.maps.details import TEXTURES, look, rendered
from tests.maps.interiors import intact


def statues():
    for g, n, *_ in maps():
        hdr = at(at(target.ROM_gMapGroups + g * 4) + n * 4)
        w, h, _, raw, pri, sec = struct.unpack_from("<6I", data, at(hdr) & 0xffffff)
        if pri != target.ROM_gTileset_Building:
            continue
        cells = struct.unpack_from(f"<{w*h}H", data, raw & 0xffffff)

        def overlay(m):
            addr = at((pri if m < 640 else sec) + 12) + 16 * (m % 640)
            return struct.unpack_from("<4H", data, (addr & 0xffffff) + 8)

        tops = {i for i, c in enumerate(cells) if overlay(c & 1023) == (0x100, 0x101, 0x110, 0x111)}
        feet = {i for i, c in enumerate(cells) if overlay(c & 1023)[0] in (0x120, 0x306)}
        hidden = {i for i, c in enumerate(cells) if c & 1023 == 0x290 and cells[i-w] & 1023 == 0x240}
        assert feet | hidden == {i+w for i in tops}
        for i in sorted(feet | hidden):
            assert cells[i] & 0xc00
            yield g, n, i % w, i // w, bool(cells[i-w] & 0xc00)


def check():
    items = list(statues())
    assert Counter(g for g, *_ in items) == {1: 10, 5: 2, 6: 2, 7: 2, 9: 2, 10: 2,
                                            11: 2, 12: 2, 13: 2, 14: 2, 28: 6}
    for g, n, x, y, wall in items:
        # Face each base from a clear approach. The near row of Lance's
        # hall is partially obscured by the wall in the overhead view.
        if (g == 1 and y != 17) or (g == 28 and y == 9):
            px, py, face = x, y - 3, 1
        elif g == 28 and y == 6:
            px, py, face = 7, y, 2 if x == 3 else 0
        elif g == 7:
            px, py, face = 8, y, 2 if x == 6 else 0
        else:
            px, py, face = x, y + (3 if g in (13, 14, 28) else 2), 3
        name = f"statue-{g}-{n}-{x}-{y}"
        s = look(g, n, px, py, face, name)
        intact(s)
        assert rendered(s, x, y) >> 8 == 2, name
        assert rendered(s, x, y-1) >> 8 == (60 if wall else 0), name
        prop = scene(s) + TEXTURES + 139 * 256
        for side in range(4):
            assert u32(s, shot(s) + 168 + 4 * (15 * side + 2)) == prop - EWRAM + 0x02000000
        cols = [s[k:k+64] for k in range(prop, prop+1024, 64)]
        assert all(col[63] == 32 and max(col[:32]) < 16 for col in cols)
        assert all(sum(bool(col[h]) for h in range(start, start+16) for col in cols) > 60
                   for start in (0, 16))
    # The two towers have their own embedded bases and overlapping art.
    s = look(1, 94, 9, 6, 3, "column-front")
    intact(s)
    for x in (9, 13):
        assert rendered(s, x, 4) >> 8 == 2
        assert rendered(s, x, 3) >> 8 == rendered(s, x, 2) >> 8 == 0
    intact(look(1, 94, 11, 4, 0, "column-side"))
    # At close range the terminal hides the left end of the counter.
    # From the lobby and from behind it, both ends are in the live grid.
    intact(look(2, 10, 9, 12, 3, "counter-front"))
    s = look(2, 10, 9, 14, 3, "counter-lobby")
    intact(s)
    for x in (8, 10):
        assert rendered(s, x, 8) >> 8 == 2
    for x in (7, 11):
        assert rendered(s, x, 8) >> 8 == 18
    assert rendered(s, 9, 8) >> 8 == 0
    assert rendered(s, 8, 10) >> 8 == 31
    s = look(2, 10, 9, 5, 1, "counter-back")
    intact(s)
    assert [rendered(s, x, 8) >> 8 for x in range(7, 12)] == [18, 2, 0, 2, 18]
    intact(look(2, 10, 11, 13, 3, "counter-pair"))
    print("PASS 38 statues in 13 indoor maps, including both towers and all eight Gyms")


if __name__ == "__main__":
    check()
