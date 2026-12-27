# Alert-priority acceptance worksheet

This fixture compares hand-authored proposals with a toy reference priority policy for 14 fictional alert records. No AI model, event parser or actual SOC system is used, and no alert is routed, suppressed, closed or escalated. The trusted impact/coverage fields are test constants. An unresolved reference means review is necessary; it is not a lower urgency class and must not demote an existing high-priority alert. The toy program implements the disposition only, not this separate operational urgency floor. It is unsuitable as a production priority or routing system.

Save the Python program and transcript in a new isolated directory. Review the source and run with Python 3.12 (standard library only):

```sh
python3 check_alert_routing.py
python3 check_alert_routing.py > new-run.txt
diff -u observed-run.txt new-run.txt
```

Executed December 27, 2026, CPython 3.12.16, Linux x86_64; two author process runs returned identical stdout. A different runtime may change the header. The script exits on a mismatch and writes nothing itself; the redirect writes a fresh transcript. No production files or network requests occur. Remove the training directory when done.

Look at the complete denominator (14 cases), determinate reference with structurally valid proposal (6), reference-unknown (4), and invalid proposal on determinate inputs (4). Counts describe a deliberately selected test set, not model performance.

SHA-256 for the published fixture and observed transcript:

```text
1130e89049d00a3fbd2e456687a14ae8f50932cfaa8c7f2f0bb4daa173e000ea  check_alert_routing.py
5dbe66b5366aa33b1a7cc8e922b6384d0c3bce49b02af190025891a4f19569cd  observed-run.txt
```
