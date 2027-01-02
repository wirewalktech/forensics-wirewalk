# Wirewalk Forensics educational lab — ai-arrow-schema-metadata-evidence

Version 1.0; January 1, 2027 ET. Tested in CPython 3.12.16 and PyArrow 25.0.1.

Generated integer tables and in-memory IPC streams only. Eight known-answer checks (five tuple comparisons, three further assertions). No actual dataset or model. All material is synthetic and authorized classroom data. No external resources, real evidence, or live systems needed. Inspect the source before execution. Use an approved disposable local environment with the stated dependencies already present; do not install packages from a notebook or other evidence artifact.

Download all four files into the same disposable directory. Check integrity of the listed files with the supplied manifest (the manifest itself is not listed):

    sha256sum -c SHA256SUMS
    python3 lab.py

Compare the actual output to observations.txt. The accompanying article defines the scope and explains the expected results. Record the local software version and actual output on rerun. Do not reuse the supplied observations as proof of a different execution. There is no external I/O, network request, production change, or performance measurement. Only discard your disposable exercise directory afterward.
