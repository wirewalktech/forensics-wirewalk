# NTFS reference-identity teaching fixture

This closed Python 3 script models a conservative same-capture, same-volume
reference join inspired by Microsoft's NTFS 3.0/3.1 documentation. It only
interprets deliberately supplied eight-byte literals as the documented low
32 bits, next 16 bits, and 16-bit sequence tag; the target rows are fictional,
already interpreted teaching metadata. It does not parse MFT record segments,
validate update sequence arrays, inspect file contents, acquire evidence, use
Windows APIs, or open any file/device/network source. It performs no writes.

Download the script into an isolated empty directory, inspect it, and run:

    python3 --version
    uname -srm
    python3 check_reference_identity.py

The observed transcript is from CPython 3.12.16, Linux 6.18.64 x86_64 on
2026-12-29. All 16 known answers passed twice in fresh processes and the
outputs matched exactly. No Windows/NTFS implementation or forensic tool was
tested. The host kernel version identifies the test environment only.

The cases cover scope, invalid field width, reserved sequence zero, mismatch,
ambiguous target, structural-validation prerequisite, in-use and base-record
prerequisites, preservation of the complete 48-bit segment number, and
isolation of records from other volumes. These are expected policy outcomes,
not measured prevalence or accuracy on actual evidence. A positive result
means only reference consistency under the fixture's declared assumptions.

Source documentation checked 2026-12-29:
- https://learn.microsoft.com/en-us/windows/win32/devnotes/mft-segment-reference
- https://learn.microsoft.com/en-us/windows/win32/devnotes/file-record-segment-header
- https://learn.microsoft.com/en-us/windows/win32/devnotes/master-file-table

Observed script SHA-256:
`50f56ec2eb48eee23ec7d7f012823ce682d5a489504966a227bbb359de3941de`

Observed transcript SHA-256:
`d6f9271f0eea9ad34b16e1f67056684da3f08d86e094c6e8b93ce4bfc3ec8c5d`
