"""Hold forward over each stair or escalator and verify the first FPV heading.

From a built target directory run python -m tests.field.landings fixture postgame.
Pass 'sample' for a smaller set that includes both kinds of landing.
"""

import sys

import target

from tests.emulator.maps import at, capture, field, load, maps, pos, pose, run, snapshot, verify
from tests.emulator.probe import ptr, u16, sym, v


def stairs():
    # Look up both ends independently. Some floors reverse the approach and
    # others continue straight. Celadon's roof uses an east-arrow exit.
    events = {}
    for g, n, *_ in maps():
        header = at(at(target.ROM_gMapGroups + 4*g) + 4*n)
        layout, table = at(header), at(header+4)
        if not table:
            continue
        for i in range(at(table+1, "B")):
            row = at(table+8) + 8*i
            x, y = at(row, "h"), at(row+2, "h")
            tile = at(at(layout+12) + 2*(y*at(layout)+x), "H")
            bank, index = divmod(tile & 1023, 640)
            attrs = at(at(layout+16+4*bank)+20)
            kind = at(attrs+4*index, "B")
            dest = (at(row+7, "B"), at(row+6, "B"), at(row+5, "B"))
            events[g, n, i] = (x, y, kind, dest, tile & 0xc00)
    for key, (x, y, kind, dest, blocked) in events.items():
        if blocked or dest not in events:
            continue
        dx, dy, exit_kind, *_ = events[dest]
        if 0x6a <= kind <= 0x6f or (kind == 0x62 and exit_kind == 0x6d):
            yield key, (x, y, kind), dest, (dx, dy, exit_kind)


def check(key, entry, dest, landing, release=False):
    x, y, kind = entry
    dx, dy, exit_kind = landing
    escalator = kind in (0x6a, 0x6b)
    west = escalator or kind in (0x6d, 0x6f)
    east_exit = exit_kind in (0x6a, 0x6b, 0x6d, 0x6f)
    expected = 0 if east_exit else 32768
    # Escalators trigger on stepping onto them. Stairs trigger on pressing
    # towards the staircase while already standing on the approach tile.
    load(*key[:2], x + int(escalator), y)
    run(220)
    # Large floors can still be fading in when smaller rooms accept input.
    for _ in range(18):
        if field(snapshot()):
            break
        run(15)
    run(10)
    run(3, "R SEL")
    run(60)
    s = snapshot()
    assert verify(s, 1) == "on", ("setup", pos(s))
    turns = ((pose(s)[6] >> 14) - 2*west) % 4
    for _ in range(min(turns, 4-turns)):
        run(3, "RIGHT" if turns == 3 else "LEFT")
        run(43)
    s = snapshot()
    assert pose(s)[6] == 32768*west, ("approach", pos(s), pose(s)[6])
    run(26, "UP")
    pad = "" if release else "UP"
    for _ in range(65):
        run(4, pad)
        s = snapshot()
        if field(s) and pos(s)[2:] == dest[:2] and v(s, "mode"):
            break
    else:
        raise AssertionError(("no landing", pos(s), pose(s)[6]))
    # Check the live input target as well as the angle used by the renderer.
    obj = ptr(target.RAM_gObjectEvents) + 36*s[ptr(target.RAM_gPlayerAvatar_5)]
    assert s[obj+24] & 15 == (4 if east_exit else 3), ("trainer", pos(s), s[obj+24])
    assert u16(s, sym["desired"]) == pose(s)[6] == expected, ("heading", pos(s), pose(s)[6])
    # One step is enough. In the Celadon rear stairwell a second forward
    # step deliberately continues to the next floor in the same direction.
    # Some Pokemon Tower trainers lock input on the very first tile.
    run(32 if escalator else 10, pad)
    for _ in range(32):
        s = snapshot()
        if v(s, "visible"):
            break
        run(1)
    px, py, g, n = pos(s)
    assert v(s, "visible") and (g, n) == dest[:2], ("returned", pos(s))
    assert pose(s)[6] == expected and py == dy, ("late heading", pos(s), pose(s)[6])
    distance = (px-dx) * (1 if east_exit else -1)
    assert distance >= int(escalator), ("wrong side", pos(s), landing)
    if release:
        assert distance == int(escalator), ("moved without input", pos(s))
    elif escalator:
        assert distance > 1, ("did not walk clear", pos(s))
    if key[:2] in ((5, 4), (5, 5), (1, 42), (10, 1), (32, 0)):
        capture("landing-%d-%d-%d-%d" % (*key, release))
    return distance


if __name__ == "__main__":
    cases = list(stairs())
    assert len(cases) == 162, len(cases)
    sample = {(5, 4), (5, 5), (32, 0), (32, 1), (13, 0), (13, 1), (1, 42),
              (1, 43), (10, 1), (10, 4), (10, 5), (4, 0), (4, 1), (2, 3)}
    if "sample" in sys.argv:
        cases = [c for c in cases if c[0][:2] in sample]
    for arg in sys.argv:
        if arg.startswith("part="):
            index, count = map(int, arg[5:].split("/"))
            assert 0 <= index < count <= len(cases)
            cases = cases[index::count]
    failures = []
    for case in cases:
        try:
            result = check(*case, release="release" in sys.argv)
            print("OK", *case, "steps", result, flush=True)
        except AssertionError as error:
            failures.append(case[0])
            print("FAIL", *case, error, flush=True)
    assert not failures, failures
    print("PASS", len(cases), "directional landings")
