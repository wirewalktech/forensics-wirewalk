# Synthetic holdout evidence exercise

This is a closed known-answer Python exercise, not a corpus scanner, a statistical benchmark or an actual model evaluation. The fixed rows, group identifiers, dates, strings and stage receipts are fictional. It touches no dataset or model, makes no network request, and has no external dependencies.

Review the source before execution. In an isolated disposable directory, save `check_holdout.py` and `observed-run.txt`, then run:

```sh
python3 check_holdout.py
python3 check_holdout.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

The output was recorded on December 30, 2026, by two separate local CPython 3.12.16 processes on Linux x86_64; the transcripts were byte-identical. A different runtime may change the first line. The exercise returns nonzero if an expected result differs. Cases are fixed in code, and each change isolates one designed policy violation. The exercise reports the first problem, not necessarily all defects.

Policy: training and development material must have been available by the fixed UTC cutoff; held-out test events must be strictly later. Development and train are grouped together for exposure analysis. Fit stages can use only training samples; candidate selection may also use development, not the holdout. No holdout group or exact UTF-8 string digest may overlap a development/train sample. The independently specified teaching receipts are simply program data, not authentic evidence. The checker is not a general schema validator and assumes correctly typed, supplied fields.

This narrow test does not check semantic overlap, group attribution accuracy, completeness, duplicates within training/development, label availability, scorer or model behavior, actual access controls, unknown upstream pretraining material, system logs, or cryptographic receipt authentication. Passing means only ready for further review under this particular teaching policy. No real performance result has been obtained.

The exercise writes nothing itself. The optional shell redirection creates a new local transcript. Delete only your disposable directory when finished.
