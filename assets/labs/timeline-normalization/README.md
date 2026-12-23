# Timeline normalization lab

Version 1.0.0. Original Wirewalk educational fixture and local transformation. Reviewed and executed December 23, 2026 with CPython 3.12.16 on Linux. No production or client records are included.

## Files

- `synthetic-events.csv`: 13 invented records, including deliberately unsupported values.
- `normalize_timeline.py`: local standard-library transformation, no network or collection operations.
- `test_normalize_timeline.py`: nine failure-focused functional checks.
- `run-observed/`: actual captured normalized output, quarantine output and manifest.
- `verification.txt`: captured Python version and test output.

## Run

Inspect the code and CSV, then in a fresh local working folder:

```console
python3 --version
python3 normalize_timeline.py synthetic-events.csv run-new
python3 -m unittest -v test_normalize_timeline.py
```

The output directory must not already exist. Do not run against an original evidentiary item. The educational workflow is for the supplied synthetic fixture or a separately authorized working copy after validation for that use.

Expected fixture counts, also observed in the published local run: 13 input records; 7 normalized; 6 quarantined. No clock correction. Every input record appears once in one output CSV, with its original fields preserved.

The accepted timestamp profile is `YYYY-MM-DDTHH:MM:SS[.1-6_digits](Z|+HH:MM|-HH:MM)`, except `-00:00`. This is a deliberate subset, not a complete ISO 8601 or RFC 3339 parser. `-00:00` is routed to review because RFC 3339 distinguishes a known UTC time with an unknown local offset from `Z`; it is not inherently an unknowable instant. More than six fractional digits are quarantined to avoid truncation.

The output uses six fractional positions for consistent display and separately retains the source fractional-digit count. Zero padding is not a claim of time accuracy. Equal UTC values retain all records and use original CSV record order for display only. No causal ordering is inferred.

Schema failure (duplicate IDs, bad header, malformed record width) stops before creating the output directory. An existing output path is never overwritten. I/O failure may leave a partial new directory; treat it as incomplete and choose a fresh directory after fixing the cause.

Input and CSV output SHA-256 digests identify bytes for reproducibility; they do not establish truth, source authenticity, clock accuracy or legal admissibility.

This small in-memory exercise is not a production forensic suite or performance benchmark. Windows/macOS execution was not performed. No installation, privilege elevation, service changes or rollback of system settings is required. Remove only your own generated lab output after review, retaining the original files as needed.
