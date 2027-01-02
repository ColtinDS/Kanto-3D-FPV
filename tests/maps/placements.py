"""Audit the compiled first-person renderer against every Building tileset layout.

Run from the target directory with tests.maps.placements fixture.
Use mGBA for the live starting state and Unicorn to query every placement.
"""
from collections import Counter
import struct

import target
from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_INTR, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP

from tests.emulator.map_bios import bios
from tests.emulator.maps import at, data, maps
from tests.emulator.probe import EWRAM, IWRAM, scene, sym
from tests.maps.details import TEXTURES, look, rendered


def fixture_checks(bank, m, overlay, layers, collision, behavior, gate, expect):
    # Signature checks across floor variants, independent of the engine's
    # compact range index. Include top-down overlap tiles on walkable rows.
    if (m < 640 and overlay in (0x234, 0x635, 0x254, 0x655)) or (bank == 42 and m == 0x2b0):
        expect("blue table quadrants", 20)
    # Check all service positions, including intentional openings, tills,
    # stone counters and the two Trainer Tower sculptures.
    if behavior == 0x80:
        profile = 20
        if (bank, m) == (1, 0x29d):
            profile = 59
        elif (bank, m) == (29, 0x31c) or (gate and bank == 30 and m == 0x29c):
            profile = 15
        elif bank == 5 and m == 0x29f:
            profile = 0
        elif bank == 52 and m in (0x2a9, 0x2aa):
            profile = 2
        elif (gate and bank == 30) or (bank == 52 and m in (0x28d, 0x28e, 0x2a1, 0x2a2, 0x2ce, 0x376, 0x377)):
            profile = 18
        expect("service positions", profile)
    # The game does not flag the decorative return pieces as counters.
    if bank == 2 and m in (0x2b9, 0x2bd, 0x331, 0x338):
        expect("Center counter ends", 20)
    if bank == 2 and m in (0x2aa, 0x2ab, 0x2ac, 0x2b2, 0x2b3, 0x2b4, 0x2e7, 0x2ef, 0x365, 0x366, 0x367):
        expect("Center equipment trim", 31)
    if (bank, m) in ((5, 0x2ac), (7, 0x293), (9, 0x2d5), (13, 0x29b), (13, 0x2a3),
                     (29, 0x2e2), (29, 0x2fb), (33, 0x374), (38, 0x2e1), (52, 0x2c1)) or (bank == 30 and not gate and m in (0x294, 0x296, 0x2a4, 0x2a6)):
        expect("other counter ends", 20)
    if overlay == 0x116d:
        expect("terminal floors", 0)
    if m in (0x4b, 0x4e, 0xc6, 0xc7, 0x126, 0x127, 0x167, 0x16f, 0x173):
        expect("house seats", 9 + (overlay & 1))
    if ((bank == 30 and m in (0x2e6, 0x2e7)) or
            (bank == 36 and m in (0x291, 0x2a0, 0x2c2, 0x2df, 0x2e3)) or
            (bank == 37 and m in (0x2f0, 0x2f1, 0x35a, 0x35b)) or
            (bank == 38 and m in (0x2cd, 0x2ce, 0x2e6)) or
            (bank == 40 and m in (0x307, 0x309, 0x322)) or
            (bank == 29 and m in (0x334, 0x335))):
        expect("secondary chairs", 9 + (overlay & 1))
    if overlay in (0x188, 0x318a):
        expect("blue and yellow cushions", 45)
    if (overlay in (0x1182, 0x11a2, 0x1583, 0x15a3, 0x1190, 0x1191, 0x1192, 0x1593, 0x15b1)
            or layers[6] in (0x1583, 0x1182) or layers[0] == 0x11b0):
        expect("sofa sections", 23)
    if m == 0x163 or (bank == 42 and m == 0x283):
        expect("north lintel", 31)
    if m == 0x16b or (bank == 42 and m == 0x28b):
        assert not collision and behavior == 0x60
        expect("walkable north threshold", 31)
    if bank == 42:
        if m in (0x29a, 0x29b, 0x2a2, 0x2a3):
            expect("overturned chairs", 192)
        if m in (0x2ac, 0x2ad, 0x2ae, 0x2af):
            expect("fallen plant", 192)
        if m == 0x28f:
            expect("drawer face", 24)
        if m in (0x285, 0x286, 0x287, 0x28d, 0x28e):
            expect("cabinet and drawer trim", 31)
        if m in (0x295, 0x296):
            expect("bookcase", 25)
        if m == 0x297:
            assert not collision
            expect("drawer floor", 0)
    if layers[6] == 0x113d and overlay != 0x833c:
        expect("terminal trim", 15)
    if bank == 36:
        if m in (0x296, 0x297, 0x2bf):
            expect("Safari pots", 6)
        if m in (0x28e, 0x28f):
            expect("Safari wall behind leaves", 60)
        if m == 0x2b2:
            expect("Safari floor behind leaves", 0)
    if m in (0x103, 0x136) or (bank == 40 and 0x30e <= m <= 0x310):
        expect("plants", 1)
    if m in (0x102, 0x12e):
        expect("plant background", 0)
    if (bank == 8 and m in (0x28c, 0x294)) or (bank == 36 and m in (0x2e9, 0x2f1)):
        expect("bed tops", 20)
    if (bank == 32 and m in (0x2a5, 0x2a6)) or (bank == 36 and m in (0x2c4, 0x2c5)):
        expect("monitor desks", 19)
    if bank == 41 and m in (0x2a0, 0x2a1):
        expect("condo flooring", 0)
    if bank == 29 and m in (0x34b, 0x34c, 0x353, 0x354):
        expect("rooftop table", 20)
    if bank == 5 and 0x2ef <= m <= 0x2f1:
        expect("warden desk", 20)
    if bank == 32 and m in (0x99, 0x29c, 0x2a4, 0x2af, 0x2b0, 0x2b3):
        expect("cottage equipment", 15)
    if bank == 9 and m in (0x2ab, 0x2ac, 0x2b3, 0x2b4):
        expect("lab housing", 25 + (64 if m < 0x2b3 else 0))
    if bank == 7:
        if m in (0x281, 0x283, 0x2a2):
            expect("wheel overlaps", 0)
        if m in (0x282, 0x284, 0x28b):
            expect("Bike Shop props", {0x282: 3, 0x284: 4, 0x28b: 5}[m])
        if m in (0x2a8, 0x2a9, 0x2a0, 0x2a1, 0x28d, 0x28e, 0x28f, 0x29b, 0x2a4):
            expect("Bike Shop racks and walls", 31)
        if m in (0x285, 0x286, 0x287):
            expect("Bike Shop ceiling trim", 0)
        if m == 0x288:
            expect("Bike Shop counter return", 20)
    if bank == 1:
        if m in (0x290, 0x291, 0x298, 0x299, 0x285):
            expect("Mart walls", 60)
        if m in (0x2a0, 0x2a1, 0x2bd, 0x2be, 0x296, 0x297, 0x2b7, 0x2bc):
            expect("Mart floors", 0)
        if m in (0x2ad, 0x2a5, 0x2b0, 0x2b1, 0x2b2, 0x2c1, 0x2c2):
            expect("Mart counters and cases", 20)
        if m == 0x29d:
            expect("Mart registers", 59)
        if m == 0x295:
            expect("Mart register caps", 31)
    if bank in (1, 29) and overlay in (0x124, 0x525, 0x106, 0x507, 0x126, 0x527, 0x1157, 0x1167):
        expect("aisle positions", 15)
    if bank == 18:
        if m in (0x284, 0x28c, 0x294, 0x295, 0x29d):
            expect("Saffron dividers", 60)
        if m == 0x293:
            expect("Saffron warp pads", 0)
    if bank == 11 and m in (0x2a5, 0x2a6, 0x2b0, 0x2b1):
        expect("Viridian dividers", 60)
    if bank == 19 and m in (0x294, 0x2b0, 0x2dc, 0x2dd):
        expect("Cinnabar dividers", 60)
    if bank == 9 and m in (0x6f, 0x77, 0x7f, 0x8f, 0x300, 0x308):
        expect("lab benches", 20)
    if bank == 20 and m in (0x338, 0x339, 0x340, 0x341, 0x348, 0x349):
        expect("1F cabin tables", 20)
    if bank == 20 and m == 0x289:
        expect("ship bins", 15)
    if bank == 31 and m in (0x2b8, 0x2c0, 0x2c8):
        expect("west plant wall", 60)
    if bank == 37 and m in (0x2b4, 0x2ee, 0x2f6):
        expect("mansion end caps", 31)
    if bank == 9 and m in (0x90, 0x91, 0x92):
        expect("lab threshold", 60)
    if bank == 29:
        if m == 0x31c:
            expect("department registers", 15)
        if m in (0x300, 0x301, 0x302, 0x324):
            expect("department cases", 20)
    if bank == 40 and m in (0x29d, 0x29e, 0x29f, 0x2a5, 0x2a6, 0x2a7, 0x2b7, 0x2f9):
        expect("club and house tables", 20)
    if bank == 20:
        if m in (0x286, 0x287, 0x288, 0x28e, 0x28f, 0x2b6, 0x2be, 0x2ca, 0x2cb, 0x2cc):
            expect("bulkheads", 60)
        if (0x2d0 <= m <= 0x2d4 or 0x2d8 <= m <= 0x2db or
                0x305 <= m <= 0x307 or 0x30d <= m <= 0x30f or
                0x342 <= m <= 0x344 or 0x34a <= m <= 0x34c):
            expect("ship tables", 20)
    if bank in (33, 41) and (overlay & ~0x400) in range(0x11f4, 0x11fc):
        expect("conference table edges", 20)
    if bank == 34 and m in (0x297, 0x29b, 0x29f, 0x2a3, 0x2a4, 0x2a5, 0x2a6, 0x2a7):
        expect("tunnel corners and edges", 60)
    if (bank == 35 and m == 0x2d7) or (bank == 52 and m in (0x2a9, 0x2aa)):
        expect("tower statues", 2)
    if bank == 37 and m in (0x2e3, 0x2e4):
        expect("mansion corners", 60)
    if bank == 37 and m in (0x310, 0x311, 0x312, 0x318, 0x319, 0x31a, 0x375, 0x376, 0x377):
        expect("mansion tables", 20)
    if bank == 2 and m == 0x333:
        expect("Indigo Plateau passage", 60)
    if bank == 33 and m in (0x299, 0x29a, 0x2b3, 0x2b4, 0x2e0, 0x2e1, 0x331, 0x332, 0x339, 0x33a, 0x3a0):
        expect("office floor edges", 0)
    if bank == 33 and m in (0x33e, 0x33f, 0x346, 0x347):
        expect("office wall returns", 60)
    if bank == 5:
        if 0x290 <= m <= 0x292 or 0x2d0 <= m <= 0x2d3:
            expect("museum cases", 89)
        if 0x298 <= m <= 0x29a or 0x2e0 <= m <= 0x2e3:
            expect("museum casings", 25)
        if 0x28b <= m <= 0x28e:
            expect("museum trays", 20)
    if bank == 20:
        if m in (0x309, 0x311, 0x329, 0x331):
            expect("cabin beds", 20)
        if m in (0x2bf, 0x2ea, 0x2eb, 0x2f2):
            expect("galley counters", 20)
    if bank == 33 and m in (0x3de, 0x3df):
        expect("fountain ends", 0 if m == 0x3de else 31)
    if bank == 37 and m in (0x2cb, 0x2cc):
        expect("Mansion rubble", 23)
    if bank == 31:
        if m in (0x2bd, 0x2bf, 0x2c5, 0x2c9, 0x2ca, 0x2cb, 0x2cd):
            expect("Power Plant exits", 60)
        if m in (0x2b5, 0x2b6, 0x2e2):
            expect("Power Plant rocks", 11)
        if m in (0x2d8, 0x2d9):
            expect("Power Plant drums", 6)
        if 0x283 <= m <= 0x287 or 0x2a9 <= m <= 0x2ae or m in (0x293, 0x297, 0x298, 0x2e0):
            expect("Power Plant backing walls", 60)
        if m in (0x2d0, 0x2d1):
            expect("drum overlaps", 0)
    if bank == 52:
        if m in (0x380, 0x388, 0x389):
            expect("Trainer Tower posts", 8)
        if m == 0x38a:
            expect("post overlaps", 0)
        if m == 0x382:
            expect("wall behind posts", 31)
    if bank == 13:
        if m in (0x2b8, 0x2b9, 0x2c0, 0x2c1):
            expect("Game Corner machines", 9 + (m & 1))
        if m in (0x2a8, 0x2a9, 0x2d8, 0x2d9):
            expect("machine overlaps", 0)
    if bank == 33 and m in (0x316, 0x317, 0x31e, 0x31f, 0x388, 0x389, 0x391):
        expect("papers on desks", 20)
    if bank == 38 and m in (0x292,0x293,0x29a,0x29b,0x2b9,0x2ba,0x2bb,0x2c1,0x2c2,0x2c3):
        expect("cafe tables", 20)
    if not gate and m >= 640 and collision and not behavior:
        if any(v & ~0x400 == 0x5010 for v in layers[:2]):
            expect("cutaway walls", 60)


