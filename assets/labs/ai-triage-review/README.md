# D12-LAB-01 — AI triage source-pointer review

These files contain entirely editorially constructed identity and backup training records,
not real logs, confidential data, production access or actual model output. All dates and
record values are synthetic. No AI service, account, network connection, credentials or
specialist software is needed.

1. Save the JSON files, CSV worksheet and Python script together in a new training directory.
2. Optionally download SHA256SUMS and compare each file to the listed SHA-256 digest.
   On a system with GNU coreutils, run `sha256sum -c SHA256SUMS` after also downloading
   verification.txt. This checks the supplied file bytes, not their truth.
3. Read records.json and candidates.json as text. Complete a disposable copy of the review
   worksheet manually; use the article's answer key after making your own decisions.
4. Optional: run `python3 verify_pointers.py` in the training directory. It reads the two
   supplied fixture files and prints whether every named pointer resolves. The script
   deliberately reports candidate C03 as unresolved; this is not an exception.
5. Compare with verification.txt. A RESOLVED candidate is not necessarily supported by
   the source. Complete the semantic review manually.

Local validation: CPython 3.12.16 on Linux x86_64, December 25, 2026; the pointer resolver
produced byte-identical console output twice. The test is limited to this fixture and
does not validate model behavior, parser robustness, completeness, or forensic conclusions.
Delete the isolated training directory when finished if it is no longer needed.
