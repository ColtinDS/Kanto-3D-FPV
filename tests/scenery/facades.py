"""mGBA exterior review. The game loads each location from a disposable fixture.
The layout check reads the renderer's live records independently of the C code.
An outdoor edge pass samples the nearest usable approach to each compass edge.
"""

import csv
import struct
import sys

import target

from tests.emulator.maps import at, field, load, maps, verify
from tests.emulator.probe import pos, pose, scene, snapshot, u16, u32, v
from tests.emulator.run import capture, data, run


def outdoor():
    return [r for r in maps() if r[-1] in (1, 2, 3)]


def geom(g, n):
    header = at(at(target.ROM_gMapGroups + 4 * g) + 4 * n)
    w, h, _, tiles, primary, secondary = struct.unpack_from("<6I", data, at(header) & 0xFFFFFF)

    def cell(x, y):
        return at(tiles + 2 * (w * y + x), "H")

    def doors():
        events = at(header + 4)
        if not events:
            return
        for j in range(at(events + 1, "B")):
            x, y = struct.unpack_from("<hh", data, (at(events + 8) + 8 * j) & 0xFFFFFF)
            if not (0 <= x < w and 0 <= y < h):
                continue
            m = cell(x, y) & 1023
            attr = at(at((primary if m < 640 else secondary) + 20) + 4 * (m % 640))
            if attr & 255 == 0x69:
                yield x, y, m

    return w, h, cell, list(doors())


def start(g, n, x, y, turns):
    load(g, n, x, y)
    run(310 if (g, n) == (3, 15) else 410 if (g, n) in ((1, 97), (3, 1)) else 210)
    for _ in range(0 if (g, n) == (3, 15) else 6):
        if field(snapshot()):
            break
        run(24)
    if (g, n) == (3, 15):
        for j in range(90):
            if field(snapshot()):
                break
            run(4, "B" if j % 3 else "A")
            run(20)
        run(30)
        x -= 1  # the native opening scene moves the trainer one step west
    a = snapshot()
    if not field(a) or pos(a) != (x, y, g, n):
        return
    run(4, "R SEL")
    run(113)
    a = snapshot()
    if verify(a, 1) != "on":
        return
    for _ in range((turns + (pose(a)[6] >> 14) - 1) % 4):
        run(4, "LEFT")
        run(50)
    a = snapshot()
    for _ in range(10):
        if verify(a, 1) != "on" or pos(a) != (x, y, g, n):
            return
        if (
            pose(a)[6:] == (((1 - turns) & 3) * 16384, 120, 0)
            and u16(a, scene(a) + 57812) == 120
            and not v(a, "complete")
        ):
            return a
        run(20)
        a = snapshot()


def options(w, h, cell):
    return [
        (x, y)
        for y in range(h)
        for x in range(w)
        if not cell(x, y) & 3072 and cell(x, y) >> 12 != 1
    ]


def first(g, n, points, turns):
    for x, y in dict.fromkeys(points):
        a = start(g, n, x, y, turns)
        if a:
            return a, *pos(a)[:2]
    raise AssertionError((g, n, points, turns))


