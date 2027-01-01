# Coverage and abstention metric exercise

Run `sha256sum -c SHA256SUMS` in the downloaded directory, inspect `lab.py`, and run `python3 -I lab.py` with Python 3.12. The code computes exact fractions over a fixed list of invented labels and outcomes, including an explicit deferral and an error state. It reads no external files or process inputs, uses only the standard library, and makes no network requests. The author ran the fixture twice with CPython 3.12.16 Linux x86_64 and compared output, which is in `observations.txt`.

The mixed list has 12 rows. Its ground truth is stipulated, not produced by a real examiner. The script validates 14 hand-specified expected arithmetic decisions and irregularity rules. It evaluates no real AI system, detection logic, security dataset, analyst throughput or deployment threshold. The simple arithmetic is not a confidence interval or a statistical performance estimate.
