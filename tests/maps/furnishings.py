"""Check chairs, Safari plants, the Cinnabar roof and Poké Mart registers with a disposable postgame mGBA fixture."""
import target
from tests.emulator.probe import v
from tests.maps.details import (
    TEXTURES, at, capture, field, look, pos, rendered, run, scene, snapshot, verify
)


def art(s, slot, *pieces):
    # Read the cartridge's overlay quadrants directly, including flip bits.
    _, _, g, n = pos(s)
    layout = at(at(at(target.ROM_gMapGroups + 4*g) + 4*n))
    height = 16 * len(pieces)
    base = scene(s) + TEXTURES + (135 + 4*slot) * 256
    count = 0
    for i, (tx, ty) in enumerate(pieces):
        cell = at(at(layout+12) + 2*(ty*at(layout)+tx), "H") & 1023
        bank = at(layout+16 + 4*(cell >= 640))
        meta = at(bank+12) + 16*(cell % 640)
        for x in range(16):
            col = base + x*64
            assert s[col+63] == height
            for y in range(16):
                q = at(meta+8+2*(2*(y//8) + x//8), "H")
                u = (x & 7) ^ (7 if q & 1024 else 0)
                v = (y & 7) ^ (7 if q & 2048 else 0)
                pair = s[0x1000 + (q & 1023)*32 + v*4 + u//2]
                pixel = (pair >> (4*(u & 1))) & 15
                expected = ((q >> 12)*16 + pixel) if pixel else 0
                actual = s[col + height - 1 - 16*i - y]
                assert actual == expected, (g, n, slot, x, y, actual, expected)
                count += pixel != 0
    assert 0 < count < 16*height


def checks():
    for g, n in [(22, 1), (23, 1), (24, 1), (25, 2), (26, 1)]:
        s = look(g, n, 10, 4, 1, f"chair-{g}")
        assert rendered(s, 10, 6) >> 8 == 9
        art(s, 9, (10, 6))
        s = look(g, n, 6, 6, 0, f"seat-{g}")
        assert rendered(s, 7, 6) >> 8 == 10
        art(s, 10, (7, 6))
    s = look(11, 2, 5, 8, 2, "pots")
    for x in (0, 1):
        assert rendered(s, x, 9) >> 8 == 6
        assert rendered(s, x, 8) >> 8 == 0
        art(s, 6, (x, 8), (x, 9))
    for g, n, x, y in [(1, i, 3, 3) for i in range(67, 72)] + [(11, 0, 4, 4)]:
        s = look(g, n, x, y, 2, f"pots-{g}-{n}")
        assert rendered(s, 0, 2) >> 8 == 6, (g, n, hex(rendered(s, 0, 2)))
        art(s, 6, (0, 1), (0, 2))
    s = look(3, 40, 12, 49, 2, "strip")
    for x in range(5, 12):
        assert rendered(s, x, 49) >> 8 == 128
    run(24, "UP")
    run(110)
    s = snapshot()
    assert pos(s) == (10, 49, 3, 40) and verify(s, 1) == "on"
    capture("under-eaves")
    look(3, 40, 12, 49, 1, "boundary")
    run(24, "UP")
    run(110)
    s = snapshot()
    assert pos(s) == (12, 0, 3, 8) and verify(s, 1) == "on"
    capture("cinnabar")
    look(3, 8, 12, 0, 3, "return")
    run(24, "UP")
    run(100)
    assert pos(snapshot()) == (12, 49, 3, 40)
    for i in range(4):
        run(4, "LEFT")
        run(70)
        s = snapshot()
        assert verify(s, 1) == "on"
        assert all(rendered(s, x, 49) >> 8 == 128 for x in range(5, 12))
        capture(f"return-turn-{i}")
    for i in (0, 1):
        run(4, "R SEL")
        run(120)
        s = snapshot()
        assert pos(s) == (12, 49, 3, 40)
        assert verify(s, 1) == ("on" if i else "fallback") and bool(v(s, "visible")) == bool(i)
        capture(f"return-toggle-{i}")
    look(3, 8, 8, 6, 3, "mansion-door")
    for x, y, direction in [(4, 5, 3), (5, 2, 2)]:
        s = look(11, 1, x, y, direction, f"mart-{x}-{y}")
        tile = rendered(s, 3, 2)
        assert tile >> 8 == 59 and rendered(s, 3, 1) >> 8 == 31
        base = scene(s) + TEXTURES
        foot = base + 256*((tile & 255)-1) + 192
        trim = base + 256*134 + 192
        assert s[foot:foot+64] == s[trim:trim+64]
    look(11, 1, 4, 3, 2, "clerk")
    for label in ("clerk-dialogue", "shop-menu", "shop-prices"):
        run(4, "A")
        run(110)
        assert not field(snapshot())
        capture(label)
    for _ in range(9):
        run(5, "B")
        run(140)
        if verify(snapshot(), 1) == "on":
            break
    run(130)
    s = snapshot()
    assert verify(s, 1) == "on" and pos(s) == (4, 3, 11, 1)
    capture("shop-resumed")
    print("PASS two seat directions, Safari rooms, coastal sand, crossing and checkout")


if __name__ == "__main__":
    checks()
