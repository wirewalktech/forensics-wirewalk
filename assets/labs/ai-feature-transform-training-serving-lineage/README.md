# Closed synthetic teaching exercise

Use a disposable, authorized offline teaching directory. This bundle contains only
invented material, no actual case or production records. No external dependencies,
network activity, user-provided inputs, model execution or target access are used.
The script is a limited known-answer check over its own classroom examples, not a
general-purpose forensic tool or security benchmark.

With CPython 3.12 (recorded: 3.12.16), run:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare stdout with observations.txt. The version line identifies the local
Python runtime and may differ in another environment. Do not use the fixture to
ingest client materials. Record deviations and preserve original bundle files.
