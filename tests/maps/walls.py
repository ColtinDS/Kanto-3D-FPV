"""Check all nine rooms and walk through a warp and the exit in mGBA.

Run from a target directory with python -m tests.maps.walls fixture postgame.
Directions are east, south, west and north in camera order.
"""
from tests.maps.details import capture, field, look, pos, pose, rendered, run, snapshot, verify

# Avoid the trainers' sight lines in the test fixture.
ROOMS = (
    ("leftup", 4, 6), ("north", 14, 6), ("rightup", 24, 6),
    ("mw", 4, 14), ("middle", 14, 13), ("rightmid", 24, 14),
    ("sw", 2, 21), ("entry", 14, 21), ("se", 24, 22),
)


def check():
    for name, x, y in ROOMS:
        s = look(14, 3, x, y, 0, name + "-0")
        for d in range(4):
            if d:
                run(4, "RIGHT")
                run(68)
                s = snapshot()
                capture(name + "-" + str(d))
            assert field(s) and verify(s, 1) == "on"
            assert pos(s) == (x, y, 14, 3) and pose(s)[6] == d << 14
            # The entrance statues obscure the line of sight at y=20.
            if d in (0, 2):
                wall_x = (x // 10) * 10 + (9 if d == 0 else -1)
                cell = rendered(s, wall_x, y)
                assert cell == 0x3cd1, (name, d, wall_x, hex(cell))

    # Approach the east teleporter, then enter Saffron City via the blue mat.
    # These are independent spawns so the second check does not depend on
    # a route through the puzzle.
    for name, x, y, d, steps, dest in (
        ("warp-pad", 17, 20, 0, 19, (28, 23, 14, 3)),
        ("door", 14, 22, 1, 40, (46, 13, 3, 10)),
    ):
        s = look(14, 3, x, y, d, name)
        if name == "door":
            assert rendered(s, 14, 24) == 0x3cd4
        run(steps, "UP")
        run(380)
        s = snapshot()
        assert field(s) and pos(s) == dest and verify(s, 1) == "on", (name, pos(s))
        capture(name + "-arrival")
    print("PASS Saffron Gym, 36 views, teleporter and city exit")


if __name__ == "__main__":
    check()
