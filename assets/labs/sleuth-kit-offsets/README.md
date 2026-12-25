# Disk-image and partition offsets lab

This offline, deterministic lab uses generated FAT12 and MBR structures with one artificial allocated file, `KNOWN.TXT`. It must not be used on a real disk or case image. No network, device, privileged operations, mount, filesystem repair or writes to existing files are required.

## Scope and dependencies

- Python 3.12 (test: CPython 3.12.16 on Linux x86_64).
- A maintained local installation of The Sleuth Kit with the four commands `mmls`, `img_stat`, `fsstat`, `fls` on PATH (test: Debian trixie 4.12.1+dfsg-3 amd64, local unpacked binaries/libraries). Obtain tools from an approved package repository and independently verify integrity. Do not use an older version on untrusted case inputs simply to match this fixture.
- Read both scripts before running them, in a dedicated local training directory.

The release-pinned manuals are at <https://github.com/sleuthkit/sleuthkit/tree/sleuthkit-4.12.1/man>. Reference partition structure: UEFI 2.11 chapter 5, <https://uefi.org/specs/UEFI/2.11/05_GUID_Partition_Table_Format.html>.

## Run

Save `make_fixture.py` and `verify_fixture.py` in the same directory.

```sh
python3 make_fixture.py lab-output
mmls -V
img_stat -i raw -b 512 lab-output/synthetic.img
mmls -i raw -b 512 lab-output/synthetic.img
fsstat -i raw -b 512 -o 2048 lab-output/synthetic.img
fls -i raw -b 512 -o 2048 -u lab-output/synthetic.img
fsstat -i raw -b 512 -o 0 -t lab-output/partition.img
python3 verify_fixture.py
sha256sum lab-output/*.img
```

The second script rejects arguments and optimized Python execution, then creates its own new temporary directories and cleans them at completion. It asserts fixed hashes, byte-for-byte inclusion of the volume at the intended disk offset, volume and file-system geometry, a known file name, three expected error results from the specified tool build, and unchanged fixture hashes after examining them. A different TSK version or localization may produce different display labels/errors; review differences, do not silently alter expected outcomes.

Measured expected SHA-256 values:

- synthetic.img: `81063699a8067a0b6440fba60a8cc88c2d38c8a4048a0d23ceac20247dc9d392`
- partition.img: `fb4b4219968277ec7ee3cad4c8e08929994b48dda0b2849444a4e8170416ec97`

See captured execution in `verification.txt`. That output covers only the generated simple MBR/FAT12 fixture, not real media, GPT, other file systems, encrypted or layered storage, recovery, complete acquisition, performance or parser robustness. The synthetic volume was intentionally not made bootable and must never be booted or mounted. Delete only the newly generated lab files after checking the directory path, if you no longer need them.
