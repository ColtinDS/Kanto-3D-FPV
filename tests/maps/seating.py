"""Check indoor furniture, the three rear exits and Pewter Museum.

Run with a temporary postgame fixture from the target's build directory.
"""
import target
from tests.maps.details import (
    at,
    TEXTURES, capture, field, look, pos, pose, rendered, run, scene, snapshot, verify,
)


def check_position(location, direction):
    s = snapshot()
    assert field(s) and verify(s, 1) == "on"
    assert pos(s) == location, (pos(s), location)
    assert pose(s)[6] == direction << 14, (pose(s)[6], direction)


def walk(location, direction):
    run(18, "UP")
    run(143)
    check_position(location, direction)


def check_heights(s):
    # Compare all sixteen columns of the live profiles. Service counters
    # (18) and tables (20) must keep their heights in rooms with cushions.
    forms = scene(s) + TEXTURES + 199 * 256
    for profile, height in ((18, 8), (20, 8), (23, 5), (45, 4)):
        begin = forms + 16 * profile
        assert s[begin:begin + 16] == bytes([height]) * 16, profile


def museum():
    s = look(3, 2, 17, 10, 3, "museum-arch")
    # Rows 6 and 7 hold the upright base and the walkable step tile.
    for x in (16, 17, 18):
        assert rendered(s, x, 6) >> 8 == 64 + 44
        assert 0 < rendered(s, x, 7) < 256
    forms = scene(s) + TEXTURES + 199 * 256
    assert s[forms + 44*16:forms + 45*16] == bytes([110]) * 16
    assert s[forms + 29*16:forms + 30*16] == bytes([87]) * 16
    for x in (15, 19):
        look(3, 2, x, 10, 3, f"museum-side-{x}")
    look(3, 2, 17, 8, 3, "museum-steps")
    for location in ((17, 7, 3, 2), (14, 9, 6, 0)):
        run(12, "UP")
        run(143)
        check_position(location, 3)
    for _ in range(2):
        run(4, "LEFT")
        run(75)
    for y in (7, 8, 9):
        run(12, "UP")
        run(143)
        check_position((17, y, 3, 2), 1)
    print("PASS museum arch, steps and main entrance round trip")


def original(s, col, row):
    # Decode both layers directly from the burgled house map and VRAM.
    # Rendered cache IDs are deliberately not used to obtain the source.
    layout = at(at(at(target.ROM_gMapGroups + 4 * 7) + 4))
    tiles = at(at(layout + 20) + 12)
    tile = at(at(layout + 12) + 2 * (row * at(layout) + col), "H") & 1023
    assert 640 <= tile < 1024
    art = bytearray()
    for y in range(16):
        for x in range(16):
            quad = (x // 8) + 2 * (y // 8)
            for layer in (4, 0):
                entry = at(tiles + (tile - 640) * 16 + 2 * (quad + layer), "H")
                px = (x & 7) ^ (7 if entry & 1024 else 0)
                py = (y & 7) ^ (7 if entry & 2048 else 0)
                pair = s[0x1000 + (entry & 1023) * 32 + 4 * py + px // 2]
                color = (pair >> (4 * (px & 1))) & 15
                if color or not layer:
                    art.append((entry >> 12) * 16 + color)
                    break
    return art


def check_fallen_art(s, col, row):
    code = rendered(s, col, row)
    assert code >> 8 == 192 and 1 <= (code & 255) <= 116, (col, row, hex(code))
    start = scene(s) + TEXTURES + ((code & 255) - 1) * 256
    expected = original(s, col, row)
    assert {c >> 4 for c in expected} == {0, 3 if col < 8 else 5}
    assert s[start:start + 256] == expected, (col, row)


def check_drawers(s):
    assert rendered(s, 7, 1) == 0x1881
    assert 0 < rendered(s, 7, 2) < 256
    start = scene(s) + TEXTURES + 128 * 256
    face = s[start + 256:start + 512] + s[start:start + 256]
    source = b"".join(original(s, 7, y) for y in range(3))
    assert face == source[10 * 16:42 * 16]
    assert any(c < 16 for c in face[-16:])  # Bottom drawer reaches the floor.


def checks():
    museum()
    for g, n, x, outside in (
        (7, 0, 3, (10, 8, 3, 3)),
        (7, 1, 4, (31, 8, 3, 3)),
        (11, 8, 3, (39, 28, 3, 7)),
    ):
        label = f"rear-{g}-{n}"
        s = look(g, n, x, 2, 3, label)
        # The two art bands occupy the wall plane. The game still owns
        # the warp. Validate the daylight, path and original broken sill.
        lintel, sill = (rendered(s, x, row) for row in (0, 1))
        assert lintel >> 8 == sill >> 8 == 31
        assert 0 < (lintel & 255) <= 116 and 0 < (sill & 255) <= 116
        start = scene(s) + TEXTURES + ((sill & 255) - 1) * 256
        pixels = s[start:start + 256]
        assert {9, 11, 12, 7} <= set(pixels)
        assert (0x42 in pixels) == (n == 1)
        assert (0x12 in pixels) == (n != 1)
        walk(outside, 3)
        capture(label + "-outside")
        for _ in range(2):
            run(4, "LEFT")
            run(62)
        check_position(outside, 1)
        capture(label + "-return")
        walk((x, 2, g, n), 1)
        capture(label + "-inside")

    s = look(7, 1, 8, 6, 3, "bookcase")
    for x in (8, 9):
        assert rendered(s, x, 2) >> 8 == 25
        for y in (0, 1):
            assert rendered(s, x, y) >> 8 == 31
    check_drawers(s)
    check_drawers(look(7, 1, 7, 5, 3, "shelf-front"))
    look(7, 1, 6, 2, 0, "drawer-approach")
    walk((7, 2, 7, 1), 0)
    walk((7, 2, 7, 1), 0)  # The shelf beyond is still solid.
    for x in (2, 5):
        check_fallen_art(look(7, 1, x, 2, 1, f"chairs-north-{x}"), x, 4)
        check_fallen_art(look(7, 1, x, 7, 3, f"chairs-south-{x}"), x, 5)
    for x in (8, 9):
        s = look(7, 1, x, 4, 1, f"fallen-plant-{x}")
        for y in (6, 7):
            check_fallen_art(s, x, y)
    s = look(7, 1, 6, 7, 0, "plant-side")
    for col in (8, 9):
        check_fallen_art(s, col, 7)
    print("PASS four tipped chairs, full width plant and flush drawer against live tile art")
    s = look(7, 4, 7, 5, 1, "cushions")
    check_heights(s)
    assert all(rendered(s, x, 7) >> 8 == 45 for x in (5, 6, 7, 9))
    assert 0 < rendered(s, 8, 7) < 256
    look(7, 4, 4, 7, 0, "along-row")
    for x in (6, 8, 10):
        walk((x, 7, 7, 4), 0)
    s = look(7, 4, 10, 6, 0, "blue-sofa")
    assert all(rendered(s, 14, y) >> 8 == 23 for y in (5, 6))
    look(7, 4, 12, 6, 0, "sofa-close")
    walk((14, 6, 7, 4), 0)
    run(4, "R SEL")
    run(125)
    s = snapshot()
    assert verify(s, 1) == "fallback" and pos(s) == (14, 6, 7, 4)
    run(4, "R SEL")
    run(130)
    check_position((14, 6, 7, 4), 0)
    print("PASS rear exits both ways, drawer clearance, sofa and cushions, FPV toggle")


if __name__ == "__main__":
    checks()
