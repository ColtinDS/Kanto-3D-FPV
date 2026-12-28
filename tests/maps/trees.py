"""Check outdoor tree profiles against the supplied game, including mixed cells.

Run from a target's build directory with -m tests.maps.trees fixture postgame.
The live views use mGBA. Unicorn replays the compiled classifier, not the
graphics, on the original metatiles of each outdoor layout.
"""
import struct
from collections import Counter

import target
from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_INTR, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP

from tests.emulator.map_bios import bios
from tests.emulator.maps import at, data, maps
from tests.emulator.probe import EWRAM, IWRAM, scene, sym
from tests.maps.details import TEXTURES, look, rendered
from tests.maps.interiors import intact


def profiles(bank, m, p):
    # Find crowns in the original overlay even if their metatile is new.
    a, b, c, d = (v & ~0x400 for v in p[4:])
    if ((c in (22, 23, 24) or d in (22, 23, 24, 56))
            and (a in (6, 7, 8) or b in (6, 7, 8))):
        if m in (11, 12):
            return (5, 6)
        if m in (0xb4, 0xb5) or (bank, m) in ((2, 0x2bc), (5, 0x2d0)):
            return (30,)
        if m in (0xd6, 0xd7):
            return (8,)
        if (bank, m) in ((1, 0x2aa), (1, 0x2ab), (4, 0x288), (4, 0x289), (5, 0x284)):
            return (14,)
        if (bank, m) in ((5, 0x2e8), (63, 0x304), (63, 0x305)):
            return (1 if m == 0x305 else 2,)
        if bank == 11 and m in (0x2e6, 0x2e7, 0x2ee, 0x2ef):
            return (53, 54)  # Saffron City, wall behind the tree.
        if bank == 62 and m in (0x2c4, 0x2c5):
            return (33,)  # Island building.
        return (0,)
    if 0x14 <= m <= 0x17 or 0x24 <= m <= 0x27:
        return (1 + m % 2,)
    if 0x1c <= m <= 0x1f or m in (0xfa, 0xfb):
        return (3 + m % 2,)
    if bank in (34, 58):
        if m in (0x281, 0x286, 0x287, 0x288, 0x289, 0x28a):
            return (0,)
        if m == 0x284:
            return (5, 6)
        if m in (0x28e, 0x28f, 0x296, 0x29e):
            return (1 if m in (0x28e, 0x29e) else 3,)
        for start in (0x290, 0x298, 0x2a0, 0x2a3):
            if start <= m < start + 3:
                row = (1, 2, 3) if start in (0x290, 0x2a0) else (4, 12, 13)
                return (row[m - start],)
    if bank == 8:
        if 0x308 <= m <= 0x30a:
            return (8,)
        if 0x310 <= m <= 0x312 or m in (0x2ed, 0x2ee):
            return (0,)
        if 0x300 <= m <= 0x302:
            return (5, 6)
        for start in (0x305, 0x2f5, 0x315, 0x320, 0x328, 0x32b):
            if start <= m < start + 3:
                return (1 + m - start,)
        for start in (0x2fd, 0x30d, 0x318, 0x31d, 0x325):
            if start <= m < start + 3:
                return ((4, 12, 13)[m - start],)
        if m in (0x2fc, 0x304, 0x30b, 0x30c, 0x313, 0x314, 0x323):
            return ({0x2fc: 3, 0x304: 13, 0x30b: 1, 0x30c: 3, 0x313: 4, 0x314: 13, 0x323: 4}[m],)
    if bank == 63 and m in (0x35d, 0x360, 0x361, 0x362, 0x363, 0x364, 0x365):
        return ({0x35d: 0, 0x360: 3, 0x361: 4, 0x362: 0, 0x363: 1, 0x364: 2, 0x365: 0}[m],)

    # Entrance edges share a tree half with the opening into the forest.
    if bank in (61, 63):
        offset = m - (0x330 if bank == 61 else 0x300)
        if offset in (0, 1, 2, 3, 8, 9, 10, 11, 16, 17, 18, 19):
            return ({0: 2, 3: 1, 8: 4, 11: 3, 16: 2, 19: 1}.get(offset, 0),)
    if bank == 1 and m in (0x2b2, 0x2ba):
        return (3 if m == 0x2b2 else 4,)
    if bank == 4 and m == 0x2fa:
        return (2,)
    if bank == 4 and 0x2a3 <= m <= 0x2a6:
        # The foreground is the eastern Cerulean roof. Check that its
        # profile matches the wall below it in the layout sweep.
        return (41,)
    if bank == 10 and 0x2c0 <= m <= 0x2c3:
        return (1 + m % 2,)
    if bank in (6, 10) and m in (0x294, 0x295, 0x296, 0x2e3, 0x2e4, 0x2ed) and 0x47 in [v & ~0x400 for v in p]:
        return (30,)
    # Remaining isolated pieces of primary tree art are behind roofs.
    # None may fall back to an unbounded vertical stack of terrain.
    if any(v & ~0x400 in (6, 7, 8, 0x16, 0x17, 0x18, 0x38, 0x36, 0x37,
                           0x26, 0x27, 0x28, 0x49, 0x47, 0x59, 0x57) for v in p):
        return (29, 32, 33, 34, 35, 64)


