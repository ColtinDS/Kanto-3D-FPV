"""Cave regressions on temporary mGBA fixtures. Use 'fixture lit' for
Rock Tunnel and 'fixture postgame' for the exterior and other cave checks.
Coordinates are unpadded game coordinates. Rungs are on the wall behind
the warp. Descending ladders must stay on the ground.
"""
import sys

from tests.maps.details import look, rendered

ROCK = (
    ("north-ladder", 81, 17, 5, 3, 17, 2, -1),
    ("south-opening", 81, 18, 34, 1, 18, 37, 1),
    ("lower-ladder", 82, 33, 6, 3, 33, 3, -1),
    ("down-ladder", 81, 45, 5, 3, 45, 2, 0),
)
# group, map, spawn x and y, live doorway x and y
OUTSIDE = (
    ("north-route10", 3, 28, 8, 20, 8, 19),
    ("south-route10", 3, 28, 8, 61, 8, 57),
    ("ember", 1, 97, 14, 28, 14, 24),
    ("kindle", 3, 45, 15, 61, 15, 58),
    ("altering", 3, 58, 7, 25, 7, 21),
)
INSIDE = (
    ("diglett", 1, 36, 4, 5, 4, 6),
    ("dunsparce", 2, 34, 3, 3, 3, 4),
    ("tanoby-key", 2, 35, 7, 12, 7, 13),
    ("navel", 2, 36, 8, 20, 8, 23),
)


def floor(s, x, y):
    assert 0 < rendered(s, x, y) <= 116, (x, y, hex(rendered(s, x, y)))


def check():
    if "lit" in sys.argv:
        for name, n, x, y, direction, tx, ty, dy in ROCK:
            s = look(1, n, x, y, direction, name)
            floor(s, tx, ty)
            if dy:
                face = 0x3CD3 if dy < 0 else 0x3CD5
                assert rendered(s, tx, ty + dy) == face, name
                if n == 82:
                    # The B1F ladder stands in an open aisle.
                    floor(s, tx - 1, ty + dy)
                    floor(s, tx + 1, ty + dy)
                else:
                    assert rendered(s, tx - 1, ty + dy) == 0x3CD1, name
        print("PASS Rock Tunnel walls, both exits and ladder directions")
        return
    for name, g, n, x, y, tx, ty in OUTSIDE:
        s = look(g, n, x, y, 3, name)
        floor(s, tx, ty)
        assert rendered(s, tx, ty - 1) == 0x1E7E, name
    for name, g, n, x, y, tx, ty in INSIDE:
        s = look(g, n, x, y, 1, name)
        floor(s, tx, ty)
        assert rendered(s, tx, ty + 1) == 0x3CD5, name
    s = look(1, 98, 11, 4, 3, "ember-ascent")
    floor(s, 11, 1)
    assert rendered(s, 11, 0) == 0x3CD5
    print("PASS Kanto and Sevii cave mouths and interior exits")


if __name__ == "__main__":
    check()
