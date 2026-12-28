# ext4 inode timestamp field validation lab

An original standard-library Python program constructs exactly 18 synthetic byte arrays in memory. It interprets a limited set of documented ext4 timestamp fields and compares literal known answers. No input pathname or device can be supplied; no filesystem, disk image, production system or forensic acquisition is read or modified. The arrays are not complete, usable ext4 inodes or an image.

Copy the Python script into a fresh local training directory. Review it before running:

```sh
python3 --version
uname -srm
python3 check_inode_times.py
```

The official layout reference is [Linux kernel 6.12: inode structure and timestamps](https://docs.kernel.org/6.12/filesystems/ext4/inodes.html). The exact environment and run transcript are in [observed-run.txt](observed-run.txt), captured December 28, 2026.

The script accepts only the no-argument exercise, uses 128- and 256-byte records, checks the per-record extra-field span against declared size, rejects extended-attribute value inodes, distinguishes absent extension fields from zero values, and rejects an out-of-range nanosecond value. It reports seconds and nanoseconds separately. The test cases cover nonnegative and negative signed values, a 2038 rollover case, a larger epoch extension, partially available fields, rejection of malformed spans, and refusal to interpret deletion/orphan-list fields. It does not implement filesystem discovery, inode checksums, allocation checks, journal interpretation, tool validation, evidence collection or mutation.

The transcript demonstrates only comparisons of the fixed synthetic known answers under the recorded Python interpreter. A qualified examiner must establish actual image integrity, filesystem geometry, features, acquisition state, record identity, checksums where applicable, supported tool version and independently tested interpretation before analyzing an authorized real working copy.
