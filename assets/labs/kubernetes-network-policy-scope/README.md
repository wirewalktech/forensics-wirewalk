# Kubernetes Network Policy Scope teaching exercise

Closed normalized policy union exercise. All selector matching, label membership, applicable directions and supported plugin are stipulated. Ordinary new TCP Pod-to-Pod flows across distinct nodes only; not a controller, Kubernetes API client, network test, full policy interpreter or evasion exercise. No actual connectivity inferred from policy.

Executed locally with CPython 3.12.16. Save the four files into a disposable local directory. Inspect the script, then run:

```sh
sha256sum --check SHA256SUMS
python3 check_policy.py
```

Compare stdout against observed-run.txt. It was captured from an actual invocation and repeated with identical output. It is not a performance measure, native service result, or a determination about any real evidence. The script has no input, external service, system writes, credentials, external dependencies or network operations. Remove the directory after training. Manifest checks the three listed files, not authenticity or source provenance.
