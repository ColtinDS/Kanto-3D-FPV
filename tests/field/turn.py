"""Check settling times and visible scanlines in the Cinnabar approach."""

from tests.emulator import run as video
from tests.emulator.maps import load, verify
from tests.emulator.probe import pos, pose, scene, snapshot, u16, v
from tests.emulator.run import capture, run

load(3, 8, 15, 17)
run(410)
run(4, "R SEL")
run(110)
assert verify(snapshot(), 1) == "on"
for turn in range(1, 5):
    run(4, "LEFT")
    target = ((1 - turn) & 3) << 14
    black = 0
    for i in range(1, 111):
        run(1)
        a = snapshot()
        assert verify(a, 1) == "on" and pos(a) == (15, 17, 3, 8)
        if not any(video.frame[0][:480]):
            black += 1
        if (
            pose(a)[6:] == (target, 120, 0)
            and u16(a, scene(a) + 57812) == 120
            and not v(a, "complete")
        ):
            print(
                "Turn",
                turn,
                "settled after",
                i,
                "frames after release. Black first rows",
                black,
                flush=True,
            )
            capture("settle10_" + str(turn))
            run(max(0, 55 - i))
            break
    else:
        raise AssertionError((turn, pose(a)))
