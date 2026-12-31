# Independent-inclusion arithmetic worksheet

Only exact rational math over fabricated inputs is tested. No packets, traffic, network interfaces, sampling product or export records exist in the script. The independent uniform inclusion model is stipulated, not measured. The program rejects undefined estimates at zero inclusion probability.

Review and run in an isolated training directory with Python 3.12:

```sh
python3 check_sampling_math.py
python3 check_sampling_math.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

Two executions on CPython 3.12.16 Linux x86_64 December 31, 2026 matched stdout. Runtime header may differ. No network or filesystem requests; redirection writes stdout only. Remove the directory afterward.

SHA-256:
```text
7f1a61236f8a43645814b9afd9ab71e3b74c73ed03fcae1658ddb99325ad2799  check_sampling_math.py
05fd0474e508baf4a33dceb60a667b967b5451e2b6f2fd022df2a2394aa49831  observed-run.txt
```
