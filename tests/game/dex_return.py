"""Load only the disposable test Flash from native.py fixture."""

import ctypes as c
import os
import sys
from pathlib import Path

import target

from tests.emulator.probe import EWRAM, IWRAM, pos, pose, snapshot, u32, v
from tests.emulator.run import capture, dll, run

assert "reload" in sys.argv and "fixture" not in sys.argv
dll.retro_get_memory_data.restype = c.c_void_p
flash = (Path(os.environ["TEST_TMP"]) / "party.flash").read_bytes()
assert len(flash) == 131072
c.memmove(dll.retro_get_memory_data(0), flash, len(flash))
run(230)
for f in (130, 90, 105, 200, 400):
    run(5, "A")
    run(f)
run(5, "B")
run(170)
run(4, "R SEL")
run(175)
a = snapshot()
heading = pose(a)[6]
print("Started", pos(a), v(a, "visible"), heading)
run(4, "START")
run(80)
assert v(snapshot(), "visible")
for i in range(7):
    if snapshot()[EWRAM + 0x370F4] == 0:
        break
    run(3, "UP")
    run(12)
capture("dexselect12")
run(3, "A")
run(195)
capture("dexopen12")
assert (
    v(snapshot(), "wanted")
    and not v(snapshot(), "visible")
    and u32(snapshot(), IWRAM + 0x30F4) == target.ROM_CB2_PokedexScreen_THUMB
)
print(
    "Selected",
    v(snapshot(), "wanted"),
    v(snapshot(), "visible"),
    hex(u32(snapshot(), IWRAM + 0x30F4)),
)
for _ in range(3):
    if v(snapshot(), "visible"):
        break
    run(3, "B")
    run(240)
a = snapshot()
print("Returned", v(a, "wanted"), v(a, "visible"), a[IWRAM + 0xF9C], pose(a)[6])
capture("dexback12")
assert v(a, "visible") and pose(a)[6] == heading and a[IWRAM + 0xF9C]
