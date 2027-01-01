# Offline DHCPv6 delegation review fixture

This is a closed, fictional teaching dataset, not a network capture or DHCPv6
message parser. No data comes from a real network. Prefixes are in the
documentation range 2001:db8::/32. DUID labels and domains are invented.
Use CPython 3.12 in a new local folder with the four files:

    python3 review_prefix.py > replay.txt
    cmp observed-run.txt replay.txt

The program only reads adjacent cases.json; it accepts no target/network input,
requires no packages or privileges, and leaves source files unchanged. Delete
replay.txt or the disposable folder to roll back. The recorded two identical
runs used CPython 3.12.16, Linux x86_64 (kernel 6.18.64). No native DHCPv6 client,
server, capture, timestamp or parser was exercised.

Each record is a preinterpreted one-prefix worksheet: a fictional assignment
domain and kind, opaque DUID and integer IAID, observed address, elapsed
seconds since qualified client receipt, finite preferred and valid durations,
and qualification flags for receipt and intervening state. Each case has a
specified expected result. Valid intervals are half-open in this model; at
preferred expiry a prefix remains a deprecated candidate if still valid.
The script intentionally defers infinity, unresolved intervening state, and
other unsupported conditions. A label containing CANDIDATE means only interval
and prefix containment under the supplied assumptions; it does not establish a
route, allocation to a downstream endpoint, identity, traffic, or a person.
The comparison is not a general protocol validator. It omits multiple prefixes,
renewals, network topology, relay processing and all real message decoding.

Before execution compare the supplied SHA-256 digests against the downloaded
README, script, cases and recorded transcript (the manifest itself is not
listed). Byte correspondence is not provenance, authenticity or test success.
