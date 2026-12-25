#!/usr/bin/env python3
"""Check only images constructed in two temporary synthetic lab directories."""
import hashlib
import pathlib
import re
import subprocess
import tempfile
import sys
from make_fixture import generate

EXPECTED_DISK = "81063699a8067a0b6440fba60a8cc88c2d38c8a4048a0d23ceac20247dc9d392"
EXPECTED_PARTITION = "fb4b4219968277ec7ee3cad4c8e08929994b48dda0b2849444a4e8170416ec97"


def run(*args, expected_exit=0):
    proc = subprocess.run(args, check=False, capture_output=True, text=True)
    print("$ " + " ".join(args))
    print(proc.stdout + proc.stderr, end="")
    print("exit=" + str(proc.returncode))
    assert proc.returncode == expected_exit, (args, proc.returncode)
    return proc.stdout, proc.stderr


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    with tempfile.TemporaryDirectory(prefix="ww-mbr-fixture-") as tmp:
        a, b = pathlib.Path(tmp) / "first", pathlib.Path(tmp) / "second"
        generate(a)
        generate(b)
        disk_path, part_path = a / "synthetic.img", a / "partition.img"
        disk, part = disk_path.read_bytes(), part_path.read_bytes()
        assert len(disk) == 4194304 and len(part) == 2097152
        assert digest(disk_path) == EXPECTED_DISK and digest(part_path) == EXPECTED_PARTITION
        assert disk[1048576:3145728] == part
        assert disk == (b / "synthetic.img").read_bytes()
        assert part == (b / "partition.img").read_bytes()
        print("PASS: deterministic image bytes and exact partition slice")

        run("mmls", "-V")
        raw_info, _ = run("img_stat", "-i", "raw", "-b", "512", str(disk_path))
        assert "Size in bytes: 4194304" in raw_info
        assert re.search(r"Sector size:\s+512", raw_info)
        listing, _ = run("mmls", "-i", "raw", "-b", "512", str(disk_path))
        assert "Units are in 512-byte sectors" in listing
        assert re.search(r"0000002048\s+0000006143\s+0000004096\s+DOS FAT12", listing)
        print("PASS: raw image and partition geometry")

        whole_type, _ = run("fsstat", "-i", "raw", "-b", "512", "-o", "2048", "-t", str(disk_path))
        part_type, _ = run("fsstat", "-i", "raw", "-b", "512", "-o", "0", "-t", str(part_path))
        assert whole_type.strip() == part_type.strip() == "fat12"
        fs_info, _ = run("fsstat", "-i", "raw", "-b", "512", "-o", "2048", str(disk_path))
        assert "Total Range: 0 - 4095" in fs_info
        assert "Sector Size: 512" in fs_info and "Cluster Size: 512" in fs_info
        names, _ = run("fls", "-i", "raw", "-b", "512", "-o", "2048", "-u", str(disk_path))
        assert re.search(r"r/r\s+3:\s+KNOWN\.TXT", names)
        print("PASS: file system identification, range and allocated name")

        for offset, sector in (("0", "512"), ("1048576", "512"), ("2048", "4096")):
            _, err = run("fsstat", "-i", "raw", "-b", sector, "-o", offset, "-t",
                         str(disk_path), expected_exit=1)
            assert err.strip()
        print("PASS: wrong image origin, byte/sector confusion and wrong sector size rejected")

        assert digest(disk_path) == EXPECTED_DISK and digest(part_path) == EXPECTED_PARTITION
        print("PASS: both source fixture hashes unchanged")
        print("Validation covers only this generated fixture with the installed TSK build.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization; fixture assertions are required")
    if len(sys.argv) != 1:
        raise SystemExit("No arguments accepted; verifier generates its own fixture")
    verify()
