# OCSP evidence: bind certificate-status receipts to issuer and historical time context

CPython 3.12.16. Seventeen fixed invented certificate-status receipts examine tuple identity and an expressly local age/interval rule. No actual cert IDs, cryptography, protocol parser, certificates, validation decision, nonce or network. Expected 17 checks.

Use a disposable approved local teaching directory, with the tested dependencies already installed. Read the script and verify the files before running.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare stdout with observations.txt. The transcript was reproduced identically in two local executions. No input files, user-provided arguments, external data, credentials, production access, network traffic or persistent changes. A mismatch warrants investigating a separate copy; it is not evidence of a real-world security failure. Remove the teaching directory when done. Manifest covers README.md, lab.py and observations.txt, not itself.
