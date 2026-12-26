"""Open and close Start on the normally reachable map-checks.tsv samples."""

import csv
import sys

from tests.emulator.maps import field, load, verify
from tests.emulator.probe import EWRAM, pos, pose, scene, shot, snapshot, u16, v
from tests.emulator.run import capture, run


def probe(i, n, x, y):
    load(i, n, x, y)
    run(220)
    for _ in range(12):
        if field(snapshot()):
            break
        run(20)
    if not field(snapshot()) or pos(snapshot())[2:] != (i, n):
        return "script"
    run(4, "R SEL")
    run(130)
    a = snapshot()
    if verify(a, 1) != "on":
        return "unavailable"
    head, loc, cam = pose(a)[6], pos(a), scene(a)
    run(4, "START")
    run(90)
    a = snapshot()
    if a[EWRAM + 0x3ABE0] == 255:
        return "no-start"
    if not (v(a, "visible") and u16(a, 0x400) == 0x1541 and scene(a) == cam and pose(a)[6] == head):
        return "menu"
    p = shot(a) + 5736  # Shot.pixels
    if a[p : p + 9600] != a[0x9700 : 0x9700 + 9600]:
        return "scene"
    run(4, "B")
    run(90)
    a = snapshot()
    if not (verify(a, 1) == "on" and pos(a) == loc and pose(a)[6] == head and cam == scene(a)):
        return "close"
    run(4, "R SEL")
    run(32)
    a = snapshot()
    return (
        "pass"
        if not v(a, "visible") and not v(a, "wanted") and u16(a, 0x400) & 7 == 0
        else "toggle"
    )


first_map, last_map = map(int, sys.argv[1:3])
with open("map-checks.tsv") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
with open(f"start_{first_map}.tsv", "w") as f:
    for row in rows[first_map:last_map]:
        if row["test"] not in ["initial", "recheck"] or row["first_person"] != "on":
            continue
        i, n, x, y = (int(row[key]) for key in ("group", "map", "sample_x", "sample_y"))
        verdict = probe(i, n, x, y)
        print(i, n, x, y, verdict, sep="\t", file=f, flush=True)
        if verdict != "pass":
            print(i, n, x, y, verdict, flush=True)
            capture("start_check_%d_%d" % (i, n))
