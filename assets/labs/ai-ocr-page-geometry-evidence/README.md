# ai-ocr-page-geometry-evidence classroom fixture

Requires CPython 3.12.16, Pillow 13.0.0 and Tesseract 5.5.0 (leptonica 1.84.1, English language data; no network). Local DejaVu Sans at /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf. The script generates two synthetic PNG files in a temporary directory and OCRs only those. Temporary inputs are deleted automatically. Output hashes and coordinates may vary across different versions and installations.

Verify the four downloaded files by running `sha256sum -c SHA256SUMS` from the fixture directory; inspect and run `python3 lab.py`. Compare output with observations.txt. Two local runs were recorded and compared exactly. No case data or user input, network access, production changes or benchmarking.
