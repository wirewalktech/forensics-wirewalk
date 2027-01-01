# IPv6 Router Advertisement lifetime arithmetic — closed teaching fixture

Purpose: independently reconcile time bounds and field representations of already-decoded, wholly invented RA metadata. This is a deliberately narrow educational arithmetic checker, not a network tool, frame generator, packet parser, validator of ND protocol conformance, host-state model, or incident detector.

The reviewed spec basis is RFC 4861 sections 4.2 and 4.6.2 (router and prefix lifetime field distinctions) and RFC 4862 sections 2, 5.5.3–4 (preferred versus valid address state and actual host processing). The arithmetic classification is an original evidence-review convention, not a named IETF algorithm.

Files:
- `cases.json`: 20 hand-authored cases and independently specified expected labels in a fixed, address-free synthetic dataset.
- `check_lifetime.py`: standard-library-only reader of the accompanying fixed fixture; no network, subprocess, live interfaces, executable input or file writes.
- `observations.txt`: authentic first run on January 1, 2027, CPython 3.12.16 on Linux x86_64; second execution compared byte for byte and matched.
- `SHA256SUMS`: digest manifest for this teaching bundle. Hash equality confirms matching local file bytes, not truth, authority or authorship.

In a fresh disposable working directory, save all five files. Check the manifest (on a local system with GNU coreutils) and rerun:

```sh
sha256sum -c SHA256SUMS
python3 check_lifetime.py
python3 check_lifetime.py > fresh-run.txt
diff -u observations.txt fresh-run.txt
```

A different runtime/OS changes the runtime header; compare the case lines while recording that difference. The fixture tests 20 known answers solely within its specified teaching scope. Its send bounds are artificial integer seconds on a common reference scale, not timestamps recovered from real frames. It does not account for endpoint receipt time, later advertisements, identity, current route/address state, clock conversions, real capture truncation, other ND options, implementation defaults, or operational behavior. Upper/lower field-width checks merely reject out-of-width numbers; they do not assess all conformance constraints. The prefix infinity sentinel is distinct from a large finite Router Lifetime value. A zero advertised interval or pair-order mismatch is not a conclusion about a deployed endpoint. No real network was used.

Keep the original fixture unchanged; if desired, copy the directory before making changes and record new hashes, results and assumptions separately. Remove the disposable lab files when finished. No credentials, case material, real addresses or production evidence are included. The code and fixture are original Wirewalk Forensics educational material.
