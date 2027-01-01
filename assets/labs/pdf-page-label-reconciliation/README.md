# PDF page-coordinate rehearsal, v1.0
This exercise constructs blank, synthetic five-page PDFs in memory. No file supplied by a reader is accepted. It performs no network, writes no PDF to disk, does not render pages, and is not a general PDF parser or legal exhibit verification product.

Requirements: Python 3.12 and pypdf 6.21.4 (the exact executed versions are in results.txt). Use an approved isolated teaching environment; dependencies are already expected there. Run `python check.py` from this directory, compare exit status and output to results.txt, then verify `sha256sum -c SHA256SUMS` if using GNU Coreutils. Other versions may differ; record versions and do not silently overwrite the recorded results. All pages are blank; integer widths are controlled synthetic markers, not proof of visible printed labels.

The checks represent page indexing and label lookup in pypdf only; no rendering, scanned evidence, actual filings, PDF signature, malicious or damaged PDF, or examination of real documents was performed.
