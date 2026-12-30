"""Check field behavior identified during the v1.4.1 campaign in disposable mGBA fixtures."""

import struct
import sys

import target
from tests.emulator import run as video
from tests.emulator.maps import field, load, verify
from tests.emulator.probe import IWRAM, pose, pos, ptr, restore, scene, snapshot, sym, u16, v
from tests.emulator.run import capture, run

TOGGLE = "R SEL"


def press(button=TOGGLE, frames=4, idle=108):
    run(frames, button)
    run(idle)
    return snapshot()


def check(s, coords, direction):
    assert pos(s) == coords, (pos(s), coords)
    assert verify(s, 1) == "on", (coords, verify(s, 1))
    assert pose(s)[6:] == (direction << 14, 120, 0), (coords, direction, pose(s))
    assert u16(s, scene(s) + 52) == 120 and not v(s, "complete")
    assert u16(s, sym["desired"]) == direction << 14


def spawn(group, number, x, y, direction, wait=350):
    load(group, number, x, y)
    run(wait)
    assert field(snapshot())
    s = press()
    for _ in range((direction - (pose(s)[6] >> 14)) % 4):
        s = press("RIGHT", 3, 67)
    check(s, (x, y, group, number), direction)
    return s


def ground(s):
    return s[0x9700:0x9700 + 9600]


def live(s, x, y):
    w, h, addr = struct.unpack_from("<III", s, IWRAM + (target.RAM_VMap & 65535))
    assert 0 <= x + 7 < w and 0 <= y + 7 < h
    return u16(s, ptr(addr) + 2 * (x + 7 + (y + 7) * w))


def updated(start, current, name):
    assert ground(start) != ground(current), name
    capture(name)
    for _ in range(4):
        turned = press("LEFT", 4, 84)
    assert ground(current) == ground(turned), name
    assert not v(press(), "mode")
    assert ground(press()) == ground(current), name
    restore(current)


def doors():
    for n, x, y, direction, dx, dy in [(49, 22, 12, 2, -1, 0), (48, 5, 10, 3, 0, -1)]:
        start = spawn(1, n, x, y, direction)
        cells = [(x + i * dx, y + i * dy) for i in (1, 2)]
        assert all(live(start, *xy) & 0xc00 for xy in cells)
        capture(f"closed{n}")
        for _ in range(7):
            s = press("A", 4, 160)
            if field(s):
                break
        check(s, (x, y, 1, n), direction)
        assert all(live(s, *xy) == 0x3335 for xy in cells)
        updated(start, s, f"open{n}")
        for i in range(1, 4):
            check(press("UP", 12, 90), (x + dx * i, y + dy * i, 1, n), direction)
        print("Card Key", n, "redraw, rotation, reset and passage OK")


def ice():
    for y in [15, 16]:
        before = spawn(1, 111, 8, y, 3)
        capture(f"intact{y}")
        assert live(before, 8, 14) == 0x3359
        for button in ("UP", "DOWN"):
            for _ in range(y - 14):
                s = press(button, 11, 100)
        check(s, (8, y, 1, 111), 3)
        assert live(s, 8, 14) == 0x335a
        updated(before, s, f"crack{y}")
        if y == 16:
            press("UP", 11, 100)
        check(press("UP", 11, 400), (8, 14, 1, 112), 3)
        print("Icefall", y, "redraw, rotation, reset and drop OK")


