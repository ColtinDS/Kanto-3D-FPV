"""Check TV cabinets, stone ledges and Route 15 in the live FPV grid.

Run from a target directory with the same fixture as tests.maps.gates.
The fixtures are temporary. No path to a real save is used.
"""

import struct
from pathlib import Path

import target

from tests.emulator.maps import (
    EWRAM,
    at,
    capture,
    data,
    field,
    load,
    maps,
    pos,
    pose,
    run,
    scene,
    snapshot,
    u16,
    verify,
)

TABLES = Path("tables.bin").read_bytes()
# Byte offsets into Camera3 in view.h.
TEXTURES = 1448
GRID = 57832
CORNER = {0x8D, 0x8E, 0x9E}


def rendered(s, x, y):
    # The game's buffered grid has a seven-tile border.
    index = ((y + 7) & 63) * 64 + ((x + 7) & 63)
    return u16(s, scene(s) + GRID + 2 * index)


class BusyField(Exception):
    """Trainer or story event is occupying this temporary spawn."""


def look(g, n, x, y, direction, name):
    if (g, n, x, y) == (3, 35, 10, 159):
        # Signed test coordinates end at 127. Walk in from Route 18.
        load(3, 36, 10, 1)
        run(300)
        run(37, "UP")
        run(104)
    else:
        load(g, n, x, y)
        run(300)
    if not field(snapshot()):
        raise BusyField((name, x, y))
    run(4, "R SEL")
    run(108)
    for _ in range(((pose(snapshot())[6] >> 14) - direction) % 4):
        run(4, "LEFT")
        run(62)
    s = snapshot()
    if not field(s):
        raise BusyField((name, x, y))
    assert pos(s) == (x, y, g, n), (name, pos(s))
    assert verify(s, 1) == "on" and pose(s)[6] == direction << 14, (name, verify(s, 1), pose(s)[6])
    assert s[EWRAM + 0x3F76C : EWRAM + 0x3F76C + len(TABLES)] == TABLES
    capture(name)
    return s


def cabinet(g, n, x, y):
    name = f"tv-{g}-{n}"
    s = look(g, n, x, y + (2 if y == 1 else 3), 3, name)
    top = scene(s) + TEXTURES + 116 * 256
    front, side, rear = (s[top + i * 256 : top + (i + 1) * 256] for i in range(3))
    assert rendered(s, x, y) == 0x1075, (name, hex(rendered(s, x, y)))
    assert 0 < rendered(s, x, y + 1) < 117, name
    assert len({front, side, rear}) == 3, name
    assert side[1] != side[17] and rear[3 * 16 + 5] != side[3 * 16 + 5], name
    print("PASS", name, flush=True)


def audit():
    televisions, ledges = [], []
    for g, n, _, _, kind in maps():
        layout = at(at(at(target.ROM_gMapGroups + g * 4) + n * 4))
        w, h, _, raw, primary, secondary = struct.unpack_from("<6I", data, layout & 0xFFFFFF)
        cells = struct.unpack_from(f"<{w * h}H", data, raw & 0xFFFFFF)
        candidates, tiles = set(), []
        for i, value in enumerate(cells):
            t = value & 1023
            x, y = i % w, i // w
            if not value & 0xC00:
                continue
            bank = primary if t < 640 else secondary
            behavior = at(at(bank + 20) + (t if t < 640 else t - 640) * 4, "B")
            if behavior == 0x86:
                assert primary == target.ROM_gTileset_Building and t == 0x35
                televisions.append((g, n, x, y))
            if kind > 3 or primary != target.ROM_gTileset_General:
                continue
            if behavior not in (0x38, 0x39, 0x3B) and t not in CORNER:
                continue
            tiles.append(t)
            # Face the ledge from an open tile, favoring the side jumps
            # in the original report. Camera directions run clockwise.
            for direction, (dx, dy) in enumerate([(1, 0), (0, 1), (-1, 0), (0, -1)]):
                if (behavior == 0x3B) != (dy != 0) and t not in CORNER:
                    continue
                for distance in (1, 2, 3):
                    sx, sy = x - dx * distance, y - dy * distance
                    if not (0 <= sx < w and 0 <= sy < h):
                        break
                    cell = cells[sy * w + sx]
                    if cell & 0xC00 or cell >> 12 == 1:
                        break
                    if max(sx, sy) < 128 or (g, n, sx, sy) == (3, 35, 10, 159):
                        rank = 0 if behavior in (0x38, 0x39) else 1 if t in CORNER else 2
                        candidates.add((rank, -distance, sx, sy, direction, x, y, t))
        if tiles:
            assert candidates, (g, n, "no approach")
            ledges.append((g, n, tiles, sorted(candidates)))
    assert len(televisions) == 27, televisions
    assert len(ledges) == 31 and sum(len(row[2]) for row in ledges) == 961
    return televisions, ledges


def ledge(g, n, tiles, candidates):
    name = f"ledge-{g}-{n}"
    for _, _, sx, sy, direction, x, y, t in candidates:
        try:
            s = look(g, n, sx, sy, direction, name)
        except BusyField:
            # A trainer may challenge the player before FPV can activate.
            print("Busy spawn", g, n, sx, sy, flush=True)
            continue
        # Validate the live class table for every ledge on this map, and
        # check the actual height and material of the sampled face.
        start = scene(s) + TEXTURES + 116 * 256
        assert all(s[start + tile] == 3 for tile in tiles), (name, set(tiles))
        assert s[start + 0x9F] != 3, "a boulder became a corner"
        expected = 0x1279 if g == 1 and n == 97 else 0x127D
        assert rendered(s, x, y) == expected, (name, x, y, hex(t), hex(rendered(s, x, y)))
        print("PASS", name, sx, sy, hex(t), len(tiles), flush=True)
        return
    raise AssertionError((name, "no reachable sample"))


def crossing():
    look(24, 0, 3, 6, 2, "from-gate")
    run(45, "UP")
    run(220)
    for x in range(9, -1, -1):
        s = snapshot()
        assert pos(s) == (x, 11, 3, 33), pos(s)
        assert verify(s, 1) == "on" and pose(s)[6] == 2 << 14
        # The Fuchsia corner lies across the connection.
        assert [rendered(s, k, 13) for k in (-7, -6)] == [0x0E09, 0x0E09]
        if x == 5:
            capture("route-15-west")
        run(16, "UP")
    run(32, "UP")
    run(50)
    s = snapshot()
    assert pos(s)[2:] == (3, 7) and verify(s, 1) == "on" and pose(s)[6] == 2 << 14
    capture("fuchsia-arrival")


def check():
    televisions, ledges = audit()
    for args in televisions:
        cabinet(*args)
    failed = []
    for args in ledges:
        try:
            ledge(*args)
        except AssertionError as exc:
            print("FAIL", args[:2], exc, flush=True)
            failed.append(args[:2])
    for x, y, d in [(3, 5, 0), (9, 5, 2), (6, 2, 1), (6, 6, 3)]:
        s = look(4, 1, x, y, d, f"bedroom-{d}")
        assert rendered(s, 6, 4) == 0x1075
    for x, d in [(25, 0), (7, 2)]:
        s = look(3, 7, x, 33, d, f"fuchsia-{d}")
        assert rendered(s, x + (3 if d == 0 else -3), 33) == 0x127D
    crossing()
    assert not failed, failed
    print(
        f"PASS {len(televisions)} TVs, {len(ledges)} ledge maps, four bedroom views, both Fuchsia ledges and Route 15"
    )


if __name__ == "__main__":
    check()
