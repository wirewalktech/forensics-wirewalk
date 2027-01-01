# Closed classroom fixture v1.0

Fixed in-memory invented log rows compared by partition-local key and offset; not Kafka, a cleaner, protocol, retention estimator or broker. No network or external data.

Copy the four companion files into an empty disposable directory. Inspect the
script. Verify SHA256SUMS against all three listed files using a locally trusted
SHA-256 tool; the checksum list is not itself an independent signature. Run
`python3 review_projection.py` without arguments and compare the output and version to
observed-run.txt. Any difference must be recorded rather than hidden. No
production or case data is part of the exercise. The script's only test inputs
are embedded inert fictional values.
