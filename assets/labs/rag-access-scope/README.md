# RAG access scope — offline known-answer fixture

Run from a disposable local training directory containing the downloaded
`verify-rag-scope.py` and optionally `observed-run.txt`. Python 3.12 with only
the standard library is sufficient:

```sh
python3 verify-rag-scope.py
python3 verify-rag-scope.py > rerun.txt
diff -u observed-run.txt rerun.txt
```

The program exits on the first unexpected context. The runtime line can
differ on a different Python release or OS; compare the remaining test lines
and review the exact environment. There is no authentication, live source,
network, vector search, LLM, payload, file modification or secret. It holds a
fictional identity, document metadata and scored chunk IDs in process memory.
It does not claim to implement real ACL semantics. The score values are
invented test inputs, **not measured search results**. The output is an actual
execution of the supplied code; the 16 cases are not a representative product
security evaluation. Exit the process and delete local copies when finished.

Observed on CPython 3.12.16, Linux x86_64, December 26, 2026. Two independent
fresh executions by the article author produced byte-identical output. Checks
include shared group labels in different tenants, authorization before ranking,
missing identities/ACLs, duplicate IDs, source deletion, content and permission
revision mismatch, authority unavailability, revocation with stale/refreshed
metadata, and unchanged original snapshot. No independent third-party review
is asserted by this README.

Observed SHA-256:

```text
be1a90bcb785e401d3e54bb196961e529d69878634796f40898a6f3630fbff34  verify-rag-scope.py
2825027af6bd10792a707c16ce1d0cc696267259317eb8685e0500299890d2bb  observed-run.txt
```
