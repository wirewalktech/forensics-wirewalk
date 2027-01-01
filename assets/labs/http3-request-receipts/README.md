# Http3 request receipts

Sixteen predetermined invented normalized HTTP/3 receipts. Stream identifiers here use client-initiated bidirectional positions as specified by QUIC; the classifier assumes that the receipt has already been validated and attributed. The application commit receipt and its linkage flag are separate synthetic evidence, not deduced from an error code. The rejection-and-complete-response case is a stipulated normalized receipt inconsistency requiring review, not proof that a native implementation violated the protocol. An unlinked commit receipt cannot establish a contradiction. No HTTP/3 stack, parser, packet decryption, service, client, request replay or network connection is present.

Run only this fixed fixture in a disposable local directory. Python 3.12 standard library; no arguments, networks, credentials, or service changes.

`sha256sum --check SHA256SUMS` verifies the three supplied files. `python3 check.py` repeats the known-answer cases. Compare output with observed-run.txt. The recorded result describes this synthetic model, not native-product validation.
