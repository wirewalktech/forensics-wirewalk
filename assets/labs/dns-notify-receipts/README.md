# Dns Notify Receipts teaching exercise

Synthetic normalized DNS NOTIFY and later authoritative observations. Tuple outputs deliberately keep notification receipt separate from copy observation. The worksheet assumes properly scoped source and timing, and ignores serial ordering, actual message parsing, transfer authentication and RR content. No DNS network calls or server access.

Executed locally with CPython 3.12.16. Save the four files into a disposable local directory. Inspect the script, then run:

```sh
sha256sum --check SHA256SUMS
python3 check_notify.py
```

Compare stdout against observed-run.txt. It was captured from an actual invocation and repeated with identical output. It is not a performance measure, native service result, or a determination about any real evidence. The script has no input, external service, system writes, credentials, external dependencies or network operations. Remove the directory after training. Manifest checks the three listed files, not authenticity or source provenance.
