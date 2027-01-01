# Closed GCS identity and state comparison worksheet

These records are invented labels and decimal strings, not Cloud Storage API responses or recovered files. The program compares a fixed set of complete records. It does not connect to a network, use a cloud SDK, access credentials, accept input, modify an object, verify any object bytes or emulate a service. Save all four companion files in a disposable training directory. Review the code, verify the manifest with an independent local hash tool, then run:

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
python3 -I lab.py
```

Compare both outputs against observations.txt; the first line may legitimately differ if using a different Python version. The twelve tests check scoped tuple equality, metadata revisions, record state mismatch and exact identifier preservation, including adjacent large decimal strings. A passing result is not proof of native GCS restoration, retention, precondition behavior, collection completeness, byte identity, ownership or logging. Delete only the disposable lab directory when finished.
