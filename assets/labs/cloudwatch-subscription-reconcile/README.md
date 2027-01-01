# Cloudwatch Subscription Reconcile teaching exercise

Closed source/destination set comparison, not a CloudWatch service simulation or logging parser. Input membership and completeness are examiner stipulations. An empty missing set on incomplete scope is not a completeness result. Even matching full inventory keys need separate payload, transformation and error review.

Executed locally with CPython 3.12.16. Save the four files into a disposable local directory. Inspect the script, then run:

```sh
sha256sum --check SHA256SUMS
python3 check_coverage.py
```

Compare stdout against observed-run.txt. It was captured from an actual invocation and repeated with identical output. It is not a performance measure, native service result, or a determination about any real evidence. The script has no input, external service, system writes, credentials, external dependencies or network operations. Remove the directory after training. Manifest checks the three listed files, not authenticity or source provenance.
