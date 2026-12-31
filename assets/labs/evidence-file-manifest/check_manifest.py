"""Closed synthetic exercise: verify known-answer file-set checks. No arguments or external files."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import sys
def digest(b):
    return hashlib.sha256(b).hexdigest()
# Independently specified SHA-256 known answers from simple literal bytes.
expected = {"one.txt": (3, "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
            "empty.txt": (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")}
def check(files):
    with TemporaryDirectory(prefix="ww-synthetic-") as temp:
        root = Path(temp)
        for name, b in files.items():
            (root/name).write_bytes(b)
        found = {p.name for p in root.iterdir()}
        out = []
        for name in sorted(expected):
            if name not in found:
                out.append(f"missing:{name}")
            else:
                b = (root/name).read_bytes()
                if len(b) != expected[name][0]: out.append(f"length:{name}")
                if digest(b) != expected[name][1]: out.append(f"digest:{name}")
        out += [f"extra:{name}" for name in sorted(found - expected.keys())]
        return out
base = {"one.txt": b"abc", "empty.txt": b""}
cases = [
    ("match", base, []),
    ("same-size-change", {**base, "one.txt": b"abd"}, ["digest:one.txt"]),
    ("new-line", {**base, "one.txt": b"abc\n"}, ["length:one.txt","digest:one.txt"]),
    ("missing-empty", {"one.txt": b"abc"}, ["missing:empty.txt"]),
    ("unexpected", {**base, "report.txt": b"synthetic"}, ["extra:report.txt"]),
    ("renamed", {"renamed.txt": b"abc","empty.txt": b""}, ["missing:one.txt","extra:renamed.txt"]),
    ("both-missing", {}, ["missing:empty.txt","missing:one.txt"]),
    ("nonempty-empty", {**base, "empty.txt": b"abc"}, ["length:empty.txt","digest:empty.txt"]),
]
for label, files, want in cases:
    got = check(files)
    if got != want:
        raise SystemExit(f"FAIL {label}: {got} != {want}")
    print(f"PASS {label}: {', '.join(got) or 'match'}")
print(f"{len(cases)}/{len(cases)} known answers; Python {sys.version.split()[0]}")
