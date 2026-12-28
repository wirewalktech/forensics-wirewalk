# Training dataset lineage: synthetic known-answer exercise

The only inputs are fabricated in-memory metadata records for a classroom
dataset. No dataset contents, signatures, user records, model, training job,
real permissions, external paths or network services are read or changed.

Save `check_dataset_lineage.py` and `observed-run.txt` to a new disposable
training directory. Read the script. Run:

    python3 check_dataset_lineage.py
    python3 check_dataset_lineage.py > fresh-run.txt
    diff -u observed-run.txt fresh-run.txt

Use a fresh transcript filename. CPython 3.12.16 on Linux x86_64 was used for
the recorded transcript. The first line can differ with runtime.
The remaining known-answer classifications are deterministic. The fixture
assumes correctly typed records and deliberately does not parse imported records
or prove that a receipt or review is genuine. Every case checks the release's
declared lineage against independent fabricated receipt and review records.
It does not authorize a dataset release.

Cleanup: remove the training directory and recorded local copies when done.
No configuration was changed.
