# Wirewalk Forensics classroom fixture: tcp-sequence-space

Fixed arithmetic and overlap classifications on invented payloads in a bounded 16-position sequence interval; no packet, file, socket or network input.

Validated twice on CPython 3.12.16, Linux; observed output in observed-run.txt.
The SQLite experiment additionally reports the native SQLite runtime. The script
cannot take external input. These are teaching checks, not claims about an
actual examination, provider implementation, production service or benchmark.

Save the script, this README, observed-run.txt and SHA256SUMS together in a new
disposable directory. Read the script first, then run:

```sh
sha256sum --check SHA256SUMS
python3 check_sequence.py
```

Compare stdout with observed-run.txt. Do not run against external systems or
real evidence; these fixtures are limited to the included generated data.
