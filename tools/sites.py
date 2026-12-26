"""Encode the exterior list without repeating an area or a shared wall profile."""
import re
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
    shapes = {}
    areas, entries = [], []
    for area, sites in groupby(sorted(rows, key=lambda row: row[0]), key=lambda row: row[0]):
        first = len(entries)
        for _, x, y, w, h, bay, pixel, rear in sites:
            assert 0 < w < 16 and 0 <= rear <= w and 0 <= bay < w and 0 <= pixel < 16
            shape = (w | rear << 4, h, bay | pixel << 4)
            entries.append((x + 7, y + 7, shapes.setdefault(shape, len(shapes))))
        areas.append((area, len(entries) - first))

    def table(name, records, bank):
        values = ", ".join(str(v) for row in records for v in bytes(row))
        return f'static const u8 {name}[] __attribute__((section(".sites_{bank}"))) = {{{values}}};'

    text = [table("areas", areas, "a"), table("shapes", shapes, "a"), table("sites", entries, "b")]
    (output / "sites.h").write_text("\n".join(text) + "\n", encoding="ascii")
