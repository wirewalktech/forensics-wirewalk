# Classroom exercise: ai-mlflow-registry-alias-resolution-evidence

Closed fictional MLflow approval/resolution/worker receipt comparison. No MLflow package or network required or used. The record identity and authentication premise is stipulated. Hashes stand for invented byte receipts, not actual model files. Eleven assertions on literal records.

Executed environment: CPython 3.12.16 standard library. Two local isolated Python runs returned byte-identical output and no stderr. Inspect the code before running in a disposable offline directory; use only an already-approved local runtime. Do not use client records or production data.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

Compare the captured stdout with observations.txt; no performance claims or inference from a real deployment. The manifest records the exact downloaded files, not their issuer's identity or authorization.
