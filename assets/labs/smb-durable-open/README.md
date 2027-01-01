# SMB 3 durable-open evidence: distinguish transport loss, reconnection and file close — closed teaching fixture

This small Python 3.12.16 program checks 13 fixed known-answer classifications on wholly invented records. It opens no input files, does not access a network and makes no changes to the host or external systems. It is a classroom reasoning exercise, not a native parser, forensic acquisition utility, compliance test, or benchmark.

## Reproduction

Download these four files into a disposable directory. Read the script before running. From that directory:

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

Compare the printed lines with observed-run.txt. SHA-256 covers the supplied bytes, not real-world authenticity. No administrative rights or third-party dependencies are required. Deleting the disposable directory after use leaves no service changes.

Scope limitation: No SMB connections, packets, packet decoding, file handles, storage, authentication, reconnect behavior, persistence or performance tested.
