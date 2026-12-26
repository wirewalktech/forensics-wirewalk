# PostgreSQL WAL filename coverage: synthetic inventory exercise

This standard-library Python exercise compares a fixed, instructor-defined target list with six fixed synthetic observed lists. There are no PostgreSQL binaries, database files, WAL records, network calls, installation steps, user identifiers, or external inputs. It does not parse a PostgreSQL backup manifest, infer timeline ancestry, validate WAL contents, or test recovery.

In an empty local training directory, place the downloaded script and run:

    python3 wal_inventory.py

The output records the runtime platform and compares exact names against the six known answers. A wrong-timeline segment is not a substitute for the corresponding required label; a duplicate required name does not establish which object is correct. The fixture assumes one cluster, a pre-established branch at a segment boundary, uncompressed names, and a 16 MiB segment-size model. It does not derive what a real archive needs.

The included observed-run.txt was captured on December 26, 2026, using CPython 3.12.16, Linux x86_64. Two fresh executions produced byte-identical stdout. Passing any case is only a known-answer inventory check. No file payload or recovery result is measured. The program writes no files on its own. It refuses command-line arguments. To clean up, remove only the downloaded training files from the local training directory.

Do not point this exercise at a real archive or client evidence. A real examination needs independently established backup provenance, actual payload and manifest checks, verified timeline lineage, the correct PostgreSQL tool version, and a separately authorized restore test on disposable working copies.
