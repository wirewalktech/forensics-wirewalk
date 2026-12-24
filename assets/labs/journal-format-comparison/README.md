# Journal format comparison — synthetic lab

This original Wirewalk Forensics Editorial resource accompanies the
[Linux systemd journal evidence guide](https://forensics.wirewalk.com/writing/systemd-journal-native-export-json-evidence/).
The Python file is supplied for educational, authorized local testing and
may be copied and modified with its provenance and synthetic-data warning
retained. No endpoint, client evidence, credentials, network listeners, or
system journal entries are used; generated native journal containers are
test artifacts, not originals from a host or an incident. Do not distribute
these as real evidence.

## Prerequisites and run

Use an isolated, non-production Linux environment with Python 3, a
distribution-supplied matching journalctl and systemd-journal-remote
(the latter may be separately packaged). Run unprivileged. No other Python
dependencies are required. Do not start or change any journal service.

    python3 journal_format_lab.py journal-format-output

Output must be a new, nonexistent local directory. Use --remote to name a
different distribution-provided executable path. The tool uses only explicit
local fixture, import, and derivative files. No network listener or source
collection is requested.

Tested 2026-12-24 on Linux with CPython 3.12.16 and Debian systemd 257
(257.13-1~deb13u1), with the compatible journal-remote package extracted in
the isolated lab rather than installed or started as a service. Both
systemd-journal-remote and its libmicrohttpd12t64 dependency were verified
against the matching Debian package download-page SHA-256 values before
extraction. No runtime packages are redistributed here.

## Known answers

The script creates three marked synthetic entries: ordinary fields, a
5,000-character ASCII field, and a repeated field plus four binary bytes.
It supplies fictional timestamps and a synthetic boot identifier for this
dataset. The script checks:

- Three records in each JSON view; the long field is null in default JSON
  but retained in the --all view, and an absent field remains absent.
- Repeated values and bytes [65, 0, 10, 66] survive both JSON views.
- The stream export has the full long field, repeated values and
  length-prefixed binary payload.
- Short text has three messages but not the custom field payloads.
- The synthetic input's SHA-256 is unchanged.

The actual synthetic input SHA-256 was
2e508cc9a514d601dc2032847fc5095742a26bd235dfdaa51e7856bb80d0d56f.
All 14 assertions passed twice, with identical reported summaries and
identical input bytes. An additional attempt to reuse an existing output
directory failed before creating any new data. Native-file binary hashes,
cursor and container identity can vary across runs: do not use byte-equality
of separately imported native journals as the acceptance criterion.

## Outputs and cleanup

synthetic-input.export: original generated fixture stream.
synthetic-import.journal: new native journal produced by importer.
import-stderr.txt, optional import-stdout.txt, verify.txt: actual local
tool reports. default.jsonl, all.jsonl, native-export.bin, review.txt:
four derivative representations. journalctl --verify checks native
consistency here, not authenticity through Forward Secure Sealing.

Keep these distinct. Native output may embed runtime-specific container
metadata; the lab does not publish or transmit it. Retain lab results only in
the approved workspace; remove the reviewed synthetic output directory when
no longer needed without using it to store any real case material.

Sources: [journalctl 257](https://www.freedesktop.org/software/systemd/man/257/journalctl.html),
[systemd-journal-remote 257](https://www.freedesktop.org/software/systemd/man/257/systemd-journal-remote.html),
[Journal Export Formats](https://systemd.io/JOURNAL_EXPORT_FORMATS/),
[Debian package page](https://packages.debian.org/trixie/amd64/systemd-journal-remote/download).

This fixture does not validate collection from a live source, arbitrary
journal formats, parser completeness, performance or evidence authenticity.