def all_surfaces(s):
    # Replay the compiled cell classifier on every room's retail layout.
    # Keep real engine code, cache and drawing routine from the live room.
    # A scratch grid stands in for the game's seven-cell map border.
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.hook_add(UC_HOOK_INTR, bios)
    scratch = 0x01000000
    for base, offset, size in [(0x02000000, EWRAM, 0x40000), (0x03000000, IWRAM, 0x8000),
                               (0x06000000, 0x1000, 0x18000)]:
        cpu.mem_map(base, size)
        cpu.mem_write(base, s[offset:offset + size])
    cpu.mem_map(scratch, 0x40000)
    cpu.mem_map(0x08000000, len(data))
    cpu.mem_write(0x08000000, bytes(data))
    address = 0x02000000 + scene(s) - EWRAM
    entry = 0x02000000 + sym["describe"] - EWRAM
    stop = 0x03007ff0

    def query(x, y):
        cpu.reg_write(UC_ARM_REG_SP, 0x03007e00)
        cpu.reg_write(UC_ARM_REG_LR, stop | 1)
        cpu.reg_write(UC_ARM_REG_R0, x + 7)
        cpu.reg_write(UC_ARM_REG_R1, y + 7)
        cpu.emu_start(entry | 1, stop, count=80000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop
        return cpu.reg_read(UC_ARM_REG_R0)

    counts = Counter()
    for g, n, _, _, kind in maps():
        hdr = at(at(target.ROM_gMapGroups + g * 4) + n * 4)
        layout = at(hdr)
        w, h, _, raw, pri, sec = struct.unpack_from("<6I", data, layout & 0xffffff)
        if kind != 8:
            continue
        counts["indoor maps"] += 1
        bank_id = (sec - target.ROM_gTileset_Building) // 24
        if pri != target.ROM_gTileset_Building and (bank_id != 20 or at(hdr + 18, "H") == 123):
            # Exterior ship deck and sea docks use outdoor graphics.
            counts["exterior layouts"] += 1
            continue
        counts["rooms"] += 1
        cells = struct.unpack_from(f"<{w * h}H", data, raw & 0xffffff)

        def overlay(a):
            m = a & 1023
            addr = at((pri if m < 640 else sec) + 12) + (m % 640) * 16 + 8
            return struct.unpack_from("<4H", data, addr & 0xffffff)

        pad = w + 15
        grid = bytearray(2 * pad * (h + 14))
        for y in range(h):
            struct.pack_into(f"<{w}H", grid, 2 * ((y + 7) * pad + 7), *cells[y * w:y * w + w])
        cpu.mem_write(scratch, bytes(grid))
        cpu.mem_write(target.RAM_VMap, struct.pack("<III", pad, h + 14, scratch))
        cpu.mem_write(target.RAM_gMapHeader, bytes(data[hdr & 0xffffff:(hdr & 0xffffff) + 28]))
        layout_id = at(hdr + 18, "H")
        gate = layout_id in (176, 208, 209, 220, 221, 222, 223, 224)
        if 161 <= layout_id <= 167:
            gate = 2
        cpu.mem_write(address, struct.pack("<IBBH", layout, g, n, gate))
        # Exercise the open-air branch on roofs, including both stair landings.
        inside = 2 if layout_id in (187, 197, 306) else 1
        cpu.mem_write(address + 8, bytes([inside, (sec - target.ROM_gTileset_General) >> 3, 1, 0]))
        cpu.mem_write(address + 424, bytes(1024))  # Reset texture lookup per tileset.
        # The renderer expands its compact per-room lookup on map entry.
        # Replay that setup as well as changing the raw map in scratch RAM.
        cpu.reg_write(UC_ARM_REG_SP, 0x03007e00)
        cpu.reg_write(UC_ARM_REG_LR, stop | 1)
        setup = 0x02000000 + sym["gate_art"] - EWRAM
        cpu.emu_start(setup | 1, stop, count=500000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop
        for k, value in enumerate(cells):
            x, y = k % w, k // w
            m, art = value & 1023, overlay(value)[0]
            def expect(kind, profile):
                v = query(x, y)
                assert v >> 8 == profile, (kind, g, n, x, y, hex(v), profile)
                counts[kind] += 1

            bank = pri if m < 640 else sec
            ptr = at(bank + 12) + 16 * (m % 640)
            layers = struct.unpack_from("<8H", data, ptr & 0xffffff)
            behavior = at(at(bank + 20) + 4*(m % 640)) & 255
            fixture_checks(bank_id, m, art, layers, value & 3072, behavior, gate, expect)
            if art in (0x1149, 0x114b, 0x1169, 0x116b):
                expect("glass quadrants", 20)
            elif art in (9, 11, 0x40a, 0x40c):
                expect("wooden quadrants", 20)
            elif art == 0x114d:
                expect("terminals", 24)
                assert query(x, y) == 0x1881
                assert query(x, y + 1) == 133
            elif art == 0x97:
                expect("home PCs", 25)
            elif art in (0x59, 0x5b):
                expect("wall screen halves", 26)
            elif sec == pri + 48:
                if m in (0x2a0, 0x2a6, 0x2a8, 0x2ae, 0x2d3):
                    expect("center corner panels", 60)
                if m in (0x2a1, 0x2a2, 0x2b0, 0x2b6, 0x2da, 0x320):
                    expect("center floor corners", 0)
                if m in (0x2d9, 0x2e4):
                    expect("escalator triggers", 0)
                    assert query(x - 1, y) == (0x3d78 if m == 0x2d9 else 128)
                    assert query(x, y) == 127
            if not gate and m == 8:
                if (g, n, y) == (1, 61, 19) and x in (18, 19, 20, 23, 24):
                    # Only the shaft is recessed. Its backing wall must
                    # remain visible from the last walkable square.
                    expect("Mansion shaft edges", 0)
                    assert query(x, y + 1) >> 8 == 60
                else:
                    expect("wall edges", 60)

        events = at(hdr + 4)
        if not events or gate:
            continue
        for j in range(at(events + 1, "B")):
            x, y = struct.unpack_from("<hh", data, (at(events + 8) + j*8) & 0xffffff)
            m = cells[y*w+x] & 1023
            bank = pri if m < 640 else sec
            step = at(at(bank + 20) + 4*(m % 640)) & 255
            if not 0x6c <= step <= 0x6f:
                continue
            assert query(x, y) >> 8 == 0, (g, n, x, y)
            for i in range(2):
                col = x + (-1 if step & 1 else 1) * (i + 1)
                sample = query(col, y)
                wanted = (126 + (i ^ (step & 1)) if step >= 0x6e
                          else 120 | (((21 if step & 1 else 61) + i) << 8))
                assert sample == wanted, (g, n, x, y, i, hex(sample), hex(wanted))
            counts["regular staircases"] += 1
    print("Campaign tiles", dict(counts))
    assert counts["indoor maps"] == 262 and counts["rooms"] == 251
    assert counts["service positions"] == 730 and counts["Center counter ends"] == 41
    assert counts["Center equipment trim"] == 228 and counts["other counter ends"] == 45
    assert counts["terminals"] == counts["terminal floors"] == 45
    assert counts["Mart registers"] == counts["Mart register caps"] == 12
    assert counts["Mart counters and cases"] == 84
    assert counts["secondary chairs"] == 103 and counts["house seats"] == 179
    assert counts["blue and yellow cushions"] == 228 and counts["sofa sections"] == 80
    assert counts["north lintel"] == counts["walkable north threshold"] == 3
    assert counts["cabinet and drawer trim"] == 5 and counts["bookcase"] == 2
    assert counts["drawer face"] == 1 and counts["fallen plant"] == 4
    assert counts["overturned chairs"] == 4 and counts["drawer floor"] == 1
    assert counts["terminal trim"] == 26
    assert counts["Safari pots"] == 26
    assert counts["Safari wall behind leaves"] + counts["Safari floor behind leaves"] == 26
    assert counts["aisle positions"] == 166 and counts["department registers"] == 2
    assert counts["club and house tables"] == 28 and counts["cafe tables"] == 16
    assert counts["lab benches"] == 3 * 6 and counts["1F cabin tables"] == 7 * 6
    assert counts["ship bins"] == 2 and counts["west plant wall"] == 3
    assert counts["mansion end caps"] == 135
    assert counts["ship tables"] == 102 and counts["bulkheads"] == 637
    assert counts["Saffron dividers"] == 48 and counts["Saffron warp pads"] == 30
    assert counts["Viridian dividers"] and counts["Cinnabar dividers"]
    assert counts["tower statues"] == 4
    assert counts["Indigo Plateau passage"] == 1
    assert counts["office wall returns"] == 136 and counts["office floor edges"] == 525
    assert counts["Power Plant rocks"] == 190 and counts["Power Plant drums"] == 70
    assert counts["drum overlaps"] == 39 and counts["Power Plant backing walls"] == 225
    assert counts["Trainer Tower posts"] == 8 * 18 and counts["post overlaps"] == 8 * 5
    assert counts["wall behind posts"] == 8
    assert counts["Game Corner machines"] == 30 and counts["machine overlaps"] == 6
    assert counts["lab threshold"] == 3
    assert counts["Bike Shop props"] == 10 and counts["wheel overlaps"] == 8
    assert counts["Bike Shop racks and walls"] == 15 and counts["Bike Shop ceiling trim"] == 11
    assert counts["Bike Shop counter return"] == 1
    assert counts["home PCs"] == 3
    assert counts["rooftop table"] == counts["bed tops"] == counts["lab housing"] == 4
    assert counts["monitor desks"] >= 6 and counts["house seats"] > 0
    assert counts["plants"] > 0 and counts["condo flooring"] > 0
    assert counts["wall screen halves"] == 74
    assert counts["glass quadrants"] == 47 * 4
    assert counts["wooden quadrants"] == 14 * 4
    assert counts["escalator triggers"] == 38
    assert counts["blue table quadrants"] == 40 * 4
    assert counts["mansion tables"] == 9 * 6
    assert counts["Mansion shaft edges"] == 5
    for label in ("museum cases", "museum casings", "museum trays", "cabin beds",
                  "galley counters", "fountain ends", "Mansion rubble", "Power Plant exits"):
        assert counts[label] > 0, label
    assert counts["regular staircases"] == 93 + 8  # Includes the ship interiors.


if __name__ == "__main__":
    all_surfaces(look(5, 4, 8, 6, 0, "table"))
