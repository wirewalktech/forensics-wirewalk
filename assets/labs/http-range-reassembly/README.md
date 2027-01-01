# Closed classroom fixture v1.0

Fixed in-memory invented single-part HTTP ranges, exact bounded byte coverage and known strong-tag subset; not an HTTP client or parser. No server, network, external path, decoder, or actual capture used.

Copy the four companion files into an empty disposable directory. Inspect the
script. Verify SHA256SUMS against all three listed files using a locally trusted
SHA-256 tool; the checksum list is not itself an independent signature. Run
`python3 check_ranges.py` without arguments and compare the output and version to
observed-run.txt. Any difference must be recorded rather than hidden. No
production or case data is part of the exercise. The script's only test inputs
are embedded inert fictional values.
