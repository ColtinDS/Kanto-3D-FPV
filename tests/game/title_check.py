"""Sanity check the real startup, without the fixture handoff."""

from pathlib import Path

from tests.emulator.probe import EWRAM, snapshot, v
from tests.emulator.run import capture, run

run(235)
run(4, "A")
run(128)
run(4, "A")
run(195)
capture("startTitle")
a = snapshot()
assert a[EWRAM + 0x3B174 : EWRAM + 0x3B184] == Path("core.bin").read_bytes()[:16]
assert not v(a, "wanted")
print("Original startup reached with camera installed and off.")