def controls():
    spawn(4, 1, 11, 2, 2)
    press("UP", 10, 65)
    stair = press("LEFT", 4, 62)
    check(stair, (10, 2, 4, 1), 1)
    room = spawn(4, 1, 4, 5, 3)
    for loc, start, direction in [("stair", stair, 1), ("bedroom", room, 3)]:
        for lead in range(16):
            restore(start)
            run(lead, "R")
            off = press(TOGGLE, 4, 140)
            assert not v(off, "mode") and not v(off, "wanted") and field(off)
            assert pos(off) == pos(start), (loc, lead, pos(off))
            check(press(), pos(start), direction)
        print(loc, "R lead 0-15 OK")
    for first, second in [("LEFT", "RIGHT"), ("RIGHT", "LEFT")]:
        for length in (4, 12, 24, 48):
            for gap in (0, 1):
                restore(room)
                press(first, length, gap)
                check(press(second, 12, 84), pos(room), 3)
        restore(room)
        check(press(first, 48, 84), pos(room), 2 if first == "LEFT" else 0)
    for length in (9, 12, 15, 18, 24):
        restore(room)
        check(press("R", length, 110), (5, 5, 4, 1), 3)
    restore(room)
    check(press("L", 12, 110), (3, 5, 4, 1), 3)
    for length in (8, 9, 12, 15, 16, 18, 24, 32):
        restore(room)
        check(press("L R", length, 110), pos(room), 3)
    for length in (9, 12, 15):
        for mixed, single in (("UP R", "UP"), ("RIGHT R", "RIGHT"), ("LEFT R", "LEFT")):
            restore(room)
            expected = press(single, length, 110)
            restore(room)
            check(press(mixed, length, 110), pos(expected), pose(expected)[6] >> 14)
    restore(room)
    run(4, TOGGLE)
    off = press("R", 30, 100)
    assert not v(off, "mode") and pos(off) == pos(room)
    run(4, TOGGLE)
    check(press("R", 30, 100), pos(room), 3)
    print("reversals, held turns, solo shoulders and cancellation OK")


def interaction():
    start = spawn(5, 4, 7, 4, 1)
    for button, turn in [("DOWN", ""), ("L", "LEFT"), ("R", "RIGHT")]:
        restore(start)
        b = press(turn, 4, 62)
        for gap in [0, 1, 5, 12, 16, 17, 18, 19, 24, 30, 32, 33, 36, 60]:
            restore(b)
            press(button, 24, gap)
            s = press("A", 4, 120)
            check(s, pos(start), pose(b)[6] >> 14)
            if gap == 17:
                capture("guard" + button)
        print(button, "no rear or side interaction")
    restore(start)
    for _ in range(2):
        press("RIGHT", 4, 70)
    assert not field(press("A", 4, 150))
    capture("nurseTalk")
    print("normal nurse interaction OK")


def drops():
    for x, dest in [(18, (19, 22, 1, 59)), (19, (20, 22, 1, 59)), (20, (20, 22, 1, 59)),
                    (23, (27, 17, 1, 60)), (24, (27, 17, 1, 60))]:
        spawn(1, 61, x, 16, 1)
        capture(f"approach{x}")
        check(press("UP", 12, 140), (x, 17, 1, 61), 1)
        assert len(set(ground(snapshot()))) > 4 and any(video.frame[0][:480])
        capture(f"rim{x}")
        check(press("UP", 12, 450), dest, 1)
        print("drop", x, "to", dest, "OK")


def timing():
    for wait, cadence in [(370, 110), (410, 110), (410, 59), (370, 59), (470, 110), (409, 111)]:
        load(3, 8, 15, 17)
        run(wait)
        press(TOGGLE, 4, 110)
        for j in range(4):
            s = snapshot()
            last = ground(s)
            draws = []
            settled = None
            for tick in range(cadence):
                run(1, "LEFT" if tick < 4 else "")
                s = snapshot()
                assert verify(s, 1) == "on" and any(video.frame[0][:480])
                if ground(s) != last:
                    draws.append(tick)
                    last = ground(s)
                angle = ((-j) & 3) << 14
                if (settled is None and pose(s)[6:] == (angle, 120, 0)
                        and not v(s, "complete") and u16(s, scene(s) + 52) == 120):
                    settled = tick
            print("turn", j + 1, wait, cadence, "release", settled - 3 if settled else None, "draws", draws)
            check(s, (15, 17, 3, 8), angle >> 14)
            assert settled - 3 <= 50 and draws[0] < 16
            assert max(b - a for a, b in zip(draws, draws[1:])) <= 18
            if wait == 370 and cadence == 110:
                capture(f"cinnabar{j + 1}")


if __name__ == "__main__":
    if "card" in sys.argv:
        doors()
    else:
        assert "postgame" in sys.argv
        ice()
        controls()
        interaction()
        drops()
        timing()
