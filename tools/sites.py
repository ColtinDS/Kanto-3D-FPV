"""Encode the exterior list without repeating an area or a shared wall profile."""
import re
from collections import Counter
from itertools import groupby

from .targets import ROOT


def pack_sites(output):
    lines = (ROOT / "engine/buildings.h").read_text(encoding="utf8").splitlines()
    rows = []
    for line in lines:
        if line.strip().startswith("SITE("):
            args = re.fullmatch(r"\s*SITE\(([-0-9, ]+)\),?\s*", line)
            if not args:
                raise ValueError(line)
            rows.append(tuple(map(int, args.group(1).split(","))))
    # Two bytes hold the common wall profiles and two six-bit coordinates.
    # Headers 12..15 carry both seventh coordinate bits and an explicit
    # profile byte. Keep the original order within each area.
    common = Counter(row[3:] for row in rows if row[1] + 7 < 64 and row[2] + 7 < 64)
    shapes = {(w | rear << 4, h, bay | pixel << 4): k
              for k, ((w, h, bay, pixel, rear), _) in enumerate(common.most_common(12))}
    areas, entries = [], bytearray()
    for area, sites in groupby(sorted(rows, key=lambda row: row[0]), key=lambda row: row[0]):
        first = len(entries)
        for _, x, y, w, h, bay, pixel, rear in sites:
            assert 0 < w < 16 and 0 <= rear <= w and 0 <= bay < w and 0 <= pixel < 16
            shape = (w | rear << 4, h, bay | pixel << 4)
            index = shapes.setdefault(shape, len(shapes))
            x, y = x + 7, y + 7
            assert 0 <= x < 128 and 0 <= y < 128
            if index < 12 and x < 64 and y < 64:
                entries.extend((x | (index & 3) << 6, y | (index >> 2) << 6))
            else:
                entries.extend((x | (y & 64) << 1, (y & 63) | 192, index))
        areas.append((area, len(entries) - first))

    # Re-read the new stream, verifying every field against the source.
    decoded, offset = [], 0
    profiles = list(shapes)
    for area, size in areas:
        end = offset + size
        while offset < end:
            x, y = entries[offset:offset + 2]
            offset += 2
            if y >= 192:
                index = entries[offset]
                offset += 1
                x, y = x & 127, (y & 63) | ((x >> 1) & 64)
            else:
                index = (x >> 6) + ((y >> 6) << 2)
                x, y = x & 63, y & 63
            w, h, bay = profiles[index]
            decoded.append((area, x - 7, y - 7, w & 15, h, bay & 15, bay >> 4, w >> 4))
        assert offset == end
    assert decoded == sorted(rows, key=lambda row: row[0])

    def table(name, records, bank):
        values = ", ".join(str(v) for row in records for v in bytes(row))
        return f'static const u8 {name}[] __attribute__((section(".sites_{bank}"))) = {{{values}}};'

    text = [table("areas", areas, "a"), table("shapes", shapes, "a"), table("sites", [entries], "b")]
    (output / "sites.h").write_text("\n".join(text) + "\n", encoding="ascii")
