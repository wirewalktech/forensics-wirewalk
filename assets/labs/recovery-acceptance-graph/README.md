# Recovery acceptance graph exercise — version 1.0

A Wirewalk Forensics Editorial teaching fixture with four invented service
labels and eleven predetermined result mappings. No file paths, network calls,
credentials, external input, cloud or backup software are used. It performs
no restore operation or infrastructure change. The word "eligible" means
only that the supplied abstract record and listed prerequisites satisfy the
toy gate. It is not a service authorization or proof of actual readiness.

Run in an isolated scratch folder with CPython 3.12:

```sh
python3 review_graph.py
```

All test cases are closed constants in the script. It compares each complete
result mapping with a separately specified expected mapping and reports a
failure via AssertionError. No runtime dependencies outside Python's standard
library. No actual system, performance, recovery-time or AI output is tested.
A fixed, independently defined inventory and edge check detects changes to the
known graph but does not discover omitted real dependencies or validate
the truth of supplied evidence statuses. Real deployment is outside scope.
See verification.txt for two identical local executions and SHA-256 of the
script and this README.
