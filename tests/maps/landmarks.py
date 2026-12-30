"""Inspect actual FPV grid cells on a disposable mGBA postgame fixture.

From a compiled target run python -m tests.maps.landmarks fixture postgame.
The generated screenshots are local test artifacts only.
"""
from pathlib import Path

from tests.emulator.probe import EWRAM, scene
from tests.maps.details import TEXTURES, look, rendered

# Valid sample positions in the postgame fixture. Facing east, south,
# west and north is numbered 0, 1, 2 and 3 respectively.
GYMS = (
    (5, 1, 17, 22), (6, 2, 6, 14), (7, 5, 8, 18), (9, 6, 5, 19),
    (10, 16, 6, 18), (11, 3, 7, 21), (12, 0, 25, 23), (14, 3, 14, 23),
)
# A profile is the six-bit renderer tag, not a collision or a height in pixels.
SAMPLES = (
    ("maze", 11, 3, 7, 18, 3, [(7, 16, 0)]),
    ("bins", 9, 6, 5, 16, 3, [(5, 14, 1)]),
    ("nugget", 3, 43, 11, 24, 2, [(9, 24, 18)]),
    # One cutout lamp at the center, with a normal fence on each side.
    ("cycle", 3, 35, 12, 80, 0, [(22, 81, 14), (22, 82, 11), (22, 83, 14)]),
    ("pens", 3, 7, 19, 9, 2, [(17, 10, 18)]),
    ("bond", 3, 48, 55, 10, 0, [(57, 11, 30)]),
    ("ship", 1, 7, 7, 4, 2, [(0, 4, 60)]),
    ("deck", 1, 9, 14, 8, 0, [(16, 8, 60), (16, 9, 60)]),
    ("terminal", 31, 6, 8, 5, 3, [(8, 2, 60)]),
    ("harbor", 31, 6, 7, 4, 1, [(7, 6, 18), (8, 7, 0)]),
    ("machine", 32, 0, 14, 8, 3, [(14, 5, 27)]),
    ("moon", 1, 1, 18, 33, 1, [(18, 38, 60)]),
    ("lost-n", 2, 14, 5, 5, 3, [(5, 1, 0), (5, 0, 60)]),
    ("lost-s", 2, 14, 5, 5, 1, [(5, 8, 0), (5, 9, 60)]),
    ("lost-w", 2, 14, 5, 5, 2, [(2, 5, 0), (1, 5, 60)]),
    ("lost-e", 2, 26, 5, 5, 0, [(8, 5, 0), (9, 5, 60)]),
    ("tanoby", 2, 27, 11, 13, 1, [(11, 16, 60)]),
    ("icefall-low", 1, 110, 17, 28, 3, [(17, 20, 31)]),
    ("icefall-high", 1, 110, 17, 13, 1, [(17, 20, 0)]),
)

def check():
    banks = {
        EWRAM + offset: Path(name + ".bin").read_bytes()
        for name, offset in [("core", 0x3b174), ("site-a", 0x3f190),
                             ("site-b", 0x3f468), ("tables", 0x3f76c)]
    }
    gyms = [
        (f"gym-{g}", g, n, x, y - 2, 1, [(x, y, 0), (x, y + 1, 60)])
        for g, n, x, y in GYMS
    ]
    for name, g, n, x, y, direction, checks in [*gyms, *SAMPLES]:
        s = look(g, n, x, y, direction, name)
        for offset, expected in banks.items():
            assert s[offset:offset + len(expected)] == expected, (name, hex(offset))
        if name == "cycle":
            # Slot 8 is shared with shrubs outside Cycling Road. Reject a
            # shrub, lawn-colored rectangle or an empty slot at this site.
            start = scene(s) + TEXTURES + (135 + 8 * 4) * 256
            pixels = s[start:start + 16 * 64]
            assert max(pixels[63::64]) == 32
            assert 0xbd in pixels and 0xbf not in pixels
        for col, row, profile in checks:
            cell = rendered(s, col, row)
            assert cell and (cell >> 8) & 63 == profile, (name, col, row, hex(cell))
            if profile == 60:
                expected = 213 if name.startswith(("moon", "lost-")) else 212
                assert (cell & 255) == expected, (name, "door", hex(cell))
    print("PASS", len(gyms), "Gym exits and", len(SAMPLES), "landmark views")


if __name__ == "__main__":
    check()
