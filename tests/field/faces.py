"""Temporary actor and sprite orientation checks for the four cardinal views."""

import target

from tests.emulator import run as video
from tests.emulator.maps import at, load
from tests.emulator.probe import IWRAM, pos, pose, snapshot, v
from tests.emulator.run import capture, data, run
from tests.field.depth import measure, stand

centers = []


def tap(k, n):
    run(4, k)
    run(n)


for turn in range(4):
    dx, dy = [(0, 1), (1, 0), (0, -1), (-1, 0)][turn]
    stand(8, 13, 8 - dx, 13 - dy)
    objects = at(at(at(target.ROM_gMapGroups + 12)) + 4) + 4
    data[(at(objects) & 0xFFFFFF) + 24 + 9] = [7, 9, 8, 10][turn]
    load(3, 0, 8 - dx, 13 - dy)
    run(400)
    tap("R SEL", 125)
    for _ in range(turn):
        tap("LEFT", 84)
    capture("field-face%d" % turn)
    tap("A", 360)
    capture("field-conversation%d" % turn)
    a = snapshot()
    assert v(a, "visible") and a[IWRAM + 0xF9C] and pose(a)[6] == ((1 - turn) % 4) << 14
    (x, y, scale, foot, _), npc, pl = measure(a)
    assert x == 120 and scale == 42 and abs(foot - 147) <= 1, (x, y, scale, foot)
    assert npc[1][:2] == (15, 20) and pos(a)[:2] == (8 - dx, 13 - dy)
    # Compare the face itself inside the dialogue view, away from its edges.
    raw, _, _, stride = video.frame
    centers.append(b"".join(raw[stride * r + 180 : stride * r + 300] for r in range(50, 94)))
    assert centers[-1] == centers[0] and len(set(centers[-1])) >= 6
    print("Heading", pose(a)[6], x, y, scale, foot, "face matched", flush=True)
