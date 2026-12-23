import ctypes as c
import os
import struct
import sys
from pathlib import Path

import target

from tests.emulator.probe import EWRAM, IWRAM, snapshot, u16, u32
from tests.emulator.run import dll, run

if "fixture" in sys.argv:
    run(320)
    run(4, "R SEL")
    run(150)
    run(100, "DOWN")
    run(80, "UP")
    run(120, "DOWN")
    run(200)
    run(5, "A")
    run(350)
    run(5, "A")
    run(340)
else:
    assert "stock" in sys.argv
    dll.retro_get_memory_data.restype = c.c_void_p
    flash = (Path(os.environ["TEST_TMP"]) / "party.flash").read_bytes()
    assert len(flash) == 131072
    c.memmove(dll.retro_get_memory_data(0), flash, len(flash))
    run(230)
    for f in (130, 90, 105, 200, 400):
        run(5, "A")
        run(f)
    run(5, "B")
    run(170 + 90 + 138 + 90)
    for i in range(2300):
        run(1, "UP" if (i // 96) % 2 == 0 else "DOWN")
        if u32(snapshot(), IWRAM + 0x30F4) == target.ROM_BattleMainCB2_THUMB:
            break
    for _ in range(14):
        run(100)
        x = snapshot()
        if u32(x, EWRAM + 0x23BC8) == 1 and x[EWRAM + 0x22BC4] == 18:
            break
        run(3, "A")
    run(200)
# Check native video mode, callback and original battler positions.
video = set()
for j in range(600):
    run(1)
    x = snapshot()
    assert (
        u32(x, IWRAM + 0x30F4) == target.ROM_BattleMainCB2_THUMB
        and u32(x, IWRAM + 0x30FC) == target.ROM_VBlankCB_Battle_THUMB
    )
    assert not (x[0x400] & 7) and ("stock" in sys.argv or not x[IWRAM + 0x3D7C])
    assert not u16(x, 0x4BA) & 0x8000
    # The displayed battle terrain has no per-frame panning and
    # native battler coordinates do not drift during this decision.
    sprites = [EWRAM + 0x2063C + 68 * x[EWRAM + 0x23D44 + k] for k in range(2)]
    video.add((x[0x41C:0x420], *(x[a + 32 : a + 40] for a in sprites)))
# The game itself animates the active Pokemon's y2 offset by 0..2 pixels.
assert len({(regs, player[:6], foe) for regs, player, foe in video}) == 1
motion = {struct.unpack_from("<h", player, 6)[0] for regs, player, foe in video}
print("Native field offsets and player idle motion", motion)
assert motion == {0, 1, 2}
print("Fixed horizontal positions and terrain across 600 command frames.")
