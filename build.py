"""Build all four cartridges offline. No game images or saves are needed."""

import hashlib
import json
import shutil

from tools.bundle import bundle
from tools.compile_target import SECTION_FILES, compile_engine
from tools.pack import package
from tools.targets import BUILD, DIST, ROOT, load_targets


def main():
    if not __debug__:
        raise RuntimeError("Build with Python assertions enabled")

    targets = load_targets()
    manifest = []
    for target in targets.values():
        target.write_bindings()
        output = target.directory
        sizes = compile_engine(output)
        packed = package(output)
        entry = {"id": target.label, **sizes, "packed": packed}
        for part, filename in SECTION_FILES.items():
            data = (output / filename).read_bytes()
            entry[part + "_sha256"] = hashlib.sha256(data).hexdigest()
        manifest.append(entry)
        print(f"{target.label}: {packed:,} bytes")

    if len({row["core_sha256"] for row in manifest}) != len(targets):
        raise ValueError("Unexpected identical program sections between revisions")
    (BUILD / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf8", newline="\n"
    )
    DIST.mkdir(exist_ok=True)
    bundle(targets.values())
    shutil.copyfile(ROOT / "sender/Cartridge-tests.html", DIST / "Cartridge-tests.html")
    print("Offline sender ready in dist/")


if __name__ == "__main__":
    main()
