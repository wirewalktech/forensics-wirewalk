#!/usr/bin/env python3
"""Inert fixture using only a newly created temporary directory."""
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile


def identity(path: Path, follow: bool = True):
    info = path.stat(follow_symlinks=follow)
    return (info.st_dev, info.st_ino)


def digest(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    n = 0

    def check(label, condition):
        nonlocal n
        if not condition:
            raise AssertionError(label)
        n += 1
        print(f"{n:02d}: {label}")

    with tempfile.TemporaryDirectory(prefix="ww-file-identity-") as folder:
        root = Path(folder)
        original = root / "original.txt"
        alias = root / "alias.txt"
        copy = root / "copy.txt"
        pointer = root / "pointer.txt"
        renamed = root / "renamed.txt"
        dangling = root / "dangling.txt"
        original.write_bytes(b"fictional record A\n")
        os.link(original, alias)
        shutil.copyfile(original, copy)
        pointer.symlink_to("original.txt")
        dangling.symlink_to("missing.txt")
        captured_id = identity(original)
        check("nonzero inode in this fixture", captured_id[1] != 0)
        check("hard-link path has the same device/inode", identity(alias) == captured_id)
        check("hard-link count equals two", original.stat().st_nlink == alias.stat().st_nlink == 2)
        check("both hard-link names resolve to the same file", os.path.samefile(original, alias))
        check("byte-identical independent copy has equal digest", digest(original) == digest(copy))
        check("equal digest does not imply equal file identity", not os.path.samefile(original, copy))
        check("following symlink yields target identity", identity(pointer) == captured_id)
        check("not following symlink identifies symlink itself",
              stat.S_ISLNK(pointer.lstat().st_mode) and identity(pointer, False) != captured_id)
        check("dangling symlink still has a directory entry", stat.S_ISLNK(dangling.lstat().st_mode))
        alias.write_bytes(b"fictional record B\n")
        check("alias modification visible at original", original.read_bytes() == b"fictional record B\n")
        check("independent copy unchanged", copy.read_bytes() == b"fictional record A\n")
        original.rename(renamed)
        check("renamed path retains identity while old path resolves no target",
              identity(renamed) == captured_id and not original.exists() and not pointer.exists())
    print(f"{n}/{n} closed fixture checks passed")


if __name__ == "__main__":
    run()
