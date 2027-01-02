# Linux inotify-coverage

This is the companion exercise for the Wirewalk Forensics educational article
`/writing/linux-inotify-event-watch-coverage-evidence/`.

## Scope

Ten native known-answer checks on self-created temporary directories repeated twice with identical output. No real evidence, queue overflow, remote filesystem, vendor collector or performance test. The script is limited to fixed local synthetic inputs and accepts no paths or command-line arguments. Do not aim this exercise at evidence originals, client systems, production data, or other people's devices.

## Reproduce

Use a disposable unprivileged local Python environment. The tested version was CPython 3.12.16; Linux kernel 6.18.64 and an available libc inotify interface are required for the native example. Review the source and validate the manifest first, then run:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The recorded `observations.txt` contains the actual output of two separately
invoked, byte-identical runs; the script must exit successfully. No performance
or production equivalence claim is made. Test success validates only the
stated closed exercises, not an arbitrary captured artifact. Rerun the exercise
and compare the individual checks.

The native inotify exercise (where applicable) creates and closes its own
descriptor and removes the temporary directory and generated files. Other
exercises hold fixed representations and receipts in memory. No persistent
resource or real evidence is needed.
