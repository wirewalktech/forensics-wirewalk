# Forensics classroom worksheet

Synthetic ordinary 1-KiB ext4-like leaf record boundaries; no raw filesystem, encrypted/casefold extension, index validation, native checksum or recovery. 14 assertions.

Requires Python 3 standard library; author executed with CPython 3.12.16. Download all four companion files to a disposable teaching directory. Inspect `lab.py`, verify the file manifest with `sha256sum -c SHA256SUMS` (or equivalent), then run `python3 lab.py`. Compare with `observations.txt`. No input files or elevated permissions. No real or confidential evidence.

The manifest covers this README, the script and observations. It establishes byte consistency with this file list, not authorship or external evidence authenticity.
