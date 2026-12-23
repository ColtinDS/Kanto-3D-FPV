"""Read the four retail profiles and emit named constants for each toolchain."""

import csv
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
DIST = ROOT / "dist"
BINDINGS = Path(__file__).with_name("bindings.tsv")

# Only the optional emulator tests read cartridge images.
ROM_SHA1 = {
    "BPGE1": "7862c67bdecbe21d1d69ce082ce34327e1c6ed5e",
    "BPRE0": "41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc",
    "BPRE1": "dd5945db9b930750cb39d00c84da8571feebf417",
    "BPGE0": "574fa542ffebb14be69902d1d36f1ec0a4afd71e",
}


@dataclass(frozen=True)
class Target:
    key: str
    addresses: dict[str, int]

    @property
    def directory(self):
        return BUILD / self.key

    @property
    def label(self):
        return f"{self.key[:4]} 1.{self.key[4]}"

    def write_bindings(self):
        """Generate local include files. The engine and tests stay in the source tree."""
        directory = self.directory
        directory.mkdir(parents=True, exist_ok=True)
        code = self.key[:4]
        values = {
            "GAME_CODE": int.from_bytes(code.encode("ascii"), "little"),
            "GAME_REVISION": int(self.key[4]),
            **self.addresses,
        }
        title = ("FIRE" if code == "BPRE" else "LEAF") + code
        lines = {
            "target.h": [f"#define {name} {value:#010x}" for name, value in values.items()],
            "target.inc": [f".equ {name}, {value:#010x}" for name, value in values.items()],
            "target.py": [
                f"ROM_SHA1 = {ROM_SHA1[self.key]!r}",
                f"STATE_TITLE = {title.encode('ascii')!r}",
                *[f"{name} = {value:#010x}" for name, value in values.items()],
            ],
        }
        for filename, definitions in lines.items():
            (directory / filename).write_text(
                "\n".join(definitions) + "\n", encoding="ascii", newline="\n"
            )


def load_targets(table=BINDINGS):
    """Check shared RAM locations, Thumb entry bits and unique names before compiling."""
    targets = {key: Target(key, {}) for key in ROM_SHA1}
    with table.open(encoding="ascii") as source:
        reader = csv.DictReader(source, delimiter="\t")
        if set(reader.fieldnames or []) != {"symbol", "offset", "scope", *targets}:
            raise ValueError("Unexpected binding columns")
        for row in reader:
            values = {key: int(row[key], 16) for key in targets}
            offset = int(row["offset"])
            symbol = row["symbol"]
            if not symbol.isidentifier() or row["scope"] not in ("engine", "test"):
                raise ValueError(f"Invalid binding on line {reader.line_num}")
            if all(0x02000000 <= address < 0x04000000 for address in values.values()):
                if len(set(values.values())) != 1:
                    raise ValueError(f"RAM location varies for {symbol}")
                name = "RAM_" + symbol + (f"_{offset}" if offset else "")
            else:
                if offset not in (0, 1) or any(
                    not 0x08000000 <= address < 0x09000000 or address % 2 != offset
                    for address in values.values()
                ):
                    raise ValueError(f"Invalid ROM address or Thumb bit for {symbol}")
                name = "ROM_" + symbol + ("_THUMB" if offset else "")
            for key, target in targets.items():
                if name in target.addresses or values[key] in target.addresses.values():
                    raise ValueError(f"Duplicate binding for {key}: {name}")
                target.addresses[name] = values[key]
    return targets
