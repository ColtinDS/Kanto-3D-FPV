"""Check the two League maps and their six badge passages in mGBA.

Run from a target directory with python -m tests.maps.league fixture postgame.
All locations refer to the unpadded game maps.
"""
import struct
from collections import Counter

import target

from tests.emulator.maps import at, data, maps
from tests.emulator.probe import EWRAM, scene, shot, u16, u32
from tests.maps.interiors import intact
from tests.maps.crossings import check as cross
from tests.maps.details import TEXTURES, look, rendered

# Center lines through the arch rows, south to north. Each includes both
# approaches. The two central spans are over water.
PASSAGES = ((14, 146), (7, 137), (13, 120), (14, 109), (8, 91), (13, 57))
VIEWS = [
    (42, 14, 152, 3, "gate-south"), (42, 14, 145, 1, "gate-north"),
    (42, 14, 146, 1, "under"), (42, 13, 147, 0, "side"),
    (42, 12, 150, 2, "shrubs"), (42, 10, 149, 2, "plinth"),
    (42, 7, 144, 3, "flowers-south"), (42, 7, 134, 1, "flowers-north"),
    (42, 13, 126, 3, "bank-south"), (42, 13, 117, 1, "bank-north"),
    (42, 14, 116, 3, "water1-south"), (42, 14, 106, 1, "water1-north"),
    (42, 8, 98, 3, "water2-south"), (42, 8, 88, 1, "water2-north"),
    (42, 13, 64, 3, "grass-south"), (42, 13, 54, 1, "grass-north"),
    (42, 20, 77, 3, "tall-grass"), (42, 7, 52, 2, "side-wall"),
    (42, 5, 32, 3, "cave"), (42, 5, 44, 3, "avenue"),
    (42, 5, 19, 3, "summit-left"), (42, 19, 19, 3, "summit-right"),
    (42, 6, 63, 3, "corner"), (42, 18, 64, 3, "row"),
    (42, 10, 135, 3, "steps"), (42, 5, 38, 3, "pair"),
    (42, 8, 95, 2, "water-wall-west"), (42, 9, 99, 0, "water-wall-east"),
    (42, 9, 86, 1, "water-wall-back"), (42, 11, 96, 0, "water-wall-side"),
    (42, 7, 140, 2, "west"), (9, 8, 11, 1, "plateau-south"),
    (42, 11, 4, 3, "climb"), (42, 11, 1, 2, "archside"), (42, 11, 1, 0, "archright"),
    (9, 11, 18, 3, "summit"), (9, 11, 11, 1, "approach"),
    (9, 11, 16, 1, "stairs"), (9, 11, 15, 2, "flank"),
    (9, 11, 14, 3, "plateau"), (9, 11, 10, 2, "plateau-side"),
]


def inspect_maps():
    plinths, crowns, spans = {}, {}, set()
    for g, n, *_ in maps():
        hdr = at(at(target.ROM_gMapGroups + 4 * g) + 4 * n)
        w, h, _, raw, pri, sec = struct.unpack_from("<6I", data, at(hdr) & 0xffffff)
        if pri != target.ROM_gTileset_General:
            continue
        cells = struct.unpack_from(f"<{w*h}H", data, raw & 0xffffff)
        league = sec == pri + 10 * 24
        if league:
            # This prop slot is normally shared with the two-tile sign.
            assert not any((a & 1023) in (0x168, 0x169) for a in cells)
        # Identify statue overlays by their actual four foreground tiles.
        bases = set()
        for m in {a & 1023 for a in cells}:
            art = at((pri if m < 640 else sec) + 12) + 16 * (m % 640)
            overlay = struct.unpack_from("<4H", data, (art & 0xffffff) + 8)
            if overlay == (0xb2ae, 0xb2af, 0xb2be, 0xb2bf) or (
                    league and overlay == (0xb375, 0xb376, 0xb320, 0xb321)):
                assert league and g == 3 and n in (9, 42)
                bases.add(m)
        for i, a in enumerate(cells):
            m = a & 1023
            x, y = i % w, i // w
            if m in bases:
                plinths[n, x, y] = m
                crowns[n, x, y - 1] = cells[i-w] & 1023
            if league and m in (0x2ba, 0x32e):
                spans.add((x, y))
    assert spans == set(PASSAGES), spans
    assert Counter(k[0] for k in plinths) == {42: 35, 9: 6}
    assert {k for k, m in plinths.items() if m in (0x2e0, 0x31c)} == {(42, 9, 1), (42, 13, 1)}
    assert Counter(crowns.values()) == {0x297: 27, 0x307: 2, 0x2b6: 8, 0x2b7: 2, 0x2d8: 2}
    return plinths, crowns


