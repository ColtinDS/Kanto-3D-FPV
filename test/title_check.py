"""Sanity check the real startup, without the fixture handoff."""
from probe import *
run(235)
run(4,'A')
run(128)
run(4,'A')
run(195)
capture('startTitle')
a=snapshot()
assert a[E+0x3b174:E+0x3b184]==Path('build/core.bin').read_bytes()[:16]
assert not v(a,'wanted')
print('Original startup reached with camera installed and off.')
