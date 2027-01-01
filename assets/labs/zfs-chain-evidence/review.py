from dataclasses import dataclass

@dataclass(frozen=True)
class Row:
    dataset: str
    start: int | None
    end: int
    complete: bool

def qualify(rows, dataset, wanted):
    current = None
    accepted = []
    for row in rows:
        if row.dataset != dataset or not row.complete:
            return "withhold", accepted
        if row.start != current or row.end in accepted:
            return "withhold", accepted
        current = row.end
        accepted.append(current)
    return ("candidate" if current == wanted else "withhold"), accepted

full = Row("training", None, 101, True)
delta = Row("training", 101, 104, True)
delta2 = Row("training", 104, 110, True)
cases = [
    ("complete chain", [full, delta, delta2], 110, ("candidate", [101, 104, 110])),
    ("missing base", [delta, delta2], 110, ("withhold", [])),
    ("wrong base GUID", [full, Row("training", 102, 104, True)], 104, ("withhold", [101])),
    ("partial delta", [full, Row("training", 101, 104, False)], 104, ("withhold", [101])),
    ("different dataset", [full, Row("child", 101, 104, True)], 104, ("withhold", [101])),
    ("incomplete endpoint", [full, delta], 110, ("withhold", [101, 104])),
    ("repeated endpoint", [full, delta, Row("training", 104, 101, True)], 101, ("withhold", [101, 104])),
    ("direct endpoint", [full, Row("training", 101, 110, True)], 110, ("candidate", [101, 110])),
]
for name, rows, wanted, expected in cases:
    actual = qualify(rows, "training", wanted)
    assert actual == expected, (name, expected, actual)
    print(f"{name}: {actual[0]} / {actual[1]}")
print(f"PASS: {len(cases)} known-answer chain checks")
