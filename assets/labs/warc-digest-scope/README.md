# WARC byte-scope exercise

Read the fixed source first. This Python 3 standard-library script makes two tiny fictitious uncompressed response records in memory; it does not fetch, parse user-supplied files, read archives, follow URLs, or validate the WARC format generally. The .invalid URI is a reserved placeholder. It runs without a network. Compare recorded output and supplied hashes after downloading all four files. A lab hash is a byte-integrity check, not source authentication. No real capture, web service, crawler or production archive was tested.

Run in a disposable local directory: `python3 digest_scope.py`. Expect 11 assertions on equal payload, differing HTTP block and full record, and rejection of the deliberately truncated closed fixture. For portability, the first output line may report a different Python version. Do not apply this limited splitter to an untrusted archive.
