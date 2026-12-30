"""Compile the engine for ARM7TDMI and link the resident RAM sections."""

import os
import subprocess
from pathlib import Path

import ziglang
from elftools.elf.elffile import ELFFile

from .targets import ROOT
from .sites import pack_sites
from .surfaces import pack_surfaces

ZIG = Path(ziglang.__file__).parent / ("zig.exe" if os.name == "nt" else "zig")


# AUX is a reserved Windows device name, even with a file extension.
SECTION_FILES = {"core": "core.bin", "aux": "fast-loop.bin", "tables": "tables.bin",
                 "sites_a": "site-a.bin", "sites_b": "site-b.bin", "startup": "startup.bin"}


def invoke(*args):
    subprocess.run([ZIG, *args], cwd=ROOT, check=True)


# On Thumb-1, strength-reducing loops creates extra pointer variables
# and spills. Keep indexed loops and let adjacent globals share a base
# address, reducing the number of pointers stored in the Thumb code.
# Allow loop interchange for smaller loop bodies in the resident module.
NATIVE_FLAGS = [
    "-fno-unroll-loops", "-fno-strict-overflow", "-ffunction-sections",
    "-mllvm", "-disable-machine-licm", "-mllvm", "-inline-threshold=0",
    "-mllvm", "-disable-machine-cse", "-mllvm", "-disable-lsr",
    # Avoid speculative values that spill on Thumb-1.
    "-mllvm", "-enable-pre=false", "-mllvm", "-enable-gvn-hoist",
    "-mllvm", "-arm-global-merge=true", "-mllvm", "-enable-loopinterchange",
]


def compile_one(output, source, name, mode="arm", optimization="-O2"):
    obj = output / f"{name}.o"
    invoke(
        "cc",
        "-target",
        mode + "-freestanding-eabi",
        "-mcpu=arm7tdmi",
        "-m" + mode,
        "-fno-sanitize=all",
        "-fno-stack-protector",
        "-fno-builtin",
        "-fomit-frame-pointer",
        "-fno-unwind-tables",
        "-fno-asynchronous-unwind-tables",
        "-fno-strict-aliasing",
        "-fno-delete-null-pointer-checks",
        "-Wno-unused-command-line-argument",
        "-nostdlib",
        "-g0",
        "-I",
        output,
        optimization,
        *(NATIVE_FLAGS if name == "native" else []),
        "-c",
        source,
        "-o",
        obj,
    )
    return obj


def read_section(path, section):
    with path.open("rb") as image:
        return ELFFile(image).get_section_by_name(section).data()


def compile_engine(output):
    pack_sites(output)
    pack_surfaces(output)
    objects = [
        compile_one(output, "engine/rays.s", "rays"),
        compile_one(output, "engine/paint.s", "paint"),
        compile_one(output, "engine/launch.s", "launch"),
        compile_one(output, "engine/native.c", "native", "thumb", "-Oz"),
    ]
    image = output / "engine.elf"
    invoke("ld.lld", "-T", "engine/link.ld", f"-Map={output / 'engine.map'}", "-o", image, *objects)
    sizes = {}
    with image.open("rb") as binary:
        elf = ELFFile(binary)
        for name in (*SECTION_FILES, "state"):
            section = elf.get_section_by_name("." + name)
            sizes[name] = section["sh_size"]
            if name in SECTION_FILES:
                (output / SECTION_FILES[name]).write_bytes(section.data())
    if sizes["core"] + sizes["state"] > 16384 or sizes["aux"] > 1656:
        raise ValueError("Engine exceeds the RAM budget")
    return sizes


def compile_fixtures(output):
    """These programs exist only for private emulator replays."""
    fixtures = ROOT / "tests" / "fixtures"
    obj = compile_one(output, fixtures / "boot.s", "test")
    invoke("ld.lld", "-Ttext=0x08f60000", "-o", output / "test.elf", obj)
    for name in ("fixture", "lit", "postgame", "fly", "card"):
        obj = compile_one(output, fixtures / f"{name}.c", name, "thumb", "-Os")
        invoke("ld.lld", "-Ttext=0x08f70000", "-e", "setup", "-o", output / f"{name}.elf", obj)
