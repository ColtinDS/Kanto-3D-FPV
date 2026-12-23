"""Combine the one-position scan with later checks without hiding initial failures."""

import csv
from collections import Counter
from pathlib import Path

d = Path.cwd()
files = sorted(d.glob("maps-*.tsv")) + [
    d / name for name in ["recheck.tsv", "dialogue.tsv", "later.tsv", "light.tsv"]
]
allrows = {}
for f in files:
    with f.open(encoding="utf8") as src:
        for row in csv.reader(src, delimiter="\t"):
            g, n, x, y, kind, fp, turn, exit = row
            key = int(g), int(n)
            series = allrows.setdefault(key, [])
            series.append((f.stem, int(x), int(y), kind, fp, turn, exit))
assert len(allrows) == 425
totals = Counter()
with open("map-checks.tsv", "w", encoding="utf8", newline="") as out:
    w = csv.writer(out, delimiter="\t", lineterminator="\n")
    w.writerow(
        "group map type initial_fp initial_turn initial_exit sample_x sample_y test first_person turned exit".split()
    )
    for key, rows in sorted(allrows.items()):
        test, x, y, kind, *result = next((r for r in rows if r[4:] == ("on", "on", "ok")), rows[-1])
        test = "initial" if test.startswith("maps-") else test
        w.writerow((*key, kind, *rows[0][4:], x, y, test, *result))
        totals[tuple([test] + result)] += 1
        if result != ["on", "on", "ok"]:
            print(key, result)
print(totals)
