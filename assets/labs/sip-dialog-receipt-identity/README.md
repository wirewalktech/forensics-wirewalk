# SIP dialogue receipt identity

The exercise compares two local dialog identity receipts at an already established observation pair. It contains no SIP transactions, telephone numbers, live endpoint details, routing, call setup, media or unauthorized collection. Reported state is not independently validated by matching values.

Save the four companion files in a new disposable local teaching directory. Inspect the entire small script, then verify the listed hashes and reproduce the output. Python standard library, CPython 3.12.16 tested.

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

The captured stdout is in observations.txt. No input is accepted; the program uses fixed generated objects only, changes no system setting, uses no real evidence and requires no cleanup outside this teaching directory. Do not repurpose it as a production forensic parser or security control.
