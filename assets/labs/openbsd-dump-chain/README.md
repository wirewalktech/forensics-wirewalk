# OpenBSD dump archives: qualify incremental coverage, volume receipts and file listings — classroom companion

The archive rows are invented tuples with explicit predecessor identity and expected volume positions. All content-receipt Booleans are fictional stipulations, not an assertion that extracted bytes were hashed. No archive or filesystem is read.

Requires Python 3; executed using CPython 3.12.16 in an isolated local directory. No network, production devices, client data, privileged operation, or native vendor system. The code uses fixed invented values, no command-line options and no external input.

Run from the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare output with observations.txt. The expected outcomes are stipulated known answers for the closed model, not vendor conformance or proof of evidence completeness. Review the article for the documented applicability and limitations.
