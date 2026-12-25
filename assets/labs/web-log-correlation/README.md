# Web log correlation: offline known-answer lab

Use only a new training directory. Python 3.12.16 on Linux was used for this publication.

```sh
python3 correlate_fixture.py web-correlation-a
python3 correlate_fixture.py web-correlation-b
diff -r web-correlation-a web-correlation-b
```

The program has no dependencies other than standard Python modules. It generates its own three JSON Lines input files and refuses to reuse an existing output directory. No actual access log, process, HTTP request, device, service, credential or person is involved. The JSON Lines format is a teaching projection of three different observation points (edge, origin and application); it is not a native server log or general-purpose parser.

It checks exact nonempty request IDs and reports candidates rather than forcing unique matches. The artificial time model uses explicit timezone offsets, known synchronous event semantics and a chosen 100-millisecond margin on each side of the constructed edge interval. This margin is part of the fixture, not an evidence-based recommendation. Every edge row and every candidate reference is retained; unmatched origin/application rows are listed separately. The program deliberately retains multi-candidate IDs and time conflicts. It does not attempt origin assignment for blank IDs, nearest-time matching, clock correction, or person attribution.

The 10 known answers check retention of all edge rows, expected classifications, offset comparison, multiple and duplicate-ID candidate references, retained time conflicts, separation of nearby orphan records, blank IDs, edge-only cache labels and orphan retention. Input SHA-256 is compared before and after parsing. Two runs produced the same four files (three inputs plus report). The checked-in observed report and transcript reflect those executions.

A real examination requires its own authorization, scope, acquisition record, effective format, log retention and source coverage, clock and request identifier trust model, and independent parser validation. Do not point this program at live or case material. It generates artificial records only.
