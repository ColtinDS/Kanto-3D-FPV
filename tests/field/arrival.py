"""Exercise retail Fly through the party menu and check 2F tables in mGBA.

Run from a target directory as python -m tests.field.arrival fixture fly.
Use the same emulator setup as tests.maps.gates, with the Fly test party.
"""

import target

from tests.emulator.maps import (
    IWRAM,
    capture,
    field,
    load,
    pos,
    pose,
    run,
    snapshot,
    u32,
    v,
    verify,
)
from tests.maps.details import look, rendered


def tap(button, delay=35):
    run(3, button)
    run(delay)


def select_fly(source, direction):
    load(*source)
    run(305)
    if direction is not None:
        tap("R SEL", 95)
        for _ in range(((pose(snapshot())[6] >> 14) - direction) % 4):
            tap("LEFT", 60)
        assert pose(snapshot())[6] == direction << 14
    tap("START")
    tap("DOWN", 18)
    tap("A", 106)  # Party
    tap("A", 45)
    tap("DOWN", 20)
    tap("A", 124)  # Fly


def flight(label, source, heading, moves, destination):
    select_fly(source, heading)
    for button in moves:
        tap(button, 26)
    run(3, "A")
    callback = False
    first = None
    for frame in range(580):
        run(1)
        s = snapshot()
        if (
            u32(s, IWRAM + (target.RAM_gFieldCallback & 0x7FFF))
            == target.ROM_FieldCallback_FlyIntoMap_THUMB
        ):
            callback = True
        if callback and v(s, "visible"):
            assert heading is not None, "Fly enabled FPV"
            assert pose(s)[6] == 16384, (label, frame, pose(s)[6])
            if first is None:
                first = frame
    assert callback, label
    assert pos(s)[2:] == destination and field(s), (label, pos(s))
    if heading is not None:
        assert first is not None and verify(s, 1) == "on", label
        assert pose(s)[6] == 16384, label
    else:
        assert not v(s, "wanted") and not v(s, "visible"), label
    capture(label)
    print("PASS", label, pos(s), "first FPV frame", first, flush=True)


def check():
    route = (3, 19, 12, 6)
    flight("viridian", route, 3, ["UP"], (3, 1))
    flight("pewter", route, 0, ["UP"] * 5, (3, 2))
    flight("pallet", route, 2, ["DOWN"] * 2, (3, 0))
    flight("same-city", (3, 1, 26, 27), 2, [], (3, 1))
    flight("overhead", route, None, ["UP"], (3, 1))

    select_fly(route, 0)
    for _ in range(3):
        tap("B", 115)
    s = snapshot()
    assert pos(s) == (12, 6, 3, 19) and verify(s, 1) == "on" and pose(s)[6] == 0
    print("PASS cancelling Fly kept the eastward heading", flush=True)

    for g, n, road in [(22, 1, 11), (23, 1, 12), (24, 1, 15), (25, 2, 16), (26, 1, 18)]:
        name = f"lookout-{road}"
        # Aim straight at each table. From the aisle the outer corners
        # fall outside the field of view and do not enter the render cache.
        for start, columns in [(4, (3, 4)), (8, (8, 9))]:
            s = look(g, n, start, 2, 1, f"{name}-{start}")
            for x in columns:
                for y in (5, 6):
                    tile = rendered(s, x, y)
                    assert tile >> 8 == 18, (name, x, y, hex(tile))
        print("PASS", name, flush=True)

    # The single-story Route 2 halls reuse the tiles. Preserve their height.
    for n in (0, 2, 3):
        for y in (4, 7):
            s = look(15, n, 8, y, 0, f"route2-{n}-{y}")
            assert rendered(s, 11, y) >> 8 == 15
        print("PASS Route 2 hall", n, flush=True)


if __name__ == "__main__":
    check()
