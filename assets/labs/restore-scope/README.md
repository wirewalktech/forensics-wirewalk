# Restore scope known-answer lab

This is a synthetic educational fixture, not a backup or forensic acquisition tool. CPython 3.12.16 on Linux. No external inputs. The script rejects command-line arguments and optimized Python execution because the validation assertions are required. Run:

```sh
python3 restore_scope.py
```

The program creates three tiny invented files in a newly allocated temporary directory, copies its own fixture, and compares four generated restore candidates against the independent baseline. It makes no network requests and accepts no arguments. The temporary directory is removed on exit. No system backups, devices, client files or applications are accessed. The recorded output is in verification.txt. Exact text may differ on a different Python version or operating system. All file contents and manifest values are deterministic. The exercise does not verify metadata, security, recoverability of any actual application, throughput or recovery objectives.
