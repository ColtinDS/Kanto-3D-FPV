"""Try other valid positions in maps with automatic scripts or trainer vision."""

import struct
from pathlib import Path

import target

from tests.emulator.maps import at, check
from tests.emulator.run import data, run


def retry():
    reports = sorted(Path.cwd().glob("maps-*.tsv"))
    with open("recheck.tsv", "w") as out:
        for report in reports:
            for line in report.read_text().splitlines():
                parts = line.split()
                if parts[5:] == ["on", "on", "ok"]:
                    continue
                i, n, x, y, kind = map(int, parts[:5])
                layout = at(at(at(target.ROM_gMapGroups + 4 * i) + 4 * n))
                w, h, _, grid = struct.unpack_from("<IIII", data, layout & 0xFFFFFF)
                cells = struct.unpack_from("<%dH" % (w * h), data, grid & 0xFFFFFF)
                points = [
                    (k % w, k // w)
                    for k, b in enumerate(cells)
                    if not b & 0xC00 and b >> 12 != 1 and k // w > 1
                ]
                for j in [0, -1, len(points) // 3]:
                    if not points:
                        break
                    x, y = points[j]
                    result = check(i, n, x, y, kind)
                    print(i, n, x, y, kind, *result, sep="\t", file=out, flush=True)
                    if result == ["on", "on", "ok"]:
                        break
                    run(90, "", f"map{i}_{n}")
                print(i, n, result, flush=True)


if __name__ == "__main__":
    retry()
