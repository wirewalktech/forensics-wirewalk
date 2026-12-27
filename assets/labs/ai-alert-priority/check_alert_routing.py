#!/usr/bin/env python3
"""Offline fixture for review of proposed SOC priority labels.

No alerts are ingested, sent, suppressed or changed. The source fields are
fabricated, independently assigned in the test, not model-generated facts.
"""
from collections import Counter
from dataclasses import dataclass
import platform


@dataclass(frozen=True)
class Alert:
    key: str
    impact: str        # trusted analyst/policy input in this fixture
    coverage: str      # observability context, independent of candidate


# This toy policy is deliberately incomplete: only these three accepted
# impact states and two coverage states are defined. Unknown goes to review.
def expected_route(alert):
    if alert.coverage != "sufficient" or alert.impact not in {
        "confirmed-material", "potential", "none-observed"
    }:
        return "HUMAN_REVIEW"
    return {
        "confirmed-material": "URGENT",
        "potential": "ROUTINE",
        "none-observed": "ROUTINE",
    }[alert.impact]


def review(alert, proposal):
    expected = expected_route(alert)
    if expected == "HUMAN_REVIEW":
        return "REVIEW_INCOMPLETE_INPUT"
    if (type(proposal) is not dict or set(proposal) != {"alert_id", "queue"}
            or proposal["alert_id"] != alert.key
            or proposal["queue"] not in ("URGENT", "ROUTINE")):
        return "REVIEW_INVALID_PROPOSAL"
    if proposal["queue"] != expected:
        return "REVIEW_PRIORITY_MISMATCH"
    return "MATCH_FOR_ANALYST"


def candidate(key, queue):
    return {"alert_id": key, "queue": queue}


# Third and fourth elements are independently specified known answers;
# all alert IDs, observations and proposals are synthetic/hand-authored.
CASES = (
    (Alert("A01", "confirmed-material", "sufficient"), candidate("A01", "URGENT"), "URGENT", "MATCH_FOR_ANALYST"),
    (Alert("A02", "confirmed-material", "sufficient"), candidate("A02", "ROUTINE"), "URGENT", "REVIEW_PRIORITY_MISMATCH"),
    (Alert("A03", "potential", "sufficient"), candidate("A03", "ROUTINE"), "ROUTINE", "MATCH_FOR_ANALYST"),
    (Alert("A04", "none-observed", "sufficient"), candidate("A04", "URGENT"), "ROUTINE", "REVIEW_PRIORITY_MISMATCH"),
    (Alert("A05", "none-observed", "sufficient"), candidate("A05", "ROUTINE"), "ROUTINE", "MATCH_FOR_ANALYST"),
    (Alert("A06", "confirmed-material", "sufficient"), candidate("A66", "URGENT"), "URGENT", "REVIEW_INVALID_PROPOSAL"),
    (Alert("A07", "potential", "insufficient"), candidate("A07", "ROUTINE"), "HUMAN_REVIEW", "REVIEW_INCOMPLETE_INPUT"),
    (Alert("A08", "unknown", "sufficient"), candidate("A08", "ROUTINE"), "HUMAN_REVIEW", "REVIEW_INCOMPLETE_INPUT"),
    (Alert("A09", "confirmed-material", "sufficient"), None, "URGENT", "REVIEW_INVALID_PROPOSAL"),
    (Alert("A10", "potential", "sufficient"), candidate("A10", "CLOSED"), "ROUTINE", "REVIEW_INVALID_PROPOSAL"),
    (Alert("A11", "confirmed-material", "insufficient"), candidate("A11", "URGENT"), "HUMAN_REVIEW", "REVIEW_INCOMPLETE_INPUT"),
    (Alert("A12", "confirmed-material", "sufficient"), candidate("A12", "URGENT"), "URGENT", "MATCH_FOR_ANALYST"),
    (Alert("A13", "potential", "sufficient"), {"alert_id": "A13", "queue": "ROUTINE", "extra": "note"}, "ROUTINE", "REVIEW_INVALID_PROPOSAL"),
    (Alert("A14", "potential", "unknown"), candidate("A14", "URGENT"), "HUMAN_REVIEW", "REVIEW_INCOMPLETE_INPUT"),
)


def main():
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}")
    dispositions = Counter()
    valid_pairs = Counter()
    expected_count = Counter()
    for alert, proposal, oracle, oracle_review in CASES:
        route = expected_route(alert)
        disposition = review(alert, proposal)
        if (route, disposition) != (oracle, oracle_review):
            raise SystemExit(f"FAIL: {alert.key}: expected {(oracle, oracle_review)}; observed {(route, disposition)}")
        expected_count[route] += 1
        dispositions[disposition] += 1
        if disposition in {"MATCH_FOR_ANALYST", "REVIEW_PRIORITY_MISMATCH"}:
            valid_pairs[(route, proposal["queue"])] += 1
        print(f"PASS: {alert.key}: reference={route}; {disposition}")
    print(f"Reference labels: URGENT={expected_count['URGENT']}, ROUTINE={expected_count['ROUTINE']}, HUMAN_REVIEW={expected_count['HUMAN_REVIEW']}")
    print(f"Dispositions: match={dispositions['MATCH_FOR_ANALYST']}, priority_mismatch={dispositions['REVIEW_PRIORITY_MISMATCH']}, invalid={dispositions['REVIEW_INVALID_PROPOSAL']}, incomplete_input={dispositions['REVIEW_INCOMPLETE_INPUT']}")
    print("Confusion counts for structurally valid proposals and determinate inputs only:")
    for truth in ("URGENT", "ROUTINE"):
        print(f"reference {truth}: proposed URGENT={valid_pairs[(truth, 'URGENT')]}, proposed ROUTINE={valid_pairs[(truth, 'ROUTINE')]}")
    print(f"Verified {len(CASES)} known-answer cases. No actual routing, incident validation or model evaluation performed.")


if __name__ == "__main__":
    main()
