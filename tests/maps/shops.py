"""Local mGBA spot checks for the indoor geometry. Use disposable fixtures only."""
from tests.maps.details import load, run, snapshot, field, pose, verify, capture
from tests.maps.details import look, rendered, scene, TEXTURES
from tests.maps.interiors import intact
from tests.emulator.probe import pos


def check(g, n, x, y, direction, label):
    state = look(g, n, x, y, direction, label)
    intact(state)
    return state


def parcel():
    """Complete the mandatory Viridian parcel event before checking the till."""
    # The parcel event walks straight north. Starting one column west
    # of the entrance would leave the camera inside the register.
    load(5, 3, 4, 7)
    run(300)
    for _ in range(36):
        run(4, "A")
        run(48)
        if field(snapshot()):
            run(108)
            break
    run(49, "DOWN")
    run(70)
    run(14, "LEFT")
    run(60)
    assert pos(snapshot()) == (3, 6, 5, 3), pos(snapshot())
    run(4, "R SEL")
    run(100)
    for _ in range(((pose(snapshot())[6] >> 14) - 3) % 4):
        run(4, "LEFT")
        run(62)
    state = snapshot()
    assert verify(state, 1) == "on"
    intact(state)
    capture("checkout-5-3")
    return state


def cerulean():
    """Check the live display columns and fence contact after the camera turns."""
    s = check(7, 6, 5, 7, 2, "bike-shop")
    props = []
    for slot, count in [(3, 6), (4, 2), (5, 2)]:
        assert sum(rendered(s, x, y) >> 8 == slot for y in range(10) for x in range(12)) == count
        start = scene(s) + TEXTURES + (135 + 4 * slot) * 256
        columns = s[start:start + 1024]
        assert columns[63::64] == bytes([16]) * 16
        pixels = bytes(v for j, v in enumerate(columns) if j % 64 < 16)
        assert 0 in pixels and all(v == 0 or v >> 4 == 8 for v in pixels)
        assert 100 < sum(bool(v) for v in pixels) < 200
        props.append(pixels)
    assert len(set(props)) == 3
    s = check(3, 3, 40, 15, 3, "cerulean-fence")
    assert all(rendered(s, x, 10) >> 8 == 41 for x in range(38, 44))
    assert all(rendered(s, 41, y) >> 8 == 14 for y in range(11, 16))
    print("PASS Cerulean shop props, house and adjoining fence")


def rows():
    """Exercise the solid rows on cartridge graphics loaded by mGBA."""
    def prop(s, slot, height, palette):
        start = scene(s) + TEXTURES + (135 + 4 * slot) * 256
        art = s[start:start + 1024]
        assert art[63::64] == bytes([height]) * 16
        pixels = bytes(c for i, c in enumerate(art) if i % 64 < height)
        assert 0 in pixels and all(c == 0 or c >> 4 == palette for c in pixels)
        assert any(pixels[height - 1::height]) and any(pixels[1::height])
        return pixels

    s = check(1, 95, 41, 10, 3, "plant-rows")
    assert rendered(s, 41, 7) >> 8 == 11 and rendered(s, 41, 6) >> 8 == 6
    assert prop(s, 11, 16, 7).count(0) == 56
    assert prop(s, 6, 22, 8).count(0) == 76
    for n in range(1, 9):
        s = check(2, n, 6, 11, 0, f"tower-posts-{n}")
        assert all(rendered(s, 9, y) >> 8 == 8 for y in (10, 11, 12))
        pixels = prop(s, 8, 19, 12)
        assert 0xcf in pixels and not set(pixels).intersection((0xc9, 0xca, 0xcb))
    s = check(10, 14, 9, 9, 2, "game-corner")
    left, right = (prop(s, slot, 30, 8) for slot in (9, 10))
    assert left == b"".join(right[i:i + 30] for i in range(450, -1, -30))
    for y in range(6, 11):
        assert rendered(s, 5, y) >> 8 == 9 and rendered(s, 6, y) >> 8 == 10
    print("PASS Power Plant, all eight Trainer Tower courses and Game Corner rows")


def main():
    cerulean()
    rows()
    for g, n in [(5, 3), (6, 3), (7, 7), (8, 5), (9, 5), (11, 1), (12, 7), (14, 5),
                 (31, 2), (34, 3), (35, 7), (37, 4)]:
        s = parcel() if g == 5 else check(g, n, 3, 6, 3, f"checkout-{g}-{n}")
        assert rendered(s, 3, 4) >> 8 == 20, (g, n, "counter")
        assert rendered(s, 3, 2) >> 8 == 59, (g, n, "register")
        assert rendered(s, 3, 1) >> 8 == 31, (g, n, "register cap")
    for n, x, y, tx, ty in [(3, 5, 9, 5, 6), (4, 6, 7, 6, 5)]:
        s = check(9, n, x, y, 3, f"Vermilion-{n}")
        assert rendered(s, tx, ty) >> 8 == 20
    for n, x, y in [(4, 11, 4), (5, 3, 6)]:
        s = check(5, n, x, y, 3, f"cabinet-{n}")
        assert rendered(s, x, y - 3) == 0x1881
        assert rendered(s, x, y - 2) == 133
        addr = scene(s) + TEXTURES + 128 * 256
        base = s[addr + 128:addr + 256]
        assert len(set(base)) >= 4
        assert s[addr:addr+512] != s[addr+512:addr+1024]
    for label, g, n, x, y, d in [
        ("aisles", 9, 5, 3, 5, 0), ("display", 9, 5, 4, 6, 2),
        ("dept", 10, 1, 5, 9, 0), ("cerulean", 7, 1, 3, 7, 3),
        ("notes", 1, 48, 17, 17, 3), ("mansion", 1, 60, 26, 8, 3),
        ("cabin", 1, 24, 2, 6, 3), ("path-ns", 1, 31, 4, 32, 0),
        ("path-ew", 1, 34, 40, 3, 1)]:
        s = check(g, n, x, y, d, label)
        if label == "path-ns":
            assert rendered(s, 7, y) >> 8 == 60
        if label == "path-ew":
            assert rendered(s, x, 6) >> 8 == 60
    print("PASS all 12 Mart checkouts and 13 additional camera positions")


if __name__ == "__main__":
    main()
