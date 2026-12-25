"""Check the round pond, building profiles and functional back doors in mGBA.

Run tests.maps.exteriors fixture from a target directory, like tests.maps.details.
Only the start positions are supplied by the fixture. Movement uses the game.
"""

from tests.emulator.maps import capture, pos, run, scene, snapshot, verify
from tests.maps.details import TEXTURES, look, rendered


def fountain():
    # A separate wall for each edge tile used to duplicate the rim on two sides.
    seen = set()
    for d, (x, y) in enumerate(((8, 20), (13, 16), (18, 20), (13, 24))):
        s = look(3, 6, x, y, d, f"fountain-{d}")
        for i in range(12, 15):
            for j in range(18, 22):
                tile = rendered(s, i, j)
                if tile:
                    assert 0 < tile < 117, (d, i, j, hex(tile))
                    seen.add((i, j))
        if d in (0, 2):
            for _ in range(4):
                run(16, "UP")
                run(45)
            s = snapshot()
            assert pos(s) == (11 if d == 0 else 15, 20, 3, 6)
            assert verify(s, 1) == "on"
    assert len(seen) == 12, seen


def backs():
    # Northern approach square, front edge, and interior map.
    for area, x, y, front, dest in (
        (6, 30, 3, 11, (10, 7)),
        (3, 31, 7, 11, (7, 1)),
        (3, 10, 7, 11, (7, 0)),
        (7, 39, 27, 31, (11, 8)),
    ):
        key = f"north-{area}-{x}"
        s = look(3, area, x, y, 1, key)
        forms = scene(s) + TEXTURES + 199 * 256
        code = (rendered(s, x, y + 2) >> 8) & 63
        assert 32 <= code < 60, (key, code)
        assert s[forms + 64 + code] == front + 7
        assert s[forms + 176 + code] == x + 7
        run(17, "UP")
        run(140)
        s = snapshot()
        assert pos(s)[2:] == dest and verify(s, 1) == "on", (key, pos(s))
        capture(key + "-inside")


if __name__ == "__main__":
    fountain()
    backs()
    print("PASS 12 fountain tiles, four approaches, two collision stops and four rear entries")
