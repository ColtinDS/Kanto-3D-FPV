"""Native field text, script input, counters, and menus.
No script or NPC data edits.
"""

import struct

from tests.emulator.maps import load, verify
from tests.emulator.probe import (
    EWRAM,
    IWRAM,
    pos,
    pose,
    ptr,
    restore,
    scene,
    shot,
    snapshot,
    u16,
    u32,
    v,
)
from tests.emulator.run import capture, run

frames = 0


def begin(g, n, x, y, turns=0):
    global heading, start, scene_addr
    load(g, n, x, y)
    run(405)
    start = pos(snapshot())
    assert start == (x, y, g, n)
    run(4, "R SEL")
    run(100)
    for _ in range(turns):
        run(4, "LEFT")
        run(80)
    a = snapshot()
    assert verify(a, 1) == "on"
    heading = pose(a)[6]
    scene_addr = scene(a)
    assert heading == ((1 - turns) % 4) << 14 and pos(a) == start


def tick(n, key=""):
    global frames
    for i in range(n):
        run(1, key)
        a = snapshot()
        assert v(a, "visible") and v(a, "mode") == 1 and scene(a) == scene_addr
        assert u16(a, 0x400) == 0x1541 and u16(a, 0x40C) == 0x1B8B
        assert pose(a)[6] == heading and pos(a) == start, (frames, pos(a), pose(a))
        frames += 1


def press(key="A", delay=75):
    tick(4, key)
    tick(delay)


def clean():
    a = snapshot()
    p = shot(a) + 5736  # Shot.pixels
    assert pose(a)[7:] == (120, 0) and a[p : p + 9600] == a[0x9700 : 0x9700 + 9600]


def text(name):
    a = snapshot()
    assert a[IWRAM + 0xF9C]
    tiles = struct.unpack_from("<1024H", a, 0x10800)
    assert sum(0x198 <= t & 1023 < 0x200 for t in tiles) == 104
    clean()
    capture(name)


def menu(name):
    text(name)
    a = snapshot()
    w = EWRAM + 0x204B4 + 12
    assert not a[w]
    x, y, n, h = a[w + 1 : w + 5]
    pix = ptr(u32(a, w + 8))
    for i in range(n * h):
        t = u16(a, 0x10800 + 64 * (y + i // n) + 2 * (x + i % n)) & 1023
        assert 0x228 <= t < 0x300, (name, t)
        assert a[0x9000 + 32 * t : 0x9020 + 32 * t] == a[pix + 32 * i : pix + 32 * i + 32]
    return a[pix : pix + n * h * 32]


def finish():
    for _ in range(10):
        if not snapshot()[IWRAM + 0xF9C]:
            break
        press("B", 135)
    tick(55)
    assert verify(snapshot(), 1) == "on"
    clean()
    print("Closed", start, "FP frames checked", frames, flush=True)


begin(3, 0, 9, 10)
press(delay=430)
text("sign11")
finish()
begin(3, 1, 8, 27, 2)
press(delay=385)
text("man11")
press(delay=320)
text("man11b")
finish()
begin(5, 4, 7, 4, 2)
press(delay=35)
tick(430, "B")
text("hello11")
press(delay=35)
tick(450, "B")
yes = menu("yes11")
branch = snapshot()
press("DOWN", 22)
assert menu("no11") != yes
press(delay=340)
text("declined11")
finish()
restore(branch)
press(delay=510)
text("accepted11")
press(delay=510)
text("healed11")
finish()
begin(5, 4, 11, 2, 2)
press(delay=420)
press(delay=420)
pc = menu("pc11")
press("DOWN", 25)
assert menu("pc11b") != pc
finish()
begin(6, 3, 4, 3, 3)
press(delay=385)
menu("mart11")
checkpoint = snapshot()
finish()
restore(checkpoint)
run(4, "A")
run(160)
assert not v(snapshot(), "visible") and u16(snapshot(), 0x400) & 7 == 0
capture("buy11")
run(4, "B")
run(280)
a = snapshot()
assert v(a, "visible") and pose(a)[6] == heading and pos(a) == start
scene_addr = scene(a)
text("buyReturn11")
finish()
print(
    "PASS",
    frames,
    "frames. Sign, multi-page conversation, both healing responses, PC, shop and return.",
)