def sweep(s):
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    scratch = 0x01000000
    for base, offset, size in [(0x02000000, EWRAM, 0x40000), (0x03000000, IWRAM, 0x8000),
                               (0x06000000, 0x1000, 0x18000)]:
        cpu.mem_map(base, size)
        cpu.mem_write(base, s[offset:offset + size])
    cpu.mem_map(scratch, 0x40000)
    cpu.mem_map(0x08000000, len(data))
    cpu.mem_write(0x08000000, bytes(data))
    address = 0x02000000 + scene(s) - EWRAM
    stop = 0x03007ff0

    cpu.hook_add(UC_HOOK_INTR, bios)

    def call(name, x=0, y=0):
        entry = 0x02000000 + sym[name] - EWRAM
        cpu.reg_write(UC_ARM_REG_SP, 0x03007e00)
        cpu.reg_write(UC_ARM_REG_LR, stop | 1)
        cpu.reg_write(UC_ARM_REG_R0, x + 7)
        cpu.reg_write(UC_ARM_REG_R1, y + 7)
        cpu.emu_start(entry | 1, stop, count=5000000 if name == "scenery" else 120000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop, name
        return cpu.reg_read(UC_ARM_REG_R0)

    totals = Counter()
    errors = Counter()
    for g, n, _, _, kind in maps():
        totals["maps"] += 1
        hdr = at(at(target.ROM_gMapGroups + g * 4) + n * 4)
        layout = at(hdr)
        lid = at(hdr + 18, "H")
        if kind in (4, 8, 9) and lid != 118:
            continue
        w, h, _, raw, pri, sec = struct.unpack_from("<6I", data, layout & 0xffffff)
        assert pri == target.ROM_gTileset_General, (g, n, pri)
        bank = (sec - pri) // 24
        cells = struct.unpack_from(f"<{w * h}H", data, raw & 0xffffff)
        totals["outdoors"] += 1
        totals["cells"] += len(cells)
        checks = {}
        for m in {a & 1023 for a in cells}:
            ptr = at((pri if m < 640 else sec) + 12) + 16 * (m % 640)
            p = struct.unpack_from("<8H", data, ptr & 0xffffff)
            expected = profiles(bank, m, p)
            if expected:
                checks[m] = expected
        if checks:
            totals["with trees"] += 1
        pad = w + 15
        grid = bytearray(2 * pad * (h + 14))
        for y in range(h):
            struct.pack_into(f"<{w}H", grid, 2 * ((y + 7) * pad + 7), *cells[y * w:y * w + w])
        cpu.mem_write(scratch, bytes(grid))
        cpu.mem_write(target.RAM_VMap, struct.pack("<III", pad, h + 14, scratch))
        cpu.mem_write(target.RAM_gMapHeader, bytes(data[hdr & 0xffffff:(hdr & 0xffffff) + 28]))
        cpu.mem_write(address, struct.pack("<IBBH", layout, g, n, 0))
        cpu.mem_write(address + 8, bytes(TEXTURES - 8))
        grove = 1 if bank in (34, 58) else 2 if bank == 8 and g == 1 else 0
        cpu.mem_write(address + 9, bytes([bank * 3, 0, grove]))
        cpu.mem_write(address + 76, bytes(4))
        call("scenery")
        call("buildings")
        if (g, n) in ((3, 16), (3, 55)):
            # Test the same shoreline in both coordinate systems. The
            # scratch map normally leaves the connected padding empty.
            if n == 16:
                coast = cells[2*w+16:2*w+22]
                assert [v & 1023 for v in coast] == [*range(0x300, 0x305), 0x11f]
                left, y = 16, 2
            else:
                left, y = 64, h + 2
                cpu.mem_write(scratch + 2*((y+7)*pad+left+7), struct.pack("<6H", *coast))
            for x in range(left, left + 6):
                assert call("describe", x, y) >> 8 == 64, ("shoreline", g, n, x, y)
            totals["shoreline cells"] += 6
        if (g, n) == (3, 3):
            for left, front, width in [(38, 10, 6), (31, 28, 5)]:
                code = call("describe", left, front) >> 8
                assert 32 <= code < 60
                for x in range(left, left + width):
                    for y in range(front - 3, front + 1):
                        v = call("describe", x, y) >> 8
                        expected = 64 if y < front and not cells[y*w+x] & 3072 else code
                        assert v == expected, ("Cerulean", x, y, v, expected)
            for y in range(11, 18):
                assert call("describe", 41, y) >> 8 == 14
        if (g, n) == (1, 0):
            for x in (3, 7):
                assert call("describe", x, 10) >> 8 == 60
                assert call("describe", x, 11) >> 8 == 14
                assert call("describe", x, 12) >> 8 == 14
        if (g, n) == (3, 59):
            assert call("describe", 42, 4) >> 8 == 0
            assert call("describe", 42, 5) >> 8 == 14
        for i, a in enumerate(cells):
            m = a & 1023
            if bank == 10 and (0x2c8 <= m <= 0x2e2 or m == 0x31c):
                # The top-down arch and its shadows must leave the walking
                # surface clear, with a low rail on each side of the steps.
                if m in (0x2e0, 0x31c):
                    kind, profile = "stair statues", 12
                elif m in (0x2c8, 0x2c9, 0x2ca, 0x2d1, 0x2d2, 0x2d8, 0x2d9, 0x2da, 0x2e1, 0x2e2):
                    kind, profile = "stair rails", 18
                else:
                    kind, profile = "stair path", 0
                value = call("describe", i % w, i // w)
                assert value >> 8 == profile, (kind, g, n, i, hex(m), hex(value))
                totals[kind] += 1
            if bank == 10 and a & 0xc00 and (0x28c <= m <= 0x2a1 and m != 0x29f or
                                                m in (0x2ad, 0x2b0, 0x2b4, 0x2b5, 0x2b8, 0x2bc)):
                # Check the entire length of the League walls, including
                # column backs hidden from the normal path.
                assert (g, n) == (3, 42)
                value = call("describe", i % w, i // w)
                assert value in (0x3c84, 0x3cb0, 0x3ccc), (i, hex(m), hex(value))
                totals["League walls"] += 1
            # When the artist marked the path beyond a warp impassable,
            # the floor still needs to carry on between the two tree rows.
            path = (a & 0xc00) and m in (9, 16, 17, 0xd4, 0xdb, 0xdc, 0xdd, 0xe4, 0x1e6)
            if m not in checks and not path:
                continue
            x, y = i % w, i // w
            tag = call("describe", x, y) >> 8
            totals["path edges" if path else "tree cells"] += 1
            expected = (0,) if path else checks[m]
            if tag not in expected:
                errors[g, n, hex(m), tag, expected] += 1
    print("Retail layouts", dict(totals))
    assert not errors, errors
    assert totals["maps"] == 425 and totals["outdoors"] == 77 and totals["tree cells"] == 23723
    assert totals["shoreline cells"] == 12
    assert totals["path edges"] == 207
    assert totals["League walls"] == 896
    assert totals["stair rails"] == 16 and totals["stair statues"] == 2
    assert totals["stair path"] == 27


def check():
    for x, y, d, px, py, tag, name in [
        (2, 70, 0, 7, 72, 14, "fence"),
        (9, 48, 3, 7, 41, 30, "dock"),
    ]:
        s = look(3, 30, x, y, d, "route12-" + name)
        intact(s)
        assert rendered(s, px, py) >> 8 == tag, (name, hex(rendered(s, px, py)))
    sweep(s)
    print("PASS Route 12 fence and pier, mixed crowns and broad trees")


if __name__ == "__main__":
    check()
