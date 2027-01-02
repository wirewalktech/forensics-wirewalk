# Radiotap bounded prefix checks

This is a native Python struct decode of generated metadata prefixes, not live traffic, a validated radiotap parser, a complete 802.11 frame or a receiver calibration. Bit 31 and every field other than 1, 3 and 5 are deliberately unsupported; the exercise stops rather than guessing. Strict header-tail and field-boundary handling are classroom rules.

Save the four companion files in a new disposable local teaching directory. Inspect the entire small script, then verify the listed hashes and reproduce the output. Python standard library, CPython 3.12.16 tested.

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

The captured stdout is in observations.txt. No input is accepted; the program uses fixed generated objects only, changes no system setting, uses no real evidence and requires no cleanup outside this teaching directory. Do not repurpose it as a production forensic parser or security control.
