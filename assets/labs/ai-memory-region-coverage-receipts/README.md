# Closed synthetic teaching fixture
This original fixture uses only invented records already defined in lab.py. It does not consume files, services, actual evidence, networks or privileged interfaces. It is not a platform validator or security control.

Review lab.py before use. In a disposable folder run `sha256sum -c SHA256SUMS` and then `python3 lab.py` with CPython 3.12.16. Compare the output to observations.txt. Both initial and repeat outputs were identical. The expected answer for each case is stipulated in the source; a successful run proves only the classroom rule. On another supported Python release, repeat validation before relying on it.

No source data or actual AI model was used. No action or rollback is necessary except removing the downloaded classroom folder when authorized and no preservation hold applies.
