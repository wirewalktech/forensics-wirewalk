"""Closed known-answer model of architecture evidence; no external inputs or network."""

def review(path, evidence, revision):
    """Evidence is synthetic receipt metadata, not actual authorization enforcement."""
    if len(path) != len(set(path)) or not path:
        return "invalid-path"
    if len(path) == 1:
        return "invalid-path"
    for producer, consumer in zip(path, path[1:]):
        rows = [r for r in evidence if r[:2] == (producer, consumer)]
        if not rows:
            return "missing-edge"
        if len(rows) != 1:
            return "ambiguous-edge"
        _, _, required, receipt_revision, disposition = rows[0]
        if required != "independent-policy":
            return "missing-policy-owner"
        if receipt_revision != revision:
            return "wrong-revision"
        if disposition == "deny":
            return "denied"
        if disposition != "allow-confirmed":
            return "unconfirmed"
    return "scoped-receipts-consistent"

BASE = [
    ("application", "inference-gateway", "independent-policy", "R7", "allow-confirmed"),
    ("inference-gateway", "model-service", "independent-policy", "R7", "allow-confirmed"),
]
PATH = ("application", "inference-gateway", "model-service")
cases = [
    ("matched revisions", PATH, BASE, "R7", "scoped-receipts-consistent"),
    ("one missing", PATH, BASE[:1], "R7", "missing-edge"),
    ("wrong revision", PATH, BASE, "R8", "wrong-revision"),
    ("empty route", (), BASE, "R7", "invalid-path"),
    ("unconnected unit", ("application",), BASE, "R7", "invalid-path"),
    ("repeated route node", ("application", "inference-gateway", "application"), BASE, "R7", "invalid-path"),
    ("duplicate receipt", PATH, BASE + [BASE[1]], "R7", "ambiguous-edge"),
    ("wrong policy owner", PATH, [BASE[0], (*BASE[1][:2], "model-text", "R7", "allow-confirmed")], "R7", "missing-policy-owner"),
    ("explicit denial", PATH, [BASE[0], (*BASE[1][:4], "deny")], "R7", "denied"),
    ("configuration only", PATH, [BASE[0], (*BASE[1][:4], "configured")], "R7", "unconfirmed"),
    ("pending receipt", PATH, [BASE[0], (*BASE[1][:4], "unknown")], "R7", "unconfirmed"),
    ("another declared path", ("application", "job-service"), BASE, "R7", "missing-edge"),
]
if __name__ == "__main__":
    for name, path, receipt, rev, expected in cases:
        observed = review(path, receipt, rev)
        assert observed == expected, (name, observed, expected)
        print(f"{name}: {observed}")
    print(f"PASS {len(cases)} known-answer classifications (invented records only)")
