"""Toggle first-person view repeatedly on an isolated Pallet Town fixture."""

import ctypes as c
import struct
import sys
from pathlib import Path

from tests.emulator.probe import EWRAM, IWRAM, pos, ptr, snapshot, v
from tests.emulator.run import capture, dll, run

assert "fixture" in sys.argv and "pallet" in sys.argv
dll.retro_get_memory_data.restype = c.c_void_p
dll.retro_get_memory_size.restype = c.c_size_t


def flash():
    return c.string_at(dll.retro_get_memory_data(0), dll.retro_get_memory_size(0))


def heap(x):
    addr = EWRAM
    free = 0
    last = None
    for k in range(256):
        assert EWRAM <= addr <= EWRAM + 0x1BFF0
        used, mark, size, prev, nxt = struct.unpack_from("<HHIII", x, addr)
        assert mark == 0xA3A3 and used in (0, 1)
        if last is not None:
            assert ptr(prev) == last
        if not used:
            free += size
        last = addr
        addr = ptr(nxt)
        if addr == EWRAM:
            return free
        assert addr == last + 16 + size
    raise AssertionError("Heap list cycle")


def press(p, n=75):
    run(4, p)
    run(n)
    return snapshot()


def check(x, want):
    assert v(x, "mode") == want and v(x, "visible") == bool(want)
    assert pos(x) == pos(start)
    assert x[EWRAM + 0x24284 : EWRAM + 0x244DC] == start[EWRAM + 0x24284 : EWRAM + 0x244DC]
    assert x[EWRAM + 0x3B174 : EWRAM + 0x3B174 + len(core)] == core
    assert x[IWRAM + 0x3700 : IWRAM + 0x3700 + len(aux)] == aux
    return heap(x)


run(330)
core = Path("core.bin").read_bytes()
aux = Path("fast-loop.bin").read_bytes()
start = snapshot()
blank = flash()
initial = heap(start)
print("Starting heap", initial)
for k in range(6):
    x = press("R SEL")
    if k == 0:
        capture("pallet_south")
    assert check(x, 1) == initial - 81952
    x = press("LEFT", 39)
    check(x, 1)
    x = press("LEFT", 39)
    check(x, 1)
    if k == 0:
        capture("pallet_north")
    x = press("R SEL", 38)
    assert check(x, 0) == initial
    x = press("R B", 35)
    assert check(x, 0) == initial
    assert flash() == blank
    print("Cycle", k + 1, "ok", flush=True)
print("Repeated switching preserved the party, position, code, heap and emulated Flash.")
