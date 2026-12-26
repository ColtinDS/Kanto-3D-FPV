"""mGBA libretro integration checks, using an isolated retail image and volatile Flash.
Run via python -m tools.verify.
All paths here are private scratch files. Do not use an existing save directory.
"""

import ctypes as c
import os
import struct
import sys
from pathlib import Path

import target

from tests.emulator.run import data, dll, run

dll.retro_serialize_size.restype = c.c_size_t
dll.retro_get_memory_data.restype = c.c_void_p
dll.retro_get_memory_size.restype = c.c_size_t
n = dll.retro_serialize_size()
state = c.create_string_buffer(n)


def snap():
    assert dll.retro_serialize(state, n)
    return state.raw


def restore(x):
    assert len(x) == n and dll.retro_unserialize(x, n)


# mGBA's GBA state layout. Require the expected layout before checking RAM.
assert n >= 0x61000 and n < 0x90000


def inspect(mode=None, party=None, hp=None):
    x = snap()
    assert x[0x18:0x20] == target.STATE_TITLE
    ram = x[0x21000:0x61000]
    core = Path("core.bin").read_bytes()
    aux = Path("fast-loop.bin").read_bytes()
    if "stock" in sys.argv:
        assert ram[0x3B174:0x3B184] != core[:16]
    else:
        for name, offset in (("site-a", 0x3F190), ("site-b", 0x3F468)):
            records = Path(name + ".bin").read_bytes()
            assert ram[offset : offset + len(records)] == records
        tables = Path("tables.bin").read_bytes()
        assert ram[0x3F76C : 0x3F76C + len(tables)] == tables
        assert ram[0x3B174 : 0x3B174 + len(core)] == core
        assert x[0x19000 + 0x3700 : 0x19000 + 0x3700 + len(aux)] == aux
    actual = (x[0x400] & 7, ram[0x24029], struct.unpack_from("<H", ram, 0x24284 + 86)[0])
    expected = (mode, party, hp)
    assert all(e is None or a == e for a, e in zip(actual, expected)), (actual, expected)
    return x


def seq(text):
    for s in text.split():
        count, pad, name = (s + "::").split(":")[:3]
        run(int(count), pad.replace("+", " "), name)


flash = Path(os.environ["TEST_TMP"]) / "party.flash"
length = dll.retro_get_memory_size(0)
assert length == 131072
if "reload" in sys.argv:
    assert "fixture" not in sys.argv
    image = flash.read_bytes()
    assert len(image) == length
    c.memmove(dll.retro_get_memory_data(0), image, length)
    seq("230 5:A 130 5:A 90 5:A 105 5:A 200::continue 4:A 400::reloaded 5:B 170")
    inspect(0, 2)
    if "stock" in sys.argv:
        seq("3:START 45 3:DOWN 5 4:A 95::stockParty")
        inspect(0, 2)
    else:
        seq("6:R+SEL 200::resumed")
        inspect(1, 2)
    print("Reloaded the two-member party through Continue.")
elif "house" in sys.argv:
    seq("310 6:R+SEL 165::room")
    inspect(1)
    seq("70:UP 375::town")
    inspect(1)
elif "pallet" in sys.argv:
    seq("310 5:R+SEL 165 140:UP:shore")
    x = inspect(1)
    sb1 = struct.unpack_from("<I", x, 0x19000 + 0x5008)[0] - 0x02000000
    loc = struct.unpack_from("<hhBB", x, 0x21000 + sb1)

    # Verify the observed stop against the actual Pallet Town layout.
    def ptr(addr):
        return struct.unpack_from("<I", data, addr & 0xFFFFFF)[0]

    layout = ptr(target.ROM_PalletTown)

    def behavior(y):
        word = struct.unpack_from(
            "<H", data, (ptr(layout + 12) & 0xFFFFFF) + 2 * (ptr(layout) * y + 7)
        )[0]
        tile = word & 1023
        bank = ptr(layout + 16 + 4 * (tile >= 640))
        return ptr(ptr(bank + 20) + 4 * (tile % 640)) & 255

    assert loc == (7, 16, 3, 0) and behavior(loc[1]) == 0 and behavior(loc[1] + 1) == 0x15, loc
    print("Stopped above the first water tile.")
elif "cave" in sys.argv:
    seq("400 6:R+SEL 140::cave 40:RIGHT:cave_move")
    inspect(1)
else:
    assert "fixture" in sys.argv
    # Wait two additional field frames for a damaging encounter.
    # At 150 the opponent can use Tail Whip, leaving nothing to heal.
    seq("320 4:R+SEL 152::first")
    inspect(1, 1, 28)
    seq("100:DOWN 80:UP 120:DOWN 200::encounter 5:A 350::wild 5:A 340::command")
    choice = inspect(0, 1, 28)
    for _ in range(140):
        run(1)
        t = inspect(0)
        assert struct.unpack_from("<I", t, 0x19000 + 0x30FC)[0] == target.ROM_VBlankCB_Battle_THUMB
    print("Battle command view stable across 140 frames.")
    restore(choice)
    seq("3:A 18::move 3:A 840::after_hit")
    damaged = inspect(0, 1)
    hp = struct.unpack_from("<H", damaged, 0x21000 + 0x24284 + 86)[0]
    assert 0 < hp < 28, hp
    seq("3:RIGHT 6 3:A 83::items 3:A 20 3:A 120::target 3:A 120 170::potion")
    inspect(0, 1, 28)
    print("Potion restored", 28 - hp, "HP.")
    restore(damaged)
    # Replay the same encounter from the first hit using the retail Fight menu.
    seq("3:A 22 4:A 840::second_hit")
    second = inspect(0, 1)
    after = struct.unpack_from("<H", second, 0x21000 + 0x24284 + 86)[0]
    assert 0 < after <= hp
    seq("3:A 22 4:A 630::experience 4:A 300::after_experience 4:A 315::won")
    inspect(1, 1, after)
    print("Won the encounter and returned to the field.")
    restore(choice)
    seq("3:RIGHT 5 3:A 80 3:RIGHT 40 3:RIGHT 40::balls 3:DOWN 4 3:A 30 3:A 100 180::throw 200 140")
    seq(
        "4:A 200 4:A 200::caught 4:A 180 4:A 180 5:A 90 5:B 110::dex 5:B 210 130 5:B 275 4:START 50 4:B 240::returned"
    )
    inspect(1, 2, 28)
    seq("3:START 35 3:DOWN 5 4:A 90::party")
    seq("3:B 120 3:DOWN 3 3:DOWN 3 3:DOWN 8 3:A 160 3:A 175 4:A 240 170 5:A 190::saved 280")
    inspect(None, 2)
    image = c.string_at(dll.retro_get_memory_data(0), length)
    assert len(set(image)) > 30
    flash.write_bytes(image)
    print("Party grew to two. Saved through the retail menu on blank emulated Flash.")
dll.retro_unload_game()
dll.retro_deinit()
