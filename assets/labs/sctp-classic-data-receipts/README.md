# SCTP DATA evidence: distinguish transmission fragments, stream messages and captured metadata coverage

CPython 3.12.16. Thirteen fixed receipts representing narrow classic ordered SCTP DATA fragment metadata, not bytes. No wrap, reset, unordered messages, interleaving, packets, decoders or sockets. Expected 13 checks.

Use a disposable approved local teaching directory, with the tested dependencies already installed. Read the script and verify the files before running.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare stdout with observations.txt. The transcript was reproduced identically in two local executions. No input files, user-provided arguments, external data, credentials, production access, network traffic or persistent changes. A mismatch warrants investigating a separate copy; it is not evidence of a real-world security failure. Remove the teaching directory when done. Manifest covers README.md, lab.py and observations.txt, not itself.
