# FreeBSD boot environment and dataset scope worksheet

Original Wirewalk classroom fixture, version 1.0. All data is invented and embedded in the read-only script. Only Python's standard library is needed. Copy these four files into a disposable offline directory. Confirm the integrity of the three listed files, then run the checker:

```sh
sha256sum -c SHA256SUMS
python check.py
```

Compare with results.txt. The recorded run used Python 3.12.16. This is a closed known-answer exercise, not a benchmark or a validated collection tool. No arguments or live devices are necessary. Delete only your disposable classroom working directory to clean up.

Checks only simplified Active flags and longest component-wise mountpoint selection in a closed fictional lexical path map. Not a ZFS parser, mount procedure, resolver of symlinks or nullfs overlays, or boot test. Actual snapshots, datasets, mount identity and boot state require authorized native evidence.