def check():
    plinths, crowns = inspect_maps()
    spans = {(42, x+i, y-j) for x, y in PASSAGES for i in (-1, 0, 1) for j in range(3)}
    seen = set()
    wall_samples = set()
    for n, x, y, direction, name in VIEWS:
        s = look(3, n, x, y, direction, name)
        intact(s)
        # The post and two gold bays each use a fixed 48px face. Compare
        # the front pillar, both walls, and all six approaches with the
        # actual cells, even when there is no wall foot in view.
        if n == 42:
            hdr = at(at(target.ROM_gMapGroups + 4 * 3) + 4 * n)
            w, h, _, raw = struct.unpack_from("<4I", data, at(hdr) & 0xffffff)
            for py in range(max(0, y - 17), min(h, y + 18)):
                for px in range(w):
                    tile = at(raw + 2 * (py * w + px), "H") & 1023
                    cell = rendered(s, px, py)
                    if not cell:
                        continue
                    if tile in (0x28c, 0x28d, 0x28e):
                        assert cell == (0x3c84, 0x3cb0, 0x3ccc)[(px + py + 14) % 3]
                        wall_samples.add((px, py))
                    elif tile in (0x297, 0x29c, 0x2b0, 0x2b4):
                        assert cell == 0x3c84
                    elif tile in (0x2a0, 0x2b8, 0x2bc):
                        assert cell == 0x3cb0
                    elif tile in (0x294, 0x2a1):
                        assert cell == 0x3ccc
        # The four view directions must all point to the same cutout.
        prop = scene(s) + TEXTURES + (135 + 4 * 9) * 256
        for face in range(4):
            assert u32(s, shot(s) + 168 + 4 * (15 * face + 12)) == prop - EWRAM + 0x02000000
        for col in range(prop, prop + 1024, 64):
            assert 24 <= s[col + 63] <= 32
            assert all(c == 0 or c >> 4 == 11 for c in s[col:col + 32])
        for py in range(y - 16, y + 17):
            for px in range(x - 16, x + 17):
                if rendered(s, px, py) >> 8 == 12:
                    # The stairway spans the connected map boundary.
                    key = (n, px, py)
                    if n == 9 and py >= 20:
                        key = (42, px, py - 20)
                    if n == 42 and py < 0:
                        key = (9, px, py + 20)
                    assert key in plinths, (name, key)
        for key in set(plinths) | set(crowns) | spans:
            other, px, py = key
            if n != other or abs(px - x) > 18 or abs(py - y) > 18:
                continue
            cell = rendered(s, px, py)
            if not cell:
                continue
            tag = cell >> 8
            if key in plinths:
                expected = 12
            elif key in crowns:
                expected = {0x297: 60, 0x307: 32, 0x2b6: 0, 0x2b7: 30, 0x2d8: 18}[crowns[key]]
            else:
                expected = 0
            assert tag == expected, (name, key, tag, expected)
            # Read the reverse texture lookup for the live cell. A wall
            # must sample plain stone, never the painted statue head.
            if crowns.get(key) == 0x297:
                assert cell == 0x3c84, (name, key, hex(cell))
            if key in plinths:
                slot = (cell & 255) - 1
                assert 0 <= slot < 116
                tile = u16(s, scene(s) + 84 + 2 * slot)
                want = 0x12b if plinths[key] == 0x324 else 1
                assert tile == want, (name, key, hex(tile), hex(want))
            seen.add(key)
    for group in (plinths, crowns, spans):
        assert not set(group) - seen, set(group) - seen
    assert {(4, 95), (19, 99)} <= wall_samples
    # The stair behavior is excluded from the ordinary land-edge sweep.
    # Cross both ways in every lane, facing towards and away from the seam.
    for n, other, edge, y, dest_y in ((9, 42, 1, 19, 0), (42, 9, 2, 0, 19)):
        for x in (10, 11, 12):
            for key in ("UP", "DOWN"):
                cross(n, other, edge, (x, y, x, dest_y), key)
    print("Checked", len(wall_samples), "distinct wall cells")
    print("PASS 41 statues, 41 backing cells and 54 passage tiles across six gates")


if __name__ == "__main__":
    check()
