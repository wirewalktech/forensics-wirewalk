# NetBSD service configuration and runtime worksheet

Original Wirewalk classroom fixture, version 1.0. All data is invented and embedded in the read-only script. Only Python's standard library is needed. Copy these four files into a disposable offline directory. Confirm the integrity of the three listed files, then run the checker:

```sh
sha256sum -c SHA256SUMS
python check.py
```

Compare with results.txt. The recorded run used Python 3.12.16. This is a closed known-answer exercise, not a benchmark or a validated collection tool. No arguments or live devices are necessary. Delete only your disposable classroom working directory to clean up.

The copied dictionaries are inert editorial transcriptions, not shell files. Precedence assumes a documented load order confirmed independently; never source an evidence configuration. PID match models a simplified first-argument check, not complete NetBSD rc.subr semantics, interpreter handling, process start time, or service health.
