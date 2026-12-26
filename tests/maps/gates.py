"""Walk both ways through all 13 gatehouses and all five pairs of stairs.

Run as tests.maps.gates fixture with the same environment as emulator.maps.
The setup spawns once per approach. Only regular button presses follow.
"""

from pathlib import Path

from tests.emulator.maps import EWRAM, capture, load, pos, pose, run, snapshot, verify

# Each line has a name, interior map and exterior/interior threshold pairs.
# Directions in this camera are east, south, west, north.
sites = [
    ("R02-forest-south", (15, 0), [(3, 20, 5, 51, 3, 7, 10), (1, 0, 29, 62, 1, 7, 1)]),
    ("R02-forest-north", (15, 3), [(1, 0, 5, 9, 3, 7, 10), (3, 20, 5, 13, 1, 7, 1)]),
    ("R02-east", (15, 2), [(3, 20, 18, 46, 3, 7, 10), (3, 20, 18, 41, 1, 7, 1)]),
    ("R05", (17, 1), [(3, 10, 34, 5, 3, 4, 9), (3, 23, 24, 32, 1, 4, 1)]),
    ("R06", (18, 0), [(3, 24, 12, 5, 3, 4, 9), (3, 10, 34, 46, 1, 4, 1)]),
    ("R07", (19, 0), [(3, 25, 15, 10, 0, 1, 5), (3, 10, 8, 27, 2, 11, 5)]),
    ("R08", (20, 0), [(3, 10, 58, 27, 0, 1, 5), (3, 26, 7, 10, 2, 11, 5)]),
    ("R11", (22, 0), [(3, 29, 58, 10, 0, 1, 6), (3, 29, 65, 10, 2, 11, 6)]),
    ("R12", (23, 0), [(3, 30, 14, 21, 3, 5, 11), (3, 30, 14, 15, 1, 5, 1)]),
    ("R15", (24, 0), [(3, 33, 9, 11, 0, 1, 6), (3, 33, 16, 11, 2, 11, 6)]),
    (
        "R16",
        (25, 1),
        [
            (3, 34, 20, 6, 0, 1, 3),
            (3, 34, 27, 6, 2, 11, 3),
            (3, 34, 20, 13, 0, 1, 12),
            (3, 34, 27, 13, 2, 11, 12),
        ],
    ),
    ("R18", (26, 0), [(3, 36, 41, 9, 0, 1, 6), (3, 36, 48, 9, 2, 11, 6)]),
    ("League", (28, 0), [(3, 41, 8, 5, 3, 7, 10), (3, 42, 8, 153, 1, 7, 1)]),
]
tables = Path("tables.bin").read_bytes()


def check(target, angle):
    s = snapshot()
    assert s[EWRAM + 0x3F76C : EWRAM + 0x3F76C + len(tables)] == tables, "tables changed"
    assert pos(s)[2:] == target, (pos(s), target)
    assert verify(s, 1) == "on", (pos(s), verify(s, 1))
    assert pose(s)[6] == angle << 14, (pose(s)[6], angle)


def case(name, source, x, y, direction, dest, distance):
    dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][direction]
    if y > 127:
        # The test spawn has signed coordinates. Enter Route 23 through
        # the gate, then turn around on the badge-check path.
        load(28, 0, 7, 2)
        run(265)
        run(30, "UP")
        run(225)
        run(32, "UP")
        run(60)
    else:
        load(*source, x - dx * distance, y - dy * distance)
        run(265)
    s = snapshot()
    assert pos(s) == (x - dx * distance, y - dy * distance, *source), ("spawn", pos(s))
    run(4, "R SEL")
    run(94)
    for _ in range(((pose(snapshot())[6] >> 14) - direction) % 4):
        run(4, "LEFT")
        run(55)
    check(source, direction)
    capture(name)
    run(16 * distance + 13, "UP")
    run(220)
    # The forest entrance plays the native location artwork first.
    if dest == (1, 0):
        run(255)
    capture(name + "-arrival")
    check(dest, direction)
    print("PASS", name, pos(snapshot()), flush=True)


def cases():
    for label, inside, doors in sites:
        for i, (g, n, x, y, d, u, w) in enumerate(doors):
            name = label + "-" + str(i)
            yield (name + "-entry", (g, n), x, y, d, inside, 2)
            # The unbadged test party is stopped at the check one
            # square before the League exit. Test the actual warp from there.
            yield (name + "-exit", inside, u, w, (d + 2) % 4, (g, n), 1 if n == 42 else 2)
        g, n = inside
        if 22 <= g <= 26:
            x = 8 if g == 23 else 9
            y = 16 if g == 25 else 10
            yield (label + "-up", inside, x, y, 0, (g, n + 1), 1)
            yield (label + "-down", (g, n + 1), 10, 9, 2, inside, 1)


if __name__ == "__main__":
    import sys

    failures = []
    selected = list(cases())
    assert len(selected) == 66
    if len(sys.argv) > 2:
        selected = [row for row in selected if row[0] in sys.argv[2:]]
    for row in selected:
        try:
            case(*row)
        except AssertionError as e:
            failures.append(row[0])
            print("FAIL", row[0], e, flush=True)
    print(len(selected) - len(failures), "passed out of", len(selected), failures)
    assert not failures
