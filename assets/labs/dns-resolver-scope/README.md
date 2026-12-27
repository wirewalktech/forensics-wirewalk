# DNS resolver observation-scope fixture

The JSON is a small synthetic teaching model using names under the reserved `.test` domain. Its rows are invented normalized records, not BIND logs or dnstap data. No network service is started or queried. The script reads only its neighboring fixture; it sends no data and writes nothing.

Place both files in one isolated training directory and inspect them. Run on Python 3.12:

```sh
python3 --version
python3 review_dns_scope.py
```

The script checks 14 known answers and confirms the fixture bytes are unchanged. The metadata flags are supplied as assumptions of the exercise, never inferred from log silence. Duplicate recorded rows are counted as rows, not unique queries. This verifier is intentionally narrow and does not parse real DNS logs or test DNS infrastructure, clocks, packet coverage, identity mapping or ingestion completeness.
