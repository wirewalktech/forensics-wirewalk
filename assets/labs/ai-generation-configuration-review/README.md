# Generation configuration receipt comparison — synthetic teaching fixture

Version 1.0 · 2027-01-01 · Wirewalk Forensics Editorial

The Python fixture contains invented base defaults, call overrides and hypothetical receipts. Its exact five-field merge/comparison policy is pedagogical, not an implementation of Transformers. No generated text, model, caller data or runtime is exercised.

## Reproduction

Use CPython 3.12.16 or an approved compatible classroom environment. Put the four companion files in an empty disposable local directory. Review the self-contained source, then execute:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
python3 lab.py > fresh-observations.txt
cmp observations.txt fresh-observations.txt
```

The checked-in observation file is stdout from an actual execution. A second local execution produced identical bytes. The program asserts 9 known answers and exits on a discrepancy. Preserve failures separately; do not overwrite the supplied observation file. Delete only the disposable directory if desired.

The script accepts no file, network or production inputs. It requires Python's standard library and installs nothing. It is an educational check, not a hardened tool, statistical study, or authorization to collect, modify or process real evidence. Source version and limits are stated in the accompanying article.

Manifest covers README.md, lab.py and observations.txt; the manifest does not hash itself.
