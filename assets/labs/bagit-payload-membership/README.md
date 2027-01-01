# Closed classroom fixture v1.0

Fixed in-memory invented path/digest maps and bytes; not a BagIt parser, validator, archive extractor or remote fetcher. No external path, network, evidence or received package read.

Copy the four companion files into an empty disposable directory. Inspect the
script. Verify SHA256SUMS against all three listed files using a locally trusted
SHA-256 tool; the checksum list is not itself an independent signature. Run
`python3 review_bag.py` without arguments and compare the output and version to
observed-run.txt. Any difference must be recorded rather than hidden. No
production or case data is part of the exercise. The script's only test inputs
are embedded inert fictional values.
