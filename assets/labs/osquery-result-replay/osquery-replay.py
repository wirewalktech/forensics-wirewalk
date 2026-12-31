# Teaching fixture only: closed, synthetic rows; not an osquery log parser.
def replay(baseline, added, removed, *, complete, removals):
    if baseline is None or not complete or not removals:
        return None
    before, adds, drops = set(baseline), set(added), set(removed)
    if not drops <= before or adds & (before - drops):
        return None  # missing predecessor or duplicate in this unique-row model
    return tuple(sorted((before - drops) | adds))

a1 = ("lab-A", "ready")
a2 = ("lab-A", "paused")
b = ("lab-B", "ready")
c = ("lab-C", "ready")
cases = [
    ("change", (a1, b), (a2,), (a1,), True, True, (a2, b)),
    ("no change", (a2, b), (), (), True, True, (a2, b)),
    ("new row", (a2, b), (c,), (), True, True, (a2, b, c)),
    ("removed row", (a2, b, c), (), (b,), True, True, (a2, c)),
    ("baseline missing", None, (c,), (), True, True, None),
    ("coverage uncertain", (a2, b), (c,), (), False, True, None),
    ("removals suppressed", (a2, b), (c,), (), True, False, None),
    ("unexpected removal", (a2, b), (), (c,), True, True, None),
    ("duplicate addition", (a2, b), (b,), (), True, True, None),
    ("empty baseline", (), (a1,), (), True, True, (a1,)),
]
for name, baseline, adds, drops, complete, removals, expected in cases:
    actual = replay(baseline, adds, drops, complete=complete, removals=removals)
    if actual != expected:
        raise AssertionError((name, expected, actual))
    print(f"PASS: {name}")
print(f"{len(cases)}/{len(cases)} known-answer checks passed")
