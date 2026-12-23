"""mGBA smoke test from one temporary spawn per map. Uses no personal save."""

import ctypes as c
import struct
import sys
import time
from pathlib import Path

import target

from tests.emulator.probe import (
    EWRAM,
    IWRAM,
    pos,
    pose,
    scene,
    shot,
    snapshot,
    u16,
    u32,
    v,
)
from tests.emulator.run import capture, data, dll, info, run


def at(addr, fmt="I"):
    return struct.unpack_from("<" + fmt, data, addr & 0xFFFFFF)[0]


def maps():
    groups = [at(target.ROM_gMapGroups + 4 * i) for i in range(43)] + [target.ROM_gMapGroups]
    for i, p in enumerate(groups[:-1]):
        for n in range((groups[i + 1] - p) // 4):
            m = at(p + 4 * n)
            layout = at(m)
            w, h, _, grid = struct.unpack_from("<IIII", data, layout & 0xFFFFFF)
            cells = struct.unpack_from("<%dH" % (w * h), data, grid & 0xFFFFFF)
            locs = [
                ((abs(k % w - w // 2) + abs(k // w - h // 2)), k % w, k // w)
                for k, b in enumerate(cells)
                if b & 0xC00 == 0 and b >> 12 != 1
            ]
            _, x, y = min(locs or [(0, w // 2, h // 2)])
            yield i, n, x, y, at(m + 23, "B")


def load(i, n, x, y):
    dll.retro_unload_game()
    struct.pack_into("<4B", data, 0xEFFFE0, i, n, x, y)
    assert dll.retro_load_game(c.byref(info))


def field(x):
    return (
        u32(x, IWRAM + 0x30F4) == target.ROM_CB2_Overworld_THUMB
        and u32(x, IWRAM + 0x30FC) == target.ROM_VBlankCB_Field_THUMB
        and not x[IWRAM + 0xF9C]
        and not x[EWRAM + 0x37ABF] & 128
    )


def verify(x, expected):
    if x[EWRAM + 0x3B174 : EWRAM + 0x3B184] != first:
        return "retired"
    if not field(x):
        return "script"
    camera, frame = scene(x), shot(x)
    sizes = ((camera, 0x10400), (frame, 0x3C00))
    allocated = all(
        EWRAM + 16 <= p <= EWRAM + 0x1C000 - n
        and u16(x, p - 16) == 1
        and u16(x, p - 14) == 0xA3A3
        and u32(x, p - 12) == n
        for p, n in sizes
    )
    separate = camera + 0x10400 <= frame - 16 or frame + 0x3C00 <= camera - 16
    if (
        v(x, "visible")
        and v(x, "mode") == expected
        and u16(x, 0x400) & 0x507 == 0x501
        and allocated
        and separate
    ):
        return "on"
    return "fallback"


def check(i, n, x, y, kind):
    load(i, n, x, y)
    run(180)
    for _ in range(9):
        a = snapshot()
        if field(a):
            break
        run(30)
    if not field(a) or pos(a)[2:] != (i, n):
        return ["script"] * 3
    run(3, "R SEL")
    run(54)
    a = snapshot()
    if not v(a, "visible") and field(a):
        run(95)
        a = snapshot()
    fp = verify(a, 1)
    initial_angle = pose(a)[6] if fp == "on" else None
    run(4, "LEFT")
    run(60)
    a = snapshot()
    turn = verify(a, 1)
    if turn == "on":
        capture("inspect_%d_%d" % (i, n))
        if initial_angle is None or (pose(a)[6] - initial_angle) & 65535 != 49152:
            turn = "inspect"
    run(3, "R SEL")
    run(12)
    a = snapshot()
    final = (
        "ok"
        if not v(a, "mode") and not v(a, "visible") and field(a) and (a[0x400] & 7) == 0
        else "inspect"
    )
    return [fp, turn, final]


first = Path("core.bin").read_bytes()[:16]
if __name__ == "__main__":
    a, b = map(int, sys.argv[1:3])
else:
    a, b = 0, 0
start = time.time()
if b:
    with open("maps-%03d.tsv" % a, "w", encoding="utf8") as f:
        for row in list(maps())[a:b]:
            result = check(*row)
            print(*row, *result, sep="\t", file=f, flush=True)
if b:
    print(a, b, round(time.time() - start, 1))
