# Classroom exercise: ai-missing-indicator-fit-transform-coverage-evidence

Actual native MissingIndicator fit/transform on tiny synthetic dense NumPy arrays in a local already provisioned runtime. Ten assertions on expected mask values, column indices, shapes, error behavior and sums. No classifier, real telemetry or external imports/downloads.

Executed environment: CPython 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. Two local isolated Python runs returned byte-identical output and no stderr. Inspect the code before running in a disposable offline directory; use only an already-approved local runtime. Do not use client records or production data.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

Compare the captured stdout with observations.txt; no performance claims or inference from a real deployment. The manifest records the exact downloaded files, not their issuer's identity or authorization.
