# Agent action authorization: synthetic known-answer fixture

This offline Python exercise models narrowly scoped action authorization against two fabricated in-memory records. It does not run an AI model, contact a service, authenticate a person, use credentials, query data, request permissions, or modify local files. There is no external input; the program reads no user files or environment data other than reporting its Python/runtime platform. The simulated decision clock is fixed at 2026-12-25T12:00:00+00:00 and is **not** the actual run time.

## Run

Save `agent_approval_controls.py` to a local training folder after reviewing the source. Run with a local Python 3.12 interpreter:

    python3 agent_approval_controls.py

The program reports 13 predetermined decisions and independently checks the expected reason, decision, record changes and approval consumption. It raises a RuntimeError on mismatch rather than relying on disableable assertions. No third-party module is required. No rollback beyond ending the process is needed because records and approvals are in memory only; the next run starts a fresh fixture.

## Observed

`observed-run.txt` contains the actual stdout of a run on December 25, 2026 (CPython 3.12.16, Linux x86_64). Two fresh executions returned exit code 0 and byte-identical stdout (compared with `cmp`); 13 decisions, 2 allowed, 11 denied, 1 simulated record change. The read decision only represents authorization to read and does not return any record contents. The two record values and their revisions were checked after the approved change and at completion. Denied actions and the approved read left records and approval consumption unchanged.

SHA-256 (as distributed):

- `agent_approval_controls.py`: `33402af26a6b8176f7de8c8016ab0bd60c29f8b6c75db7de92eb42cac305994c`
- `observed-run.txt`: `d78e9945deedd57223fddfebfc5a369c32ce9e4611fea093315c168ba7727661`

Digests identify distributed bytes, not author authenticity or evidence completeness. Output on a different interpreter or operating system may have a different runtime line. The output is a deterministic known-answer check, not a performance, adversarial-resilience, authentication, concurrency or service-security benchmark.

## Limits

The harness supplies actor, reviewer, grants, clock, approval and state directly as trusted fixture objects. It does not prove those objects can be authenticated or protected in production. It performs simulated checks and a state transition in a single-threaded process; it does not supply cryptographic approvals, durable transactions, protected logs, revocation, network controls, independently secured identities, integration tests or operational approvals. Its in-memory audit list is not tamper resistant, persistent, or a forensic chain of custody. Do not adapt the fixture as a production access-control component or use it against real services, accounts, systems, or case materials.
