# Closed educational fixture

This lab generates fixed tiny binary and XML property lists entirely in memory and checks native CPython 3.12.16 plistlib parser and serializer observations. It accepts no actual input, contacts no device or network and does not implement keyed archive graph resolution. A different version needs separate validation.

Read lab.py before running in a disposable local Python environment. Keep the four companion downloads together, verify the digest manifest with `sha256sum -c SHA256SUMS` (or another locally validated SHA-256 verifier), then run `python3 lab.py` and compare the output to observations.txt. Do not modify the script to take external paths or specimens. The supplied manifest lists the intended bundle bytes; it does not authenticate a producer or an acquisition. No production security or recovery assurance is made.
