# iOS crash-record identity and interpretation worksheet

Original Wirewalk classroom fixture, version 1.0. All data is invented and embedded in the read-only script. Only Python's standard library is needed. Copy these four files into a disposable offline directory. Confirm the integrity of the three listed files, then run the checker:

```sh
sha256sum -c SHA256SUMS
python check.py
```

Compare with results.txt. The recorded run used Python 3.12.16. This is a closed known-answer exercise, not a benchmark or a validated collection tool. No arguments or live devices are necessary. Delete only your disposable classroom working directory to clean up.

This deliberately closed model tests canonical UUID comparison, explicit architecture matching, offset-aware timestamp subtraction and three selected note labels. Labels are normalized fictional fields, not actual crash report lines. No native report parsing, symbol lookup, code execution, device access or clock validation. A candidate UUID and architecture match is not proof of correct symbolication or cause.
