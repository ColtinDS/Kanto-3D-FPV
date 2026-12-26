"""Exercise both escalator directions with the actual game in mGBA.

Run in a built target directory with tests.maps.interiors fixture postgame.
Only disposable in-memory test saves are used.
"""

from pathlib import Path
import struct

import target
from tests.maps.details import (
    EWRAM, at, capture, data, look, maps, pos, rendered, run, snapshot, verify,
)


def intact(s):
    for name, address in (("site-a", 0x3F190), ("site-b", 0x3F468), ("tables", 0x3F76C)):
        expected = Path(name + ".bin").read_bytes()
        assert s[EWRAM + address : EWRAM + address + len(expected)] == expected, name


def escalators():
    places = {}
    for g, n, *_ in maps():
        hdr = at(at(target.ROM_gMapGroups + g * 4) + n * 4)
        layout = at(hdr)
        w, h, _, raw, primary, secondary = struct.unpack_from("<6I", data, layout & 0xFFFFFF)
        if primary != target.ROM_gTileset_Building or secondary != primary + 48:
            continue
        cells = struct.unpack_from(f"<{w*h}H", data, raw & 0xFFFFFF)
        for k, tile in enumerate(cells):
            if (tile & 1023) in (0x2D9, 0x2E4):
                places[g, n] = (k // w, (tile & 1023) == 0x2D9)
    assert len(places) == 38 and sum(up for _, up in places.values()) == 19
    return places


def walk():
    places = escalators()
    failures = []
    for (g, n), (y, up) in places.items():
        dest = (g, n + (1 if up else -1))
        label = f"center-{g}-{n}"
        try:
            s = look(g, n, 3, y, 2, label)
            intact(s)
            assert rendered(s, 0, y) == (0x3D78 if up else 128), label
            assert rendered(s, 1, y) == 127
            run(34, "UP")
            run(248)
            s = snapshot()
            intact(s)
            capture(label + "-arrival")
            assert pos(s) == (2, places[dest][0], *dest), (label, pos(s), dest)
            assert verify(s, 1) == "on", (label, verify(s, 1))
            print("PASS", label, pos(s), flush=True)
        except Exception as exc:
            print("CHECK", label, repr(exc), flush=True)
            failures.append(label)
    assert not failures, failures


if __name__ == "__main__":
    walk()
