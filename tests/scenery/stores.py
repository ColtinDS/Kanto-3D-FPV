"""Review available ground-level sightlines to each Center and Mart."""

import csv

from tests.emulator.probe import pos
from tests.emulator.run import capture
from tests.scenery.facades import geom, options, outdoor, start


def captures(g, n, cell, options, dx, dy):
    center = (cell(dx - 1, dy) & 1023) == 0x61
    kind = "Center" if center else "Mart"
    x0 = dx - 2
    x1 = x0 + (4 if center else 3)
    top = dy - (3 if center else 2)

    def horizontal(start, x, y):
        return all(not cell(k, y) & 3072 for k in range(min(start, x) + 1, max(start, x)))

    for side, turn in [("West", 1), ("Front", 2), ("East", 3)]:
        picks = []
        for x, y in options:
            if turn == 2:
                if not x0 <= x <= x1 or y <= dy or y > dy + 10:
                    continue
                score = abs(x - dx) * 2 + abs(y - dy - 7)
                if not all(
                    not (cell(x, k) & 3072)
                    or cell(x, k) & 1023 in (0x87, 0x8F, 0x97, 0xB0, 0xB1, 5, 4, 2, 3)
                    for k in range(dy + 1, y)
                ):
                    continue
            else:
                if not top <= y <= dy:
                    continue
                distance = x0 - x if turn == 1 else x - x1
                if not 1 <= distance <= 10 or not horizontal(x0 if turn == 1 else x1, x, y):
                    continue
                score = 2 * abs(distance - 5) + abs(dy - 1 - y)
            picks.append((score, x, y))
        result = "obstructed" if not picks else "no camera"
        sx = sy = "-"
        for _, x, y in sorted(picks)[:4]:
            startx = x
            if n == 15:
                if x + 1 >= 48 or cell(x + 1, y) & 3072:
                    continue
                startx = x + 1
            a = start(g, n, startx, y, turn)
            if not a:
                continue
            sx, sy = pos(a)[:2]
            capture("shop10_%d_%s_%s" % (n, kind, side))
            result = "sample"
            break
        yield n, kind, dx, dy, side, sx, sy, result


if __name__ == "__main__":
    with open("stores.tsv", "w", newline="") as out:
        log = csv.writer(out, delimiter="\t", lineterminator="\n")
        count = 0
        for g, n, *_ in outdoor():
            w, h, cell, doors = geom(g, n)
            for x, y, m in doors:
                if m != 0x62:
                    continue
                assert g == 3
                count += 1
                log.writerows(captures(g, n, cell, options(w, h, cell), x, y))
                out.flush()
        assert count == 29
