# DICOM File Meta worksheet review

This offline, fixed six-row Python 3 exercise compares explicitly fictional metadata receipts and supplied digest-comparison booleans. It does not contain medical images or records, check a digest, parse or generate a DICOM file, decode pixels, or check a file against the DICOM standard. Do not modify it to accept documents or patient data. Run in a disposable directory after reviewing the script and comparing manifest digests:

    python3 check_receipts.py

Six closed known-answer rows compare instance identifiers, declared and recorded decoder transfer syntax and reported byte-comparison status independently. The first output line may vary with Python release. Recorded execution is not a diagnostic, clinical or interoperability test.
