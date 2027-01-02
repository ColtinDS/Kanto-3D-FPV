"""Pack the two sparse tile classification tables used on map entry."""
from collections import Counter

from .targets import ROOT


def read_groups(filename, modes):
    # Both sources list a bank number followed by tile runs. Gaps default
    # to zero. Keep the numbers in exactly the same order as the ROM.
    groups = {}
    for line in (ROOT / "engine" / filename).read_text(encoding="utf8").splitlines():
        for item in line.partition("//")[0].split():
            if item.endswith(":"):
                bank = int(item[:-1])
                if bank in groups or not 0 <= bank <= 64:
                    raise ValueError(item)
                grid = groups[bank] = bytearray(1024)
                continue
            span, name = item.split("=")
            ends = [int(v, 16) for v in span.split("-")]
            kind = modes.index(name) if modes else int(name)
            start, end = ends[0], ends[-1] + 1
            assert 0 < kind <= 39 and 0 <= start < end <= 1024
            assert not any(grid[start:end]), (filename, bank, item)
            grid[start:end] = bytes([kind]) * (end - start)
    return groups


def runs(grid, start):
    # A token covers a gap of 0..7 cells and a run of up to four.
    # A skip and the following run BOTH have three bits for the gap.
    # Steps of 8, 23 and 38 therefore cover every distance from 8 to 52.
    # Keep a long jump for the sparsest banks.
    cursor = start
    for i, mode in enumerate(grid):
        if not mode or i < cursor:
            continue
        gap = i - cursor
        while gap >= 8:
            step = 96 if gap >= 96 else 38 if gap >= 38 else 23 if gap >= 23 else 8
            extra = min(gap - step, 7)
            yield extra, 152 + step
            gap -= step + extra
        end = i + 1
        while end < min(i + 4, 1024) and grid[end] == mode:
            end += 1
        yield gap, mode * 4 + end - i - 1
        cursor = end


def pack_surfaces(output):
    # Group the special cases for the Thumb switch. Frequent run lengths
    # share their short codes with outdoor surfaces. The names in the
    # definition files stay independent of these build-time numbers.
    modes = "NONE COUNTER FLOOR DOOR WALL OFFICE_FLOOR SHELF SHUTTER BARE POT DISPLAY REGISTER CASE HOUSING DESK TRIM TILL SEAT CUSHION BIKE RED_BIKE TOOLBOX DRUM DRAWER POST SLOT_LEFT SLOT_RIGHT BOULDER CHAIR PALM STATUE FALLEN REAR".split()
    # DISPLAY starts the compact profile array in interiors.h.
    assert modes[modes.index("DISPLAY"):modes.index("BIKE")] == ["DISPLAY", "REGISTER", "CASE", "HOUSING", "DESK", "TRIM", "TILL", "SEAT", "CUSHION"]
    # DRAWER is handled before prop lookup. Its number skips slot 7,
    # reserved for the near-camera grass cutoff in rays.s.
    assert modes[modes.index("BIKE"):modes.index("CHAIR")] == ["BIKE", "RED_BIKE", "TOOLBOX", "DRUM", "DRAWER", "POST", "SLOT_LEFT", "SLOT_RIGHT", "BOULDER"]
    tables = [read_groups("terrain.def", None), read_groups("rooms.def", modes)]
    streams = {}
    counts = Counter()
    for index, groups in enumerate(tables):
        for bank, grid in groups.items():
            # Common art starts at zero. The Sea Cottage also uses tile 99.
            start = 0 if bank in (0, 32) else 640
            assert not any(grid[:start])
            tokens = list(runs(grid, start))
            streams[index, bank] = start, tokens
            counts.update(spec for gap, spec in tokens)
    codes = [0] + [spec for spec, _ in counts.most_common(31)]

    def emit(index):
        result = bytearray()
        for bank, grid in tables[index].items():
            start, tokens = streams[index, bank]
            encoded = bytearray()
            for gap, spec in tokens:
                if spec in codes:
                    encoded.append(codes.index(spec) * 8 + gap)
                else:
                    encoded.extend((gap, spec))
            # Verify every decoded tile, including gaps.
            decoded = bytearray(1024)
            src = iter(encoded)
            cursor = start
            for v in src:
                cursor += v & 7
                spec = codes[v >> 3] or next(src)
                if spec >= 160:
                    cursor += spec - 152
                else:
                    for _ in range((spec & 3) + 1):
                        decoded[cursor] = spec >> 2
                        cursor += 1
            assert decoded == grid
            result.extend((bank * 3, len(encoded)))
            result.extend(encoded)
        return [*result, 0, 0]

    def array(name, values):
        # Keep the 32-byte dictionary in the code bank. The larger
        # per-map streams stay in the read-only table bank.
        section = ' __attribute__((section(".data.codes")))' if name == "codes" else ""
        return f"static const u8 {name}[]{section} = {{" + ", ".join(map(str, values)) + "};"

    text = ["enum { " + ", ".join(modes) + " };", array("codes", codes),
            array("outdoor", emit(0)), array("indoor", emit(1))]
    (output / "surfaces.h").write_text("\n".join(text) + "\n", encoding="ascii")
