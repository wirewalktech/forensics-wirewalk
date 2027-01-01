# Closed classroom fixture v1.0

Creates an in-memory SQLite database with invented strings. It deliberately creates an inconsistent FTS5 index and then synchronizes only this disposable database. Native SQLite 3.55.0/CPython 3.12.16 output is recorded. Never reuse write-shaped fixture SQL on evidence or production. Script takes no arguments and has no network access.

Copy the four companion files into an empty disposable directory. Inspect the
script. Verify SHA256SUMS against all three listed files using a locally trusted
SHA-256 tool; the checksum list is not itself an independent signature. Run
`python3 fts_review.py` without arguments and compare the output and version to
observed-run.txt. Any difference must be recorded rather than hidden. No
production or case data is part of the exercise. The script's only test inputs
are embedded inert fictional values.
