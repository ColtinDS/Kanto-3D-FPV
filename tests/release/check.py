"""Replay the offline sender, then check each byte stream against the v1.2.0 fingerprints."""

import hashlib
import json
import subprocess
from pathlib import Path

from tools.targets import BUILD, ROM_SHA1, ROOT

BASELINE = Path(__file__).with_name("v1.2.0.json")
ARTIFACTS = {
    "core.bin", "fast-loop.bin", "tables.bin", "site-a.bin", "site-b.bin",
    "startup.bin", "installer.bin", "image.bin", "ok.bin",
}


def compare(directory, expected):
    if expected.keys() != ROM_SHA1.keys():
        raise ValueError("The v1.2.0 reference must cover all four cartridge revisions")
    mismatches = []
    for key, checks in expected.items():
        if checks.keys() != ARTIFACTS:
            raise ValueError(f"Incomplete v1.2.0 baseline for {key}")
        for name, reference in checks.items():
            path = directory / key / name
            if not path.is_file():
                mismatches.append(f"{key}/{name} missing")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != reference:
                mismatches.append(f"{key}/{name} differs")
    return mismatches


def main():
    # The replay checks the actual page against the compiler outputs. The fixed
    # reference also catches a regression shared by both the compiler and page.
    subprocess.run(["node", "tests/sender/exchange.mjs"], check=True, cwd=ROOT)
    expected = json.loads(BASELINE.read_text(encoding="ascii"))
    errors = compare(BUILD, expected)
    if errors:
        raise SystemExit("v1.2.0 comparison failed\n" + "\n".join(errors))
    print("All four v1.2.0 revisions match, including receiver, image and complete exchange.")


if __name__ == "__main__":
    main()
