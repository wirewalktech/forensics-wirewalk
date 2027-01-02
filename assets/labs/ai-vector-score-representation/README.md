# AI retrieval evidence: preserve vector normalization, score semantics and row identity

Native CPython 3.12.16, NumPy 2.3.5 and scikit-learn 1.8.0. Fixed two-coordinate arrays compare cosine similarity, inner product and normalization. Expected 12 checks; no real documents, embedding model, vector database or retrieval benchmark.

Use a disposable approved local teaching directory, with the tested dependencies already installed. Read the script and verify the files before running.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare stdout with observations.txt. The transcript was reproduced identically in two local executions. No input files, user-provided arguments, external data, credentials, production access, network traffic or persistent changes. A mismatch warrants investigating a separate copy; it is not evidence of a real-world security failure. Remove the teaching directory when done. Manifest covers README.md, lab.py and observations.txt, not itself.
