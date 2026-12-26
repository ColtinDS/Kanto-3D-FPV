"""First-person alignment tests. Only in the emulator, move a Pallet Town
NPC in the in-memory fixture to the last land tile or the first tile outside
a house, with native sprites, terrain and collision still loaded by the ROM."""

import struct

import target

from tests.emulator.maps import at, load
from tests.emulator.probe import EWRAM, IWRAM, pos, pose, shot, snapshot, u16, u32, v
from tests.emulator.run import capture, data, run

tag = "depth-"


def stand(x, y, px, py, walking=0):
    objects = at(at(at(at(target.ROM_gMapGroups + 12)) + 4) + 4) & 0xFFFFFF
    struct.pack_into(
        "<hhBBB", data, objects + 24 + 4, x, y, 3, walking or 7, 0x33 if walking else 0
    )
    load(3, 0, px, py)
    run(400)


def press(p, d=50):
    run(4, p)
    run(d)


def details(x, j):
    obj = EWRAM + 0x36E38 + 36 * j
    sp = EWRAM + 0x2063C + 68 * x[obj + 4]
    return (
        x[obj + 8],
        struct.unpack_from("<4h", x, obj + 16),
        struct.unpack_from("<hhhhbb", x, sp + 32),
        (u16(x, sp + 2) & 511, x[sp]),
    )


def npcid(x):
    return next(
        j
        for j in range(16)
        if x[EWRAM + 0x36E38 + 36 * j] & 1 and x[EWRAM + 0x36E38 + 36 * j + 8] == 2
    )


def measure(x):
    j = npcid(x)
    npc = details(x, j)
    pl = details(x, x[EWRAM + 0x3707D])
    so = shot(x) + 1192  # Shot.oam
    o = next(
        (
            so + i * 8
            for i in range(16)
            if (u16(x, so + 8 * i) & 0x300) == 0x300 and (u16(x, so + 8 * i + 2) >> 9) & 31 == j
        ),
        so + 8 * 127,
    )
    assert o != so + 8 * 127, "subject not drawn"
    # Read the hardware display entry, including expansion and matrix.
    slot = (o - so) // 8
    actual = 0xC00 + 8 * slot
    padded = u16(x, actual + 2) >> 14 == 3 and u16(x, actual) >> 14 == 0
    sx = (u16(x, actual + 2) + (64 if padded else -2 * npc[2][4])) & 511
    sy = ((x[actual] + (64 if padded else -2 * npc[2][5]) + 40) & 255) - 40
    scale = u16(x, 0xC00 + 32 * j + 30)
    if padded:
        first = u16(x, actual + 4) & 1023
        assert first % 64 == 0 and first >= u16(x, EWRAM + 0x21B46)
        bitmap = EWRAM + 0x21B48 + first // 8
        assert x[bitmap : bitmap + 8] == bytes(8)
        tile = u16(x, o + 4) & 1023
        # The front pose comes from the original image table when the
        # camera faces a standard person. Other poses use live OBJ tiles.
        sp = EWRAM + 0x2063C + 68 * x[EWRAM + 0x36E38 + 36 * j + 4]
        front = (
            u32(x, sp + 8) == target.ROM_sAnimTable_Standard
            and (x[sp + 42] & 3) == (2, 1, 3, 0)[pose(x)[6] >> 14]
        )
        src = at(u32(x, sp + 12)) & 0xFFFFFF if front else 0
        for r in range(4):
            s = 0x11000 + tile * 32 + r * 64
            d = 0x11000 + first * 32 + (r + 2) * 256 + 96
            line = data[src + r * 64 : src + r * 64 + 64] if front else x[s : s + 64]
            assert line == x[d : d + 64]
    foot = sy + round((abs(npc[2][5]) - 2) * 256 / max(1, scale))
    return (sx, sy, scale, foot, u16(x, o) & 0x300), npc, pl


def case(name, x, y, px, py, turns=0):
    stand(x, y, px, py)
    capture(tag + name + "top")
    press("R SEL", 120)
    for i in range(turns):
        press("LEFT")
    run(36, "", tag + name)
    a = snapshot()
    (sx, sy, scale, foot, flags), npc, pl = measure(a)
    assert pos(a) == (px, py, 3, 0) and npc[1][:2] == (x + 7, y + 7)
    east, south = 16 * (x - px), 16 * (y - py)
    dx, dy = [(0, 1), (1, 0), (0, -1), (-1, 0)][turns]
    z = east * dx + south * dy
    u = south * dx - east * dy
    assert z > 0 and (dx * 1024, dy * 1024) == pose(a)[2:4]
    expected = (120 + 170 * u / z, 80 + 170 * 11 / max(z, 28))
    print(
        name,
        "depth",
        z,
        "projected",
        sx,
        foot,
        "expected",
        expected,
        "scale",
        round(256 / scale, 2),
        flush=True,
    )
    assert abs(sx - expected[0]) <= 1 and abs(foot - expected[1]) <= 1
    assert abs(scale - 256 * max(z, 28) / 170) <= 0.51
    if name == "water1":
        press("A", 56)
        capture("npcDialogue")
        text = snapshot()
        assert text[IWRAM + 0xF9C] and v(text, "visible") and u16(text, 0x400) == 0x1541


def walk():
    stand(8, 16, 8, 12)
    press("R SEL", 130)
    samples = []
    z = 64
    for f in range(240):
        run(1, "UP" if f < 31 else "")
        x = snapshot()
        # At the end of the emulated frame a completed shot is queued
        # for the next VBlank. OAM still contains the one already on screen.
        queued = v(x, "complete")
        sx, sy, scale, foot, flags = measure(x)[0]
        assert abs(foot - (80 + 170 * 11 / z)) <= 1, (f, z, foot)
        assert abs(scale - 256 * z / 170) <= 0.51, (f, z, scale)
        if queued:
            samples.append((z, foot))
            z = 16 * 23 + 8 - (pose(x)[1] >> 10)
    print("Walk and idle, 240 frames. Depth and foot row", sorted(set(samples)))
    assert len(set(samples)) > 3 and pos(snapshot()) == (8, 14, 3, 0)


if __name__ == "__main__":
    for dist in [3, 2, 1, 4]:
        case("water%d" % dist, 8, 16, 8, 16 - dist)
    case("wall", 7, 8, 7, 10, 2)
    case("porch", 10, 9, 6, 9, 1)
    case("west", 6, 9, 10, 9, 3)
    case("openLeft", 9, 16, 8, 13)
    case("openRight", 7, 16, 8, 13)
    case("openEast", 10, 10, 6, 9, 1)
    walk()
