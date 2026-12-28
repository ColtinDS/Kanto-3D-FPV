"""Verify the two pot placements, Route 14 sign and adjoining Route 13 rails.

Run with the same local mGBA fixture as tests.maps.details and Unicorn.
No ROM, save or adapter is used by the distributed sender for these tests.
"""
import struct

import target
from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_INTR, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP

from tests.emulator.map_bios import bios
from tests.emulator.maps import at, data, maps
from tests.emulator.probe import EWRAM, IWRAM, scene, sym
from tests.maps.details import TEXTURES, look, rendered


def check_plant_art(s):
    # mGBA's 4bpp VRAM image starts at 0x1000. Compare the 16x32
    # transparent cutout pixel for pixel with all eight cartridge tiles.
    base = scene(s) + TEXTURES + 135 * 256
    for x in range(16):
        col = base + x * 64
        assert s[col + 63] == 32
        for y in range(32):
            tile = 0x60 + y // 16 * 2 + y // 8 % 2 * 16 + x // 8
            pair = s[0x1000 + tile * 32 + y % 8 * 4 + x % 8 // 2]
            assert s[col + 31 - y] == pair >> (4 * (x & 1)) & 15, (x, y)


def all_pots(s):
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

    rooms = normal = shifted = 0
    for g, n, _, _, kind in maps():
        hdr = at(at(target.ROM_gMapGroups + g * 4) + n * 4)
        layout = at(hdr)
        w, h, _, raw, pri, sec = struct.unpack_from("<6I", data, layout & 0xffffff)
        if pri != target.ROM_gTileset_Building or kind != 8:
            continue
        cells = struct.unpack_from(f"<{w * h}H", data, raw & 0xffffff)

        def overlay(a):
            m = a & 1023
            addr = at((pri if m < 640 else sec) + 12) + (m % 640) * 16 + 8
            return struct.unpack_from("<4H", data, addr & 0xffffff)

        pots = [i for i, a in enumerate(cells) if overlay(a) in
                ((0x62, 0x63, 0x72, 0x73), (0x70, 0x71, 0x62, 0x63))]
        if not pots:
            continue
        rooms += 1
        pad = w + 15
        grid = bytearray(2 * pad * (h + 14))
        for y in range(h):
            struct.pack_into(f"<{w}H", grid, 2 * ((y + 7) * pad + 7), *cells[y * w:y * w + w])
        cpu.mem_write(scratch, bytes(grid))
        cpu.mem_write(target.RAM_VMap, struct.pack("<III", pad, h + 14, scratch))
        cpu.mem_write(target.RAM_gMapHeader, bytes(data[hdr & 0xffffff:(hdr & 0xffffff) + 28]))
        gate = at(hdr + 18, "H") in (176, 208, 209, 220, 221, 222, 223, 224)
        cpu.mem_write(address, struct.pack("<IBBH", layout, g, n, gate))
        cpu.mem_write(address + 8, bytes([1, (sec - target.ROM_gTileset_General) >> 3, 1, 0]))
        cpu.mem_write(address + 424, bytes(1024))  # Reset texture lookup per tileset.
        # Load this room's tile classifications, just as a real map entry does.
        cpu.reg_write(UC_ARM_REG_SP, 0x03007e00)
        cpu.reg_write(UC_ARM_REG_LR, stop | 1)
        setup = 0x02000000 + sym["gate_art"] - EWRAM
        cpu.emu_start(setup | 1, stop, count=500000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop
        for i in pots:
            x, y = i % w, i // w
            assert cells[i] & 0xc00 and y > 0
            assert query(x, y) >> 8 == 1, (g, n, x, y)
            wall = 31 if cells[i - w] & 0xc00 else 0
            if sec == target.ROM_gTileset_Building + 48 and cells[i - w] & 1023 == 0x2D3:
                wall = 60  # Continuous wall behind the left Center plant.
            assert query(x, y - 1) >> 8 == wall, (g, n, x, y, wall)
            if overlay(cells[i])[0] == 0x70:
                assert overlay(cells[i + w]) == (0x72, 0x73, 0, 0)
                assert query(x, y + 1) >> 8 == 0
                shifted += 1
            else:
                normal += 1
    print("Pot placements", rooms, "maps", normal, "standard", shifted, "shifted")
    assert (rooms, normal, shifted) == (142, 333, 43)


def check():
    for g, n, x, y, d, px, py, name in [
        (24, 1, 11, 5, 3, 11, 2, "lookout"),
        (24, 1, 4, 2, 2, 1, 2, "west"),
        (24, 1, 8, 2, 0, 11, 2, "east"),
        (24, 1, 1, 7, 1, 1, 10, "south"),
        (24, 0, 11, 5, 3, 11, 2, "lobby"),
        (4, 0, 4, 7, 2, 1, 7, "home"),
        (4, 0, 9, 7, 0, 12, 7, "home-east"),
        (5, 4, 1, 4, 3, 1, 1, "shifted"),
        (6, 0, 0, 4, 3, 0, 1, "shifted-corner"),
    ]:
        s = look(g, n, x, y, d, "plant-" + name)
        check_plant_art(s)
        assert rendered(s, px, py) >> 8 == 1, name
        if name == "lookout":
            all_pots(s)
    s = look(3, 32, 17, 11, 0, "route14-east")
    assert [rendered(s, 24, y) for y in (12, 13, 14)] == [0x0e09] * 3
    assert rendered(s, 17, 12) >> 8 == 9
    for x, y, d, angle in [(12, 11, 1, "south"), (15, 18, 2, "west"),
                           (10, 19, 3, "north"), (10, 19, 0, "east")]:
        s = look(3, 32, x, y, d, "route14-tree-" + angle)
        assert rendered(s, 12, 18) == 0x0208
        if angle == "south":
            # The next tree starts one cell farther east. Its crown alone
            # should not be projected as an extra trunk at (13,18).
            assert rendered(s, 11, 18) == 0x0107
            assert rendered(s, 13, 18) == 9
            assert [rendered(s, i, 19) for i in (12, 13)] == [0x0307, 0x0408]
    s = look(3, 31, 3, 13, 2, "route13-west")
    assert [rendered(s, 0, y) for y in (12, 13, 14)] == [0x0e09] * 3
    print("PASS potted plants, Route 14 and connecting rails")


if __name__ == "__main__":
    check()
