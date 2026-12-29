# Offline connector authority exercise

Only invented, normalized inputs. CPython 3.12.16 on Linux; standard library only. No network, MCP implementation, credentials, actual tools, or application records. Review source before running.

Run: `python3 check_authority.py`

The script prints one decision per case and returns nonzero if any expected result does not match. Two local invocations produced byte-identical transcripts (16/16 matches). `observed-run.txt` is the first run. The implementation is a finite, illustrative application policy over trusted-metadata placeholders, not production OAuth or MCP security. Its exact scope comparison, fixed identity, finite grant state and approval Boolean intentionally do not model real provider validation or policy execution. No change or cleanup beyond deleting locally generated output files is needed.
