# Synthetic AI model-bundle byte inventory

This offline script creates small temporary directories containing only harmless
inert text, checks exact membership and SHA-256 digest equality against fixed
reference values, and removes its own temporary directories automatically.
No model artifact, weights, deserializer, package installer, external directory,
signature service or network connection is used.

Save `check_model_inventory.py` and `observed-run.txt` to a new disposable
training directory. Review the code, then run:

    python3 check_model_inventory.py
    python3 check_model_inventory.py > fresh-run.txt
    diff -u observed-run.txt fresh-run.txt

Use a fresh transcript filename. CPython 3.12.16 on Linux x86_64 produced the
recorded run; interpreter identification may vary elsewhere. The expected
digests were independently computed with GNU sha256sum over the original
literal byte strings:

    printf 'schema=demo-1\n' | sha256sum
    printf 'red\nblue\n' | sha256sum
    printf 'not model weights\n' | sha256sum

These commands illustrate a reference generated locally from known synthetic
bytes, not an authentic signed model release. A matching inventory means only
that the checked member names/types and bytes match the selected reference.
The verifier is intentionally limited to a flat, stable lab-controlled
directory; it is not a safe general-purpose opener for arbitrary untrusted
or concurrently modified file trees. Do not adapt it to inspect packages from
untrusted sources without designing a separate hardened workflow.

Cleanup: the script removes its temporary fixtures; remove the training
directory and local transcript when finished. No deployment or configuration
was made.
