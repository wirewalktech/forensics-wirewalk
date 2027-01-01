# Postgresql timeline ancestry

Normalized fictional timeline ancestry with child/parent and fork-position edges; no PostgreSQL binary, history file, archive or server. The fixture's half-open intervals are stipulated classroom coordinate labels, not WAL replay record validity or segment selection. A position admitted by this model matches declared ancestry only; it cannot establish presence, integrity, checkpoint compatibility, actual replay, or authenticated cluster identity.

Run only this fixed fixture in a disposable local directory. Python 3.12 standard library; no arguments, networks, credentials, or service changes.

`sha256sum --check SHA256SUMS` verifies the three supplied files. `python3 check.py` repeats the known-answer cases. Compare output with observed-run.txt. The recorded result describes this synthetic model, not native-product validation.
