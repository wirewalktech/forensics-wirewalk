# Sparse and densely written file representations

This closed demonstration creates two one-mebibyte regular files only within a
new Python temporary directory, reads them, compares logical bytes and reports
metadata. No path parameters, mounts, device reads or network. Run as an
ordinary user, only in a disposable classroom environment; approximately 2 MiB
logical data is created and removed when the temporary context exits. Retain
the output separately if desired. Require Python 3.12, or record any different
runtime. Use sha256sum -c SHA256SUMS (or equivalent) before execution. Run
python3 lab.py twice; logical assertions are fixed, st_blocks and SEEK offsets
may vary or be unavailable due to filesystem behavior, and should not be
treated as pass/fail. Record actual OS, filesystem and runtime if comparing
outputs. Never use this script on actual evidence.
