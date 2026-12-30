# Linux Audit event-scope teaching fixture

The script is a closed, deterministic CPython exercise for event grouping and
bounded review of a SYSCALL record's declared PATH index set. The raw-looking
lines and external source/epoch values are invented constants. They are not
records acquired from auditd and do not represent the full kernel wire format.

Run in an isolated local directory:

    python3 --version
    uname -srm
    python3 check_audit_event_scope.py

No privileges, packages, live log access, network, filesystem mutation or audit
configuration changes are required. The script accepts no inputs, opens no files
and uses a deliberately narrow teaching grammar, not a production audit parser.
Two separate process runs on December 30, 2026 returned byte-identical output
(see observed-run.txt). Seventeen independently declared known-answer cases
check interleaving, timestamp/serial and provenance scope, an end marker despite
missing paths, duplicate and out-of-range indices, no-path cases, orphan paths,
a single-record event, ambiguous or malformed fields, and missing provenance.

A path-indices-consistent outcome means only that the one selected SYSCALL
record's declared PATH count agrees with an index set in this fixture. It does
not prove an entire event has survived, an actor's identity, source
authenticity, or historical logging completeness. Duplicate rows are reported
for review rather than silently deleted. An unfamiliar event is outside this
profile, not necessarily invalid. An EOE marker is deliberately not treated as
an authenticity or completeness certificate.
