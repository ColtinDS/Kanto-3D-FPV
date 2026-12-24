"""BIOS LZ77 encoder for the two RAM sections. No cartridge input."""

import struct
from collections import defaultdict, deque

from .compile_target import SECTION_FILES, compile_one, invoke, read_section


def encode(raw):
    out = bytearray(struct.pack("<I", len(raw) << 8 | 0x10))
    # Newest match wins ties, keeping the packed bytes reproducible.
    history = defaultdict(deque)
    cursor = 0
    while cursor < len(raw):
        flags_index = len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if cursor >= len(raw):
                break
            match_length = 1
            candidates = history[raw[cursor : cursor + 3]]
            while candidates and cursor - candidates[0] > 4096:
                candidates.popleft()
            limit = min(len(raw) - cursor, 18)
            for position in reversed(candidates):
                if limit < 3:
                    break
                length = 3
                while length < limit and raw[position + length] == raw[cursor + length]:
                    length += 1
                if length > match_length:
                    match_length = length
                    distance = cursor - position - 1
                if match_length == limit:
                    break
            if match_length >= 3:
                out[flags_index] |= 1 << bit
                out += struct.pack(">H", ((match_length - 3) << 12) | distance)
            else:
                out.append(raw[cursor])
            for index in range(cursor, cursor + match_length):
                history[raw[index : index + 3]].append(index)
            cursor += match_length
    out += bytes(-len(out) % 4)
    return bytes(out)


def decode(data):
    out = bytearray()
    size = int.from_bytes(data[1:4], "little")
    i = 4
    while len(out) < size:
        flags = data[i]
        i += 1
        for b in range(7, -1, -1):
            if len(out) >= size:
                break
            if flags & (1 << b):
                x = data[i] << 8 | data[i + 1]
                i += 2
                for _ in range((x >> 12) + 3):
                    out.append(out[-1 - (x & 4095)])
            else:
                out.append(data[i])
                i += 1
    return bytes(out)


def package(output):
    """Compress, round-trip check, then build the receiver for this exact image."""
    parts = []
    for name in ("core", "aux"):
        raw = (output / SECTION_FILES[name]).read_bytes()
        if name == "aux":
            # Stage the same 0x680-byte loop copy immediately before the
            # read-only tables. Startup clears only the temporary copy.
            tables = (output / SECTION_FILES["tables"]).read_bytes()
            assert len(raw) <= 0x678 and len(tables) <= 0x450
            raw = raw.ljust(0x680, b"\0") + tables
        encoded = encode(raw)
        if decode(encoded) != raw:
            raise ValueError(f"LZ77 round trip failed for {name}")
        parts.append(encoded)
    image = b"".join(parts)
    checksum = 0
    for (word,) in struct.iter_unpack("<I", image):
        checksum = (31 * checksum + word) & 0xFFFFFFFF
    (output / "size.h").write_text(
        f"#define TOTAL {len(image)}u\n#define HEAPSIZE {len(image)}u\n"
        f"#define SPLIT {len(parts[0])}u\n#define CHECKSUM {checksum}u\n",
        encoding="ascii",
    )
    obj = compile_one(output, "engine/install.s", "install")
    invoke("ld.lld", "-Ttext=0x0201c000", "-o", output / "install.elf", obj)
    boot = read_section(output / "install.elf", ".text")
    obj = compile_one(output, "engine/receive.c", "receive", "arm", "-Oz")
    invoke("ld.lld", "-T", "engine/receive.ld", "-o", output / "receive.elf", obj)
    installer = boot + read_section(output / "receive.elf", ".text")
    if len(boot) != 64 or len(installer) > 1024:
        raise ValueError("Invalid receiver size")
    (output / "installer.bin").write_bytes(installer)
    (output / "image.bin").write_bytes(image)
    return len(image)
