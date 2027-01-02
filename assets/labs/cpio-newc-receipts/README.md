# Linux initramfs CPIO evidence: distinguish member bytes, padding and hard-link groups — classroom companion

Generated in-memory ordinary CPIO records and ASCII payloads are used to distinguish data lengths, alignment, additive checks and candidate linked entries. The inventory is intentionally not a general parser or extractor; no files are extracted and no image is booted.

Requires Python 3; executed using CPython 3.12.16 locally. No external dependencies, real evidence, native vendor system, credentials, production devices, network or privileged operation. The script accepts no external input. Run it only in a disposable local educational directory.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare the program's output against observations.txt. These are known-answer checks for a narrow synthetic classroom model, not an empirical benchmark or a general-purpose evidence parser. The article explains the documented source applicability and limitations. The companion creates no persistent artifacts; remove only the downloaded disposable copy when finished.
