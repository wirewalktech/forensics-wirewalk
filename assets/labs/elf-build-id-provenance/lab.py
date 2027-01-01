#!/usr/bin/env python3
"""Build only fixed, inert lab source; inspect derived ELF files; never execute them."""
from pathlib import Path
import hashlib
import os
import re
import shutil
import subprocess
import tempfile

def run(*args, cwd=None):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, cwd=cwd,
                          env={**os.environ, "LC_ALL": "C"}).stdout
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def note(path):
    text = run("readelf", "-n", str(path))
    items = re.findall(r"Build ID:\s*([0-9a-fA-F]+)", text)
    if len(items) != 1:
        raise RuntimeError("expected one build ID in generated file")
    return items[0].lower()

def main():
    for tool in ("gcc", "ld", "objcopy", "readelf"):
        if shutil.which(tool) is None:
            raise SystemExit(f"Required lab tool unavailable: {tool}")
    with tempfile.TemporaryDirectory(prefix="elf-classroom-") as tmp:
        root = Path(tmp)
        source = root / "classroom.c"
        source.write_text("int main(void) { return 0; }\n", encoding="ascii")
        # Fixed source path inside cwd, no network, no supplied executables.
        run("gcc", "-g", "-Wl,--build-id=sha1", "-ffile-prefix-map="+str(root)+"=/classroom",
            "classroom.c", "-o", "full.elf", cwd=tmp)
        run("objcopy", "--only-keep-debug", "full.elf", "debug.elf", cwd=tmp)
        run("objcopy", "--strip-debug", "full.elf", "stripped.elf", cwd=tmp)
        run("objcopy", "--add-gnu-debuglink=debug.elf", "stripped.elf", "linked.elf", cwd=tmp)
        paths = [root / filename for filename in ("full.elf", "debug.elf", "stripped.elf", "linked.elf")]
        notes = [note(path) for path in paths]
        hashes = [digest(path) for path in paths]
        sections = run("readelf", "-SW", "linked.elf", cwd=tmp)
        checks = [
            ("full/debug note equality", notes[0] == notes[1]),
            ("full/stripped note equality", notes[0] == notes[2]),
            ("full/linked note equality", notes[0] == notes[3]),
            ("full/debug SHA-256 difference", hashes[0] != hashes[1]),
            ("full/stripped SHA-256 difference", hashes[0] != hashes[2]),
            ("stripped/linked SHA-256 difference", hashes[2] != hashes[3]),
            ("all four stream digests distinct", len(set(hashes)) == 4),
            ("debug-link section in linked ELF", bool(re.search(r"\s\.gnu_debuglink\s", sections))),
        ]
        for name, result in checks:
            assert result, name
            print("PASS", name)
        print(f"{len(checks)} known-answer checks; four generated ELF files inspected, none executed")
if __name__ == "__main__":
    main()
