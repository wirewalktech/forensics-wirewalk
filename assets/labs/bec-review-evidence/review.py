# Closed teaching fixture: no mail, network, DNS, model, or payment operation.
def classify(provenance, domain_result, independent_confirmation, match):
    technical = domain_result if provenance == "trusted" else "unresolved"
    if independent_confirmation == "confirmed" and match == "matches":
        route = "human-review"
    elif independent_confirmation == "contradicted" or match == "contradicts":
        route = "hold-escalate"
    else:
        route = "hold-confirmation"
    return technical, route

cases = [
    ("aligned-but-unconfirmed", "trusted", "pass", "unknown", "unknown",
     ("pass", "hold-confirmation")),
    ("confirmed-aligned", "trusted", "pass", "confirmed", "matches",
     ("pass", "human-review")),
    ("confirmed-domain-fail", "trusted", "fail", "confirmed", "matches",
     ("fail", "human-review")),
    ("untrusted-result", "untrusted", "pass", "unknown", "unknown",
     ("unresolved", "hold-confirmation")),
    ("contradicted-invoice", "trusted", "pass", "contradicted", "contradicts",
     ("pass", "hold-escalate")),
    ("incomplete-match", "trusted", "pass", "confirmed", "unknown",
     ("pass", "hold-confirmation")),
    ("partial-technical-record", "unknown", "pass", "confirmed", "matches",
     ("unresolved", "human-review")),
    ("transient-result", "trusted", "temperror", "unknown", "unknown",
     ("temperror", "hold-confirmation")),
]
for label, p, d, c, m, expected in cases:
    actual = classify(p, d, c, m)
    assert actual == expected, (label, actual, expected)
    print(label + ": " + ", ".join(actual))
print("PASS: " + str(len(cases)) + " known-answer assertions")
