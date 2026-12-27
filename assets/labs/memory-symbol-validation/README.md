# Memory symbol compatibility review fixture

Only invented metadata tokens are used. This is not a valid Volatility ISF, PDB, memory image or operating-system banner. The scripts never acquire or parse memory, contact a symbol service, run Volatility, or interpret a real device. The booleans model evidence-review inputs; the script hashes the fixture itself, not any purported memory image.

Place `verify_symbol_metadata.py` and `metadata-cases.json` in one new isolated training directory. Read the script first; it reads the neighboring JSON, checks 13 named known answers and prints a deterministic report to standard output. Run using Python 3.12 (executed here with the exact version in `observed-run.txt`):

```sh
python3 --version
python3 verify_symbol_metadata.py
```

A successful comparison is only a check of this teaching model. In real examinations, independently verify source custody, symbol provenance, tool/OS compatibility, interpretation and plugin-specific validation. The fixture does not certify Volatility, Windows, Linux or macOS support, and it says nothing about a real subject.
