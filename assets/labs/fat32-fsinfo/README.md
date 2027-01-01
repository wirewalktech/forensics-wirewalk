# FAT32 advisory field classroom model

This is a closed in-memory worksheet using explicitly fabricated fields, a
512-byte field buffer and a list of 70,002 FAT-like words. It is not a complete
FAT32 volume, driver-validation emulation, image parser or repair tool. Exact
count refers only to the selected modeled entries, not files or recoverable
data. No parameters, no input files or devices, no network. Require Python 3.12
or record actual version. Run sha256sum -c SHA256SUMS (or use a suitable local
SHA-256 utility), then python3 lab.py. Compare output; run twice. Never apply
this exercise or the functions to an actual device or case image.
