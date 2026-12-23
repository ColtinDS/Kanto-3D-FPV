"""Test free movement at four more locations once their forced intros are over."""

from tests.emulator.maps import check, maps

with open("later.tsv", "w", encoding="utf8") as f:
    for i, n, x, y, t in maps():
        if (i, n) in [(2, 22), (32, 0), (33, 0), (37, 0)]:
            outcome = check(i, n, x, y, t)
            print(i, n, x, y, t, *outcome, sep="\t", file=f, flush=True)
            print(i, n, outcome, flush=True)
