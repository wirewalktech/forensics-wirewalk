# PostgreSQL snapshot scope receipts

The fixed rows describe hypothetical PostgreSQL extraction receipts, not PostgreSQL transaction results, snapshots or IDs. A documented import is explicitly an input assumption; the program does not verify it. It does not start a database, read files, run SQL, inspect credentials, or model all transaction semantics.

Save the four companion files in a new disposable local teaching directory. Inspect the entire small script, then verify the listed hashes and reproduce the output. Python standard library, CPython 3.12.16 tested.

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

The captured stdout is in observations.txt. There are 14 fixed known-answer checks. The added same-statement isolation and snapshot disagreement controls must report review states even when assigned statement labels match. No input is accepted; the program uses fixed generated objects only, changes no system setting, uses no real evidence and requires no cleanup outside this teaching directory. Do not repurpose it as a production forensic parser or security control.
