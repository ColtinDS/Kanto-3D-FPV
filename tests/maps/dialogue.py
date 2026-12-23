"""Wait for scripted entries to release the field by using normal dialogue buttons."""

import target

from tests.emulator.maps import field, load, maps, verify
from tests.emulator.probe import IWRAM, pos, pose, snapshot, u32, v
from tests.emulator.run import capture, run

with open("dialogue.tsv", "w", encoding="utf8") as f:
    for i, n, x, y, t in maps():
        if (i, n) not in [
            (1, 79),
            (1, 80),
            (2, 22),
            (3, 15),
            (5, 3),
            (31, 1),
            (32, 0),
            (33, 0),
            (37, 0),
        ]:
            continue
        load(i, n, x, y)
        run(310)
        for j in range(90):
            a = snapshot()
            if field(a) and pos(a)[2:] == (i, n):
                break
            if u32(a, IWRAM + 0x30F4) == target.ROM_BattleMainCB2_THUMB:
                break
            run(4, "B" if j % 3 else "A")
            run(20)
        run(30)
        if field(snapshot()) and pos(snapshot())[2:] == (i, n):
            run(3, "R SEL")
            run(120)
            fp = verify(snapshot(), 1)
            initial_angle = pose(snapshot())[6] if fp == "on" else None
            run(4, "LEFT")
            run(80)
            turn = verify(snapshot(), 1)
            if turn == "on":
                capture("inspect_%d_%d" % (i, n))
                if initial_angle is None or (pose(snapshot())[6] - initial_angle) & 65535 != 49152:
                    turn = "inspect"
            run(3, "R SEL")
            run(25)
            a = snapshot()
            result = [
                fp,
                turn,
                "ok" if not v(a, "mode") and field(a) and not a[0x400] & 7 else "inspect",
            ]
        else:
            result = ["script"] * 3
        capture(f"dialog_{i}_{n}")
        print(i, n, x, y, t, *result, sep="\t", file=f, flush=True)
        print(i, n, result, flush=True)
