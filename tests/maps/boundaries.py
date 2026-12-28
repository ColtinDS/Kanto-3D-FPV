"""Check Gym walls, office partitions, default room rules and the League entrance.

Run with tests.maps.boundaries fixture postgame on a disposable mGBA core.
The open-door case uses the retail layout before the lock script runs.
"""
import struct

import target

from tests.emulator.probe import IWRAM, ptr, restore, u16
from tests.maps.details import (
    TEXTURES, scene, at, capture, data, load, look, pos, pose, rendered, run, snapshot, verify,
)
from tests.maps.interiors import intact


def door(x, direction, unlocked):
    load(1, 49, x, 12)
    run(300)
    s = bytearray(snapshot())
    w, _, grid = struct.unpack_from("<3I", s, IWRAM + target.RAM_VMap - 0x03000000)
    hdr = at(at(target.ROM_gMapGroups + 4) + 4 * 49)
    width, _, _, raw = struct.unpack_from("<4I", data, at(hdr) & 0xffffff)
    # Only the six cells in this temporary emulator snapshot change.
    # Never alter a save or the source cartridge image.
    for j in range(11, 14):
        for i in (20, 21):
            offset = ptr(grid) + 2 * ((j + 7) * w + i + 7)
            assert u16(s, offset) & 1023 == 0x3c0 + (j - 11) * 2 + i - 20
            if unlocked:
                value = at(raw + 2 * (j * width + i), "H")
                struct.pack_into("<H", s, offset, value)
    if unlocked:
        restore(bytes(s))
    run(4, "R SEL")
    run(100)
    for _ in range(((pose(snapshot())[6] >> 14) - direction) % 4):
        run(4, "LEFT")
        run(62)
    s = snapshot()
    assert verify(s, 1) == "on" and pose(s)[6] == direction << 14
    intact(s)
    near = 20 if direction == 0 else 21
    for y in (12, 13):
        cell = rendered(s, near, y)
        assert (0 < cell < 256) if unlocked else (cell == 0x3c83)
    label = ("west" if direction else "east") + ("-open" if unlocked else "-locked")
    capture(label)
    run(62, "UP")
    run(70)
    s = snapshot()
    assert verify(s, 1) == "on" and pos(s)[2:] == (1, 49)
    # The native collision stops the player on the approach, or allows
    # movement through both cells once the shutter has been removed.
    assert pos(s)[0] == x + (-1 if direction else 1) * (4 if unlocked else 2)
    capture(label + "-move")


def check():
    for g, n, x, y, directions, place in [
        (3, 3, 24, 20, (0,), "cerulean"),
        (3, 3, 23, 21, (0,), "side"),
        (3, 3, 30, 25, (3,), "gym"),
        (3, 3, 27, 23, (3,), "sign"),
        (1, 42, 14, 16, (2, 0, 1), "rocket"),
        (1, 49, 16, 10, (0, 2), "silph"),
        (0, 1, 5, 4, (0, 2, 3), "link"),
        (0, 1, 2, 6, (3,), "link-north"),
        (0, 1, 9, 5, (1,), "link-south"),
        (0, 0, 5, 5, (0, 2), "battle"),
        (0, 2, 5, 6, (1, 2), "record"),
        (0, 3, 6, 6, (0, 2), "multi"),
        (13, 0, 4, 6, (3,), "lobby"),
        (13, 0, 4, 4, (3,), "passage"),
    ]:
        for d in directions:
            s = look(g, n, x, y, d, place + str(d))
            intact(s)
            if place == "cerulean":
                assert rendered(s, 27, 20) == rendered(s, 27, 21) & 255
                assert rendered(s, 27, 21) >> 8 == 12
                assert rendered(s, 28, 20) >> 8 == 37
            if place == "rocket" and d == 2:
                assert 0 < rendered(s, 11, 18) < 256
                assert rendered(s, 9, 16) == 0x3cd1
            if place == "silph" and d == 0:
                assert rendered(s, 20, 10) == 0x3cd1
                assert rendered(s, 20, 12) == 0x3c83
            if g == 0:
                # These four maps use the shared indoor rules alone.
                rules = scene(s) + TEXTURES + 143 * 256
                assert not any(s[rules + 640:rules + 1024])
            if place in ("lobby", "passage"):
                assert rendered(s, 4, 0) == 0x3cd4
                assert 0 < rendered(s, 4, 1) < 256
    for x, direction in [(17, 0), (24, 2)]:
        for unlocked in (False, True):
            door(x, direction, unlocked)
    print("PASS five areas, four fallback layouts and both sides of locked and open shutters")


if __name__ == "__main__":
    check()
