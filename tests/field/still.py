"""Spot animation and camera movement in the emitted frames, not just in RAM."""

import sys
from collections import Counter

from tests.emulator import run as video
from tests.emulator.probe import pose, snapshot, u16, v
from tests.emulator.run import capture, run

assert "fixture" in sys.argv
run(360)


def shot(label, n, keys=""):
    heads, bodies, endings, images, cams, ctrl = map(lambda _: Counter(), range(6))
    completed = []
    rawlist = []
    for i in range(n):
        run(1, keys)
        a = snapshot()
        assert v(a, "visible")
        p = pose(a)
        cams[p[:8]] += 1
        ctrl[(u16(a, 0x400), a[0x420:0x430].hex())] += 1
        if v(a, "complete"):
            completed.append(i)
        raw, w, h, stride = video.frame
        heads[raw[: 20 * stride]] += 1
        bodies[raw[20 * stride : 135 * stride]] += 1
        endings[raw[135 * stride :]] += 1
        if raw not in images and len(images) < 4:
            capture(label + str(len(images)))
        images[raw] += 1
        rawlist.append(raw)
    ref = images.most_common(1)[0][0]
    rows = [
        sum(
            1
            for r in rawlist
            if r[y * stride : y * stride + 480] != ref[y * stride : y * stride + 480]
        )
        for y in range(160)
    ]
    print(
        label,
        "frames",
        n,
        "complete",
        len(completed),
        "times",
        Counter(b - a for a, b in zip(completed, completed[1:])),
        "poses",
        len(cams),
        "unique frames",
        len(images),
        "top/mid/bottom",
        len(heads),
        len(bodies),
        len(endings),
        "reg",
        ctrl.most_common(2),
        "changed rows per band",
        [max(rows[i : i + 10]) for i in range(0, 160, 10)],
        flush=True,
    )
    if "baseline" not in sys.argv:
        assert len(cams) == 1 and not completed
        # The center of the frame may contain a walking NPC. The terrain
        # above and below is fixed in these five Pallet Town samples.
        assert len(heads) == 1 and len(endings) == 1, label
    if len(cams) <= 4:
        print(cams)


for k, name in [("R SEL", "fp")]:
    run(4, k)
    run(135)
    shot(name + "rest", 300)
    if name == "fp":
        run(4, "LEFT")
        run(44)
        shot(name + "side", 150)
        run(4, "RIGHT")
        run(44)
    run(38, "UP")
    run(80)
    shot(name + "stop", 240)
