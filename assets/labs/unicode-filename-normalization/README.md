# Unicode label comparison fixture
Original Wirewalk Forensics classroom script. The eight labels are literal
synthetic strings, not paths. No external inputs, file-content access, directory
inspection, network or extra dependency. CPython 3.12.16, UCD 15.0.0, tested
January 1, 2027. Read the script, compare each file's SHA-256 against
SHA256SUMS, run python3 lab.py from any empty local teaching directory, and
compare the ten PASS lines with observations.txt. A new version should record
its actual Python and UCD version. The UTF-8 hashes are label representations,
not file hashes. No claims concerning filesystem behavior, file object
identity, production software, performance or real incident evidence.
