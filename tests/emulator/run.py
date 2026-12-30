"""Run an in-memory test on a personal FireRed or LeafGreen image in mGBA libretro.
No patched ROM, saves, or game assets are written to the distribution."""

import ctypes as c
import hashlib
import os
import struct
import sys
from pathlib import Path

import target
from PIL import Image

base = Path.cwd()


def init():
    from elftools.elf.elffile import ELFFile

    with open("test.elf", "rb") as f:
        boot = ELFFile(f).get_section_by_name(".text").data()
    data = bytearray(Path(os.environ["FRLG_ROM"]).read_bytes())
    assert hashlib.sha1(data).hexdigest() == target.ROM_SHA1
    if "stock" in sys.argv:
        assert "fixture" not in sys.argv
        return data
    data[:4] = struct.pack("<I", 0xEA000000 | ((0xF60000 - 8) // 4))
    data[0xF60000 : 0xF60000 + len(boot)] = boot
    tape = (base / "ok.bin").read_bytes()
    tape = bytearray(tape)
    struct.pack_into("<I", data, 0xEFFFFC, 110000 if "low" in sys.argv else 40000)
    positions = {
        "ledge": (3, 19, 5, 9),
        "red": (3, 0, 8, 9),
        "house": (4, 0, 4, 6),
        "pallet": (3, 0, 7, 12),
        "cave": (1, 1, 8, 34),
        "route": (3, 19, 13, 8),
    }
    position = next((positions[x] for x in sys.argv[1:] if x in positions), positions["route"])
    struct.pack_into("<4B", data, 0xEFFFE0, *position)

    def entries(msg):
        return [
            i + 8 for i in range(0, len(tape), 1032) if struct.unpack_from("<I", tape, i)[0] == msg
        ]

    wrong = next((a[6:] for a in sys.argv if a.startswith("wrong-")), None)
    if wrong:
        # Keep the correct client, header and menu state. Only exchange
        # the receiver with that of a different supported revision.
        assert wrong in ("BPGE0", "BPGE1", "BPRE0", "BPRE1") and wrong != base.name
        other = (base.parent / wrong / "ok.bin").read_bytes()
        j = next(
            j for j in range(0, len(other), 1032) if struct.unpack_from("<I", other, j)[0] == 25
        )
        pos = entries(25)[0] - 8
        tape[pos : pos + 1032] = other[j : j + 1032]
        struct.pack_into("<I", tape, entries(19)[0], 0xFFFFFFFF)
    if "corrupt" in sys.argv:
        tape[entries(23)[0] + 24] ^= 1  # one bad bit after RFU checks
        struct.pack_into("<I", tape, entries(19)[-1], 0xFFFFFFFE)
    if "low" in sys.argv:
        struct.pack_into("<I", tape, entries(19)[0], 0xFFFFFFFF)
    data[0xF00000 : 0xF00000 + len(tape)] = tape
    if "fixture" in sys.argv:
        fixture = (
            "card" if "card" in sys.argv else
            "fly" if "fly" in sys.argv else
            "lit" if "lit" in sys.argv else "postgame" if "postgame" in sys.argv else "fixture"
        )
        with open(f"{fixture}.elf", "rb") as f:
            elf = ELFFile(f)
            code = elf.get_section_by_name(".text").data()
            struct.pack_into(
                "<HHI",
                data,
                target.ROM_CB2_InitCopyrightScreenAfterBootup - 0x08000000,
                0x4B00,
                0x4718,
                elf.header.e_entry,
            )
        data[0xF70000 : 0xF70000 + len(code)] = code
    return data


data = init()
dll = c.CDLL(os.environ["MGBA_DLL"])
U, P, B = c.c_uint, c.c_void_p, c.c_bool


class Info(c.Structure):
    _fields_ = [("path", c.c_char_p), ("data", P), ("size", c.c_size_t), ("meta", c.c_char_p)]


fmt = 0


def env(cmd, p):
    global fmt
    if cmd == 10:
        fmt = U.from_address(p).value
        return True
    if cmd == 3:
        B.from_address(p).value = False
        return True
    return False


frame = None


def video(p, w, h, pitch):
    global frame
    if p:
        frame = (c.string_at(p, pitch * h), w, h, pitch)


keys = 0


def read_input(port, device, index, code):
    if code == 256:
        return keys
    return int(bool(keys & (1 << code)))


funcs = []


def cb(name, func, *types):
    f = c.CFUNCTYPE(*types)(func)
    funcs.append(f)
    getattr(dll, "retro_set_" + name)(f)


cb("environment", env, B, U, P)
cb("video_refresh", video, None, P, U, U, c.c_size_t)
cb("input_poll", lambda: None, None)
cb("input_state", read_input, c.c_int16, U, U, U, U)
cb("audio_sample", lambda *a: None, None, c.c_int16, c.c_int16)
# Retain signal levels only. No samples are written to disk.
levels = []


def measure(p, n):
    if n and "audio" in sys.argv:
        a = (c.c_int16 * (2 * n)).from_address(p)
        levels.append(max(a) - min(a))
    return n


cb("audio_sample_batch", measure, c.c_size_t, P, c.c_size_t)
dll.retro_init()
buf = (c.c_ubyte * len(data)).from_buffer(data)
info = Info(b"camera.gba", c.addressof(buf), len(data), None)
dll.retro_load_game.restype = B
assert dll.retro_load_game(c.byref(info))
shots = {}


def capture(name):
    raw, w, h, stride = frame
    if fmt == 1:
        im = Image.frombytes("RGB", (w, h), raw, "raw", "BGRX", stride, 1)
    else:
        im = Image.frombytes(
            "RGB", (w, h), raw, "raw", "BGR;16" if fmt == 2 else "BGR;15", stride, 1
        )
    if name == "reject":
        r, g, b = im.getpixel((100, 80))
        assert r < 8 and b < 8 and g > 240, "Expected explicit refusal from receiver"
    shots[name] = hashlib.sha256(raw).hexdigest()[:12]
    if "TEST_TMP" in os.environ:
        im.save(Path(os.environ["TEST_TMP"]) / (name + ".png"))
    print(name, len(set(raw)), flush=True)


def run(n, pad="", label=""):
    global keys
    keys = sum(
        1 << ["B", "Y", "SEL", "START", "UP", "DOWN", "LEFT", "RIGHT", "A", "X", "L", "R"].index(k)
        for k in pad.split()
    )
    for i in range(n):
        dll.retro_run()
    if label:
        capture(label)


if __name__ == "__main__":
    if "corrupt" in sys.argv or "low" in sys.argv or any(a.startswith("wrong-") for a in sys.argv):
        run(110, "", "reject")
        dll.retro_unload_game()
        dll.retro_deinit()
        sys.exit(0)
    run(150, "", "title")
