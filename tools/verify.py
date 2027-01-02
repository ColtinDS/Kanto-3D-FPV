"""Run emulator checks on private cartridge dumps with disposable test saves."""

import argparse
import csv
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .compile_target import compile_fixtures
from .targets import ROM_SHA1, ROOT, load_targets

# Each script starts with a fresh core. Reload and audio checks share the
# disposable Flash written by game.native in this run's temporary directory.
GAMEPLAY = (
    "emulator.run low",
    "emulator.run corrupt",
    "game.title_check",
    "game.native fixture pallet",
    "game.native fixture house",
    "game.native fixture cave",
    "field.start fixture",
    "field.faces fixture",
    "field.talk fixture",
    "field.campaign fixture card",
    "field.campaign fixture postgame",
    "maps.held fixture",
    "field.arrival fixture fly",
    "maps.details fixture",
    "maps.exteriors fixture",
    "maps.ferry fixture",
    "maps.plants fixture",
    "maps.interiors fixture postgame",
    "field.landings fixture postgame",
    "field.landings fixture postgame sample release",
    "maps.shops fixture postgame",
    "maps.placements fixture",
    "maps.trees fixture postgame",
    "maps.gates fixture",
    "maps.landmarks fixture postgame",
    "maps.walls fixture postgame",
    "maps.league fixture postgame",
    "maps.statues fixture postgame",
    "maps.boundaries fixture postgame",
    "maps.tunnels fixture lit",
    "maps.tunnels fixture postgame",
    "game.native fixture",
    "game.native reload",
    "game.native reload stock",
    "battle.faithful audio",
    "game.dex_return reload",
    "field.stress fixture pallet",
    "field.field_probe fixture",
    "field.depth fixture",
    "battle.battle_timing fixture",
    "battle.battle_timing stock",
    "battle.shiny",
)

WORLD = (
    "maps.crossings 0 100 fixture",
    "emulator.maps 0 214 fixture",
    "emulator.maps 214 425 fixture",
    "maps.extra fixture",
    "maps.dialogue fixture",
    "maps.later fixture postgame",
    "maps.light fixture lit",
    "maps.report",
)


def identify(path):
    rom = path.read_bytes()
    if len(rom) != 16 * 1024 * 1024:
        raise ValueError("Expected an unmodified 16 MiB cartridge dump")
    key = rom[172:176].decode("ascii", errors="replace") + str(rom[188])
    if hashlib.sha1(rom).hexdigest() != ROM_SHA1.get(key):
        raise ValueError("Unknown or modified cartridge image. Code or checksum did not match.")
    return key


def check_world(output):
    report = output / "map-checks.tsv"
    with report.open(encoding="utf8") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    assert len(rows) == 425
    unverified = {
        (int(row["group"]), int(row["map"]))
        for row in rows
        if (row["first_person"], row["turned"], row["exit"]) != ("on", "on", "ok")
    }
    print("Map report", report, "Unverified locations", sorted(unverified))
    unexpected = unverified - {(0, 4), (1, 79), (1, 80), (31, 1)}
    if unexpected:
        raise RuntimeError(f"New map failures: {sorted(unexpected)}")
    assert len((output / "cross_0.tsv").read_text().splitlines()) == 100


def check(path, wide):
    key = identify(path)
    output = load_targets()[key].directory
    if not (output / "ok.bin").is_file():
        raise RuntimeError("Run python build.py and node tests/sender/exchange.mjs first")
    if not os.environ.get("MGBA_DLL"):
        raise RuntimeError("Set MGBA_DLL to the local mGBA libretro core")
    compile_fixtures(output)
    temp = tempfile.mkdtemp(prefix=f"Kanto3D-{key}-")
    print(key, "Private test files", temp, flush=True)
    paths = [str(ROOT), os.environ.get("PYTHONPATH", "")]
    env = dict(
        os.environ,
        FRLG_ROM=str(path.resolve()),
        TEST_TMP=temp,
        PYTHONPATH=os.pathsep.join(filter(None, paths)),
    )

    def run(command):
        module, *args = command.split()
        print(key, command, flush=True)
        subprocess.run(
            [sys.executable, "-m", f"tests.{module}", *args], cwd=output, env=env, check=True
        )

    run("emulator.run fixture")
    for other in ROM_SHA1:
        if other != key:
            run(f"emulator.run wrong-{other}")
    for command in GAMEPLAY:
        run(command)
    run("maps.decoder")
    run("maps.furnishings fixture postgame")
    run("maps.seating fixture postgame")
    if wide:
        for command in WORLD:
            run(command)
        check_world(output)
    print(key, "Checks complete", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions for verification")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="+")
    parser.add_argument("--wide", action="store_true")
    args = parser.parse_args()
    for image in args.rom:
        check(image, args.wide)
