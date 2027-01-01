# Ikev2 Child Sa Receipts teaching exercise

Closed normalized administrative evidence records; opaque labels are hypothetical pair identities independently reconciled by the examiner. Local/peer install and old-delete booleans are stipulations, not derived protocol states. No real IKE messages, SPIs, keys, encryption, decryption, packet capture, probing or access.

Executed locally with CPython 3.12.16. Save the four files into a disposable local directory. Inspect the script, then run:

```sh
sha256sum --check SHA256SUMS
python3 check_sa.py
```

Compare stdout against observed-run.txt. It was captured from an actual invocation and repeated with identical output. It is not a performance measure, native service result, or a determination about any real evidence. The script has no input, external service, system writes, credentials, external dependencies or network operations. Remove the directory after training. Manifest checks the three listed files, not authenticity or source provenance.
