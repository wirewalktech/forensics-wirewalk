# Closed process-correlation review fixture, version 1.0

This source-bound review exercise uses four invented rows and twelve controlled variations. Row IDs, hosts, process identifiers and integer time values are intentionally fabricated and are **not** EVTX records or Sysmon output. No real device, process, model, account, traffic, network, credential or input data is used. It accepts no parameters and does not open files or transmit anything.

Download `lab.py`, `README.md`, `observations.txt`, and `SHA256SUMS` into a fresh directory, inspect them, verify the manifest with `sha256sum -c SHA256SUMS` where available, and rerun locally using CPython 3.12: `python3 -I lab.py`. Compare stdout with the recorded file. No installation or admin rights are required. Remove the downloaded exercise directory at completion if desired; keep evidence records separately as authorized. The manifest supports reproducibility, not publisher authentication.

Validated on CPython 3.12.16; no native Sysmon, Windows release, timestamp decoder, detection model or source-coverage measurement. Coverage is a stipulated per-case flag, not independently measured by the script. Passing represents arithmetic and logic against supplied known answers only. Never substitute these rules for expert review of genuine events.
