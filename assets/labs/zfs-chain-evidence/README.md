# OpenZFS send-stream evidence: snapshot identity, incremental chains and recovery acceptance — closed synthetic exercise

Companion canonical article: https://forensics.wirewalk.com/writing/openzfs-send-stream-chain-provenance-evidence/
Fixture version: 1.0 (2027-01-01). CPython 3.12.16. No inputs, device paths or network access. The script is limited to the fixed invented observations in its source; inspect it before executing in a disposable directory.

Run `python3 review.py` and compare stdout byte for byte with `results.txt`. 8 closed manifest-chain assertions; no native OpenZFS stream or recovery operation. The author's two local runs and the managing editor's independent repeat produced the recorded output. A matching result is narrow fixture evidence, not validation of a native system or claim of field performance.

SHA-256:
- review.py: 3d53b67e969582d01db88e20a42dea0783dcba376b2c199f570a7e8c23da7c7d
- results.txt: 42e56939029e52364d993109baaed49a9954c2f6e186265dcbd5892ffdd24bf6

Read the companion article for specific assumptions, negative controls, provenance and limitations. No live systems or real evidence are needed.
