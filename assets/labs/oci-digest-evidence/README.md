# Synthetic digest worksheet

Only inert text is used. The program compares a toy inventory and SHA-256 byte identities. It does not parse, construct or execute OCI images or validate signatures. Save to a new disposable local directory with the observed transcript, review and execute under Python 3.12.

```sh
python3 check_descriptor.py
python3 check_descriptor.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

Two CPython 3.12.16 Linux x86_64 process executions on December 31, 2026 matched. Runtime header may differ. No network or file writes; redirection alone writes stdout. Remove local copies after review.

SHA-256:
```text
5af154c4f577882afeda4380d3d072b95f7cc9a0dcbfc22670afa6fb48446376  check_descriptor.py
0f1cbb965b68d13d927bc37c82957b60ec1ce17effea412e9a9be975616eb15b  observed-run.txt
```
