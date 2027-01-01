"""Disposable synthetic file comparison; only creates files in a temporary directory."""
import errno
import hashlib
import os
from pathlib import Path
import platform
import sys
import tempfile

SIZE = 1024 * 1024
PREFIX = b"HEAD"
SUFFIX = b"TAIL"


def write_fixture(path, sparse):
    with open(path, "xb") as f:
        f.write(PREFIX)
        if sparse:
            f.seek(SIZE - len(SUFFIX))
        else:
            f.write(bytes(SIZE - len(PREFIX) - len(SUFFIX)))
        f.write(SUFFIX)
        f.flush()
        os.fsync(f.fileno())


def observe(path):
    with open(path, "rb") as f:
        metadata = os.fstat(f.fileno())
        content = f.read()
        offsets = {}
        for name in ("SEEK_DATA", "SEEK_HOLE"):
            mode = getattr(os, name, None)
            try:
                offsets[name] = os.lseek(f.fileno(), 0, mode) if mode is not None else "unsupported"
            except OSError as e:
                offsets[name] = errno.errorcode.get(e.errno, type(e).__name__)
        return metadata, content, offsets


def main():
    print(f"Python {platform.python_version()} on {platform.system()} {platform.release()}")
    with tempfile.TemporaryDirectory(prefix="ww-sparse-") as directory:
        dense, sparse = (Path(directory) / name for name in ("dense.bin", "sparse.bin"))
        write_fixture(dense, False)
        write_fixture(sparse, True)
        d, db, do = observe(dense)
        s, sb, so = observe(sparse)
        dh, sh = hashlib.sha256(db).hexdigest(), hashlib.sha256(sb).hexdigest()
        checks = [
            ("dense logical size", d.st_size == SIZE),
            ("sparse logical size", s.st_size == SIZE),
            ("dense complete byte stream", db == PREFIX + bytes(SIZE - 8) + SUFFIX),
            ("sparse complete byte stream", sb == PREFIX + bytes(SIZE - 8) + SUFFIX),
            ("logical SHA-256 equality", dh == sh),
            ("distinct file object identities", (d.st_dev, d.st_ino) != (s.st_dev, s.st_ino)),
        ]
        for label, passed in checks:
            if not passed:
                raise AssertionError(label)
            print(f"PASS {label}")
        print("logical SHA-256", dh)
        print("dense st_blocks", getattr(d, "st_blocks", "unavailable"), "offset report", do)
        print("sparse st_blocks", getattr(s, "st_blocks", "unavailable"), "offset report", so)
        print(f"{len(checks)} known-answer checks; allocation observations are not assertions")


if __name__ == "__main__":
    main()
