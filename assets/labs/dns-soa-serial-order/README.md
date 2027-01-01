# Dns soa serial order

The script compares invented integers under RFC 1982's 32-bit serial ordering; its cycle check is an intentional illustration of why arbitrary serials must not be globally sorted. It is not a DNS server/client or zone parser. All samples are fictional and from no actual domain.

Run only this fixed fixture in a disposable local directory. Python 3.12 standard library; no arguments, networks, credentials, or service changes.

`sha256sum --check SHA256SUMS` verifies the three supplied files. `python3 check.py` repeats the known-answer cases. Compare output with observed-run.txt. The recorded result describes this synthetic model, not native-product validation.
