# OneHotEncoder fitted category receipt

This educational fixture uses generated values only. No case evidence, credentials, external input, production access, trained model or network calls. Use a dedicated approved local environment with these dependencies already installed.

Tested: CPython 3.12.16, scikit-learn 1.8.0 and NumPy 2.3.5.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Expected: transcript ending with `12 known-answer checks passed.` See observations.txt for the actual result. Run twice to compare transcripts. A mismatch indicates a failed known-answer assertion or an environment difference, not necessarily a defect in an unrelated application. Preserve the original bundle and investigate in a separate copy.

Fixed six training values and four test values. Compare rejection, ignored unseen categories, infrequent grouping and a dropped reference category; inverse transform and warnings are scoped to each fitted configuration.

This is not a production-grade utility, benchmark, or legal or operational assurance. All computations are in memory; no external state needs rollback. The checksum manifest identifies these three constituent files and intentionally does not checksum itself.
