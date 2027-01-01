# Classroom exercise: ai-cyclonedx-mlbom-dataset-reference-evidence

Tiny projected local graph of fictional model and dataset component references. Not a complete CycloneDX file or validator. Does not resolve external links, inline datasets, actual component bytes, schema, or signatures. Nine known-answer cases.

Executed environment: CPython 3.12.16 standard library. Two local isolated Python runs returned byte-identical output and no stderr. Inspect the code before running in a disposable offline directory; use only an already-approved local runtime. Do not use client records or production data.

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

Compare the captured stdout with observations.txt; no performance claims or inference from a real deployment. The manifest records the exact downloaded files, not their issuer's identity or authorization.