def facades():
    with open("facades.tsv", "w", newline="") as out:
        log = csv.writer(out, delimiter="\t", lineterminator="\n")
        log.writerow("group map x y door style left width rows pixels profile".split())
        totals = [0, 0, 0, 0]
        for g, n, px, py, t in outdoor():
            w, h, cell, doors = geom(g, n)
            if not doors:
                continue
            opts = options(w, h, cell)
            a, x, y = first(g, n, [(px, py), opts[0], opts[-1], opts[len(opts) // 3]], 0)
            s = scene(a)
            count = u32(a, s + 66024)
            houses = [struct.unpack_from("<hhBBBB", a, s + 66028 + 8 * i) for i in range(count)]
            assert len(doors) <= count <= 24, (g, n, count, doors, houses)
            # Five Island has a house with three columns in town and
            # two on the eastern neighbor. Check both coordinate systems.
            if (g, n) == (3, 16):
                assert any(q[:4] == (28, 16, 5, 4) for q in houses)
            forms = s + 1448 + 199 * 256
            totals[0] += 1
            for (dx, dy, m), (bx, by, width, rows, code, center) in zip(doors, houses):
                left = bx - 7
                if left + width > w:
                    assert (g, n, dx, dy, width, left) == (3, 16, 22, 9, 5, 21)
                    _, _, other, _ = geom(3, 56)
                    assert [other(k, dy) & 1023 for k in (0, 1)] == [0x29C, 0x29D]
                assert left <= dx < left + width and by == dy + 7 and left >= 0, (g, n, dx, dy)
                profile = a[forms + code + 3]
                heights = [a[forms + 16 * (code + j) + 8] for j in range(4)]
                assert len(set(heights)) == 1 and rows * 16 - 12 <= heights[0] < rows * 16
                assert 1 <= profile <= 8 and a[forms + code] == 16 + profile
                style = "other"
                if m == 0x62:
                    pc = cell(dx - 1, dy) & 1023 == 0x61
                    assert (width, rows, center, heights[0]) == (
                        (5, 5, 1, 70) if pc else (4, 4, 0, 62)
                    )
                    assert left + 2 == dx
                    off = 43
                    color = a[
                        s + 1448 + (203 + (off >> 4)) * 256 + (15 - (off & 15)) * 16 + profile
                    ]
                    assert color in ((44, 45) if pc else (60, 61)), (g, n, dx, dy, color)
                    style = "Center" if pc else "Mart"
                    totals[2 if pc else 3] += 1
                log.writerow((g, n, dx, dy, hex(m), style, left, width, rows, heights[0], profile))
                totals[1] += 1
            out.flush()
            print(g, n, count, flush=True)
        a, _, _ = first(3, 56, [(3, 9), (4, 9)], 3)
        s = scene(a)
        assert any(
            struct.unpack_from("<hhBB", a, s + 66028 + 8 * j) == (4, 16, 5, 4)
            for j in range(u32(a, s + 66024))
        )
        capture("edge10_meadow")
        print("Five Island house checked from both maps")
        print("Exterior maps with doors, placements, Centers, Marts", totals)
        assert sum(totals[2:]) == 29


def edges(lo, hi):
    with open("edges-%02d.tsv" % lo, "w", newline="") as out:
        log = csv.writer(out, delimiter="\t", lineterminator="\n")
        for g, n, px, py, t in outdoor()[lo:hi]:
            w, h, cell, _ = geom(g, n)
            opts = options(w, h, cell)
            # Open sea has no dry land. Use water on the actual map.
            if not opts:
                opts = [(x, y) for y in range(h) for x in range(w) if cell(x, y) >> 12 == 1] or [
                    (px, py)
                ]
            for heading, (name, vx, vy) in enumerate(
                [("S", 0, 1), ("E", 1, 0), ("N", 0, -1), ("W", -1, 0)]
            ):

                def rank(xy):
                    x, y = xy
                    d = (h - 1 - y, w - 1 - x, y, x)[heading]
                    return (d, abs((x * 2 - w) if vy else (y * 2 - h)))

                poses = sorted(opts, key=rank)
                if (g, n) == (3, 15):
                    poses = [
                        (x + 1, y) for x, y in poses if x + 1 < w and not cell(x + 1, y) & 3072
                    ]
                choices = poses[:2] + poses[2:15:4] + [(px, py), opts[0], opts[-1]]
                try:
                    a, x, y = first(g, n, choices, heading)
                except AssertionError:
                    log.writerow((g, n, name, "-", "-", "-", "unverified"))
                    continue
                capture("edge10_%d_%d_%s" % (g, n, name))
                run(4, "R SEL")
                run(25)
                a = snapshot()
                assert field(a) and not v(a, "visible") and not (a[0x400] & 7)
                log.writerow((g, n, name, x, y, rank((x, y))[0], "ok"))
                out.flush()


if __name__ == "__main__":
    if "edges" in sys.argv:
        j = sys.argv.index("edges")
        edges(int(sys.argv[j + 1]), int(sys.argv[j + 2]))
    else:
        facades()
