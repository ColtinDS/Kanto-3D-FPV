import ctypes as c
import re
import struct
from pathlib import Path

from tests.emulator.run import dll

dll.retro_serialize_size.restype = c.c_size_t
n = dll.retro_serialize_size()
buf2 = c.create_string_buffer(n)


def snapshot():
    assert dll.retro_serialize(buf2, n)
    return buf2.raw


def restore(x):
    assert dll.retro_unserialize(x, n)


def u8(x, a):
    return x[a]


def u16(x, a):
    return struct.unpack_from("<H", x, a)[0]


def u32(x, a):
    return struct.unpack_from("<I", x, a)[0]


sym = {
    m[2]: int(m[1], 16) - 0x02000000 + 0x21000
    for m in re.finditer(
        r"(?m)^ +([\da-f]+)\s+\w+\s+\w+\s+\d+\s+(\w+)$", Path("engine.map").read_text()
    )
}
IWRAM = 0x19000
EWRAM = 0x21000


def v(x, k):
    # FP is the only camera. A non-null scene means it is allocated.
    return int(bool(u32(x, sym["sc"]))) if k == "mode" else x[sym[k]]


def ptr(a):
    return a - 0x2000000 + EWRAM


def pos(x):
    return struct.unpack_from("<hhBB", x, ptr(u32(x, IWRAM + 0x5008)))


def scene(x):
    return ptr(u32(x, sym["sc"]))


def shot(x):
    return ptr(u32(x, sym["SHOT"]))


def pose(x):
    s = scene(x)
    return struct.unpack_from("<iiiiiiIHH", x, s + 57772) if s > 0 else [-1] * 9
