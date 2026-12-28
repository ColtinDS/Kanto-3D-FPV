"""mGBA pier coverage. Run tests.maps.ferry fixture in a target directory."""
from tests.emulator.maps import capture, field, load, pos, run, scene, snapshot, verify
from tests.maps.details import TEXTURES, look, rendered


def canopy(group, map_id, x, y, direction, roof, name):
    s = look(group, map_id, x, y, direction, name)
    # The three panels stand together on one row, over a flat deck.
    panels = [rendered(s, x + dx, roof) for dx in (-1, 0, 1)]
    assert [v >> 8 for v in panels] == [0x85, 0x86, 0x87], (name, panels)
    assert len({v & 255 for v in panels}) == 1
    for row in (roof - 1, roof + 1):
        for dx in (-1, 0, 1):
            assert rendered(s, x + dx, row) >> 8 == 0
    # Read the native column data. Both outside panels must have a leg,
    # while the lower half of the middle one is open to the scenery.
    for j in range(3):
        p = scene(s) + TEXTURES + (135 + 4 * (2 + j)) * 256
        columns = [s[p + i * 64:p + i * 64 + 32] for i in range(16)]
        assert all(any(col[16:]) for col in columns)
        assert any(any(col[:8]) for col in columns) == (j != 1)


def crossing(g, n, x, y, direction, expected):
    key = f"pier-{g}-{x}"
    for fp in (False, True):
        if fp:
            look(g, n, x, y, direction, key + "-start")
        else:
            load(g, n, x, y)
            run(300)
        run(38, "UP" if fp or direction == 3 else "DOWN")
        run(220)
        s = snapshot()
        assert field(s) and pos(s) == expected, (key, fp, pos(s), expected)
        if fp:
            assert verify(s, 1) == "on"
            capture(key + "-arrival")


if __name__ == "__main__":
    canopy(3, 5, 23, 30, 1, 35, "ferry")
    canopy(3, 5, 36, 19, 1, 22, "east")
    canopy(3, 5, 36, 26, 3, 22, "east-reverse")
    canopy(1, 4, 32, 9, 3, 4, "anne")
    for x in (35, 37):
        look(3, 5, x, 21, 1, f"post-{x}")
    edge = look(3, 5, 24, 0, 3, "route6-border")
    for x in range(25, 29):
        assert rendered(edge, x, -7) >> 8 == 0
    for x in (22, 23, 24):
        # All three outbound lanes share one arrival. Only the middle
        # tile on the ship side is passable in the original game.
        crossing(3, 5, x, 33, 1, (32, 5, 1, 4))
        crossing(1, 4, x + 9, 6, 3, (23, 34, 3, 5) if x == 23 else (x + 9, 6, 1, 4))
    crossing(3, 5, 36, 20, 1, (36, 23, 3, 5))
    print("PASS Vermilion canopies, posts, connected grass and original pier collision in all three lanes")
