# Wirewalk fixture preflight — WW-F-UTIL-001, version 1.0

**Purpose:** independently verify the file bytes and exact listed membership of
one static, trusted, disposable classroom download directory with a
`SHA256SUMS` file. It does not execute any downloaded lab code, change files,
recurse into folders, or send network requests. It is not a forensic acquisition
or general-purpose evidence validator. Do not point it at client evidence,
production systems, arbitrary downloaded archives, or sensitive data.

## Use

1. Inspect the utility script and the lesson's own instructions. In a new
   disposable directory, save the **manifest and its listed members only** from
   the designated classroom lesson. Save the verifier script in a separate
   directory. If you intentionally save a non-listed README or your own notes
   alongside the listed files, keep a record of this distinction.
2. Start with a trusted static copy; no simultaneous writers. The path to the
   directory and its parent directories must be trusted. This utility checks
   file type before reading but is not hardened against a path being swapped
   between the check and opening it. It does not validate OS read-only mounts,
   disk write blocking, hard-link provenance or alternate data streams.
3. From the folder containing the verifier, run
   `python3 -B verify_fixture.py /path/to/classroom-downloads`.
   The verifier writes a JSON report to stdout only. No directory/file
   names outside the selected directory are intended as inputs. Keep the
   report outside the specimen directory if you save it.
4. Inspect all listed rows and any extra members; a status of unqualified
   does not automatically mean a digest mismatch. Retain the manifest and
   report, and resolve discrepancies without editing the source fixture to
   make a check pass.

Exit 0 means every listed member matched by SHA-256 and the visible
directory entries were exactly those members and SHA256SUMS. Exit 1 means at
least one manifest, membership, file-type or byte check was unqualified.
Exit 2 means an incorrect invocation. The JSON distinguishes missing,
mismatched and unreadable/disallowed members; unexpected entries are listed
by name, not read or recursively explored. Manifest errors stop before member
reads. No assertion is made about lab-code safety or execution.

## Narrow format and resource limits

The tool is deliberately narrower than GNU sha256sum: ASCII hex SHA-256,
exactly two spaces, then a single basename made of ASCII letters, digits,
dots, underscores or hyphens (starts with a letter/digit), LF or CRLF lines (the final valid row may lack a terminator; a bare terminal CR is rejected).
No subdirectories, dotfiles, escaped filenames, binary asterisk marker, empty
manifest, duplicate or case-fold-colliding names, or manifest self-entry.
It rejects symbolic links and nonregular listed files before reading bytes.
It uses a 128 KiB manifest limit, maximum 256 listed rows, 257 observed entries
and 32 MiB per member. These are classroom bounds, not filesystem capability
or performance claims. The tool has been exercised on Linux only. It does not
treat a name conflict as proof of intentional modification.

An otherwise matching manifest may omit a deliberately unlisted explanatory
document. Exact membership qualification is stricter than listed-byte
verification; neither establishes source authenticity, complete upstream
collection, custody, license or truth of a claim.

## Self-test

Keep the two Python files together in their own disposable training folder;
run `python3 -B test_verify_fixture.py`. The closed tests create and delete
only their own temporary manufactured files, and compare file contents before
and after each assessment. Re-run and compare stdout with observations.txt.
Version scope: CPython 3.12.16, Linux x86_64, January 1, 2027. The exercise
is not a performance benchmark, production security audit, concurrent-write
test or cross-platform qualification.

Implementation references reviewed Jan 1, 2027:
* Python 3.12 hashlib: https://docs.python.org/3.12/library/hashlib.html
* Python 3.12 pathlib: https://docs.python.org/3.12/library/pathlib.html
* Python 3.12 stat: https://docs.python.org/3.12/library/stat.html

Method background:
https://forensics.wirewalk.com/writing/sha256-file-manifest-verification/
and https://forensics.wirewalk.com/writing/laboratory/#fixture-preflight .
