# QCOW2 disk evidence: distinguish explicit zero, inherited data and incomplete logical coverage — classroom companion

The rows use invented logical offsets and fictional reported depth/zero/data indicators. The extent check reports coverage of a fixed requested span; the region check assumes a separately stipulated set of verified depth dependencies. No real image or QEMU execution is involved.

Requires Python 3; executed using CPython 3.12.16 in an isolated local directory. No network, production devices, client data, privileged operation, or native vendor system. The code uses fixed invented values, no command-line options and no external input.

Run from the downloaded companion directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare output with observations.txt. The expected outcomes are stipulated known answers for the closed model, not vendor conformance or proof of evidence completeness. Review the article for the documented applicability and limitations.
