"""Closed, fictional AppLocker review classifier; no EVTX or Windows access."""
from sys import version_info

# Fields are explicitly fictional, normalized observations, not an EVTX schema.
# The channel shorthand is local to this exercise.
CASES = [
    ("a", "applocker", "exe_dll", 8002, "rule_allowed"),
    ("b", "applocker", "exe_dll", 8003, "audit_would_block"),
    ("c", "applocker", "exe_dll", 8004, "enforced_block"),
    ("d", "applocker", "msi_script", 8005, "rule_allowed"),
    ("e", "applocker", "msi_script", 8006, "audit_would_block"),
    ("f", "applocker", "msi_script", 8007, "enforced_block"),
    ("g", "applocker", "exe_dll", 8001, "not_file_decision"),
    ("h", "applocker", "exe_dll", 8000, "not_file_decision"),
    ("i", "another_provider", "exe_dll", 8004, "unclassified"),
    ("j", "applocker", "msi_script", 8004, "unclassified"),
    ("k", "applocker", "packaged", 8028, "unclassified"),
    ("l", "applocker", "exe_dll", 9999, "unclassified"),
]
RULES = {
    ("exe_dll", 8002): "rule_allowed",
    ("exe_dll", 8003): "audit_would_block",
    ("exe_dll", 8004): "enforced_block",
    ("msi_script", 8005): "rule_allowed",
    ("msi_script", 8006): "audit_would_block",
    ("msi_script", 8007): "enforced_block",
}

def classify(provider, channel, event_id):
    if provider != "applocker":
        return "unclassified"
    if event_id in {8000, 8001}:
        return "not_file_decision"
    return RULES.get((channel, event_id), "unclassified")

if __name__ == "__main__":
    print(f"Python {version_info.major}.{version_info.minor}.{version_info.micro}")
    for specimen, provider, channel, event_id, expected in CASES:
        actual = classify(provider, channel, event_id)
        assert actual == expected, specimen
        print(f"{specimen}: {actual}")
    print(f"PASS {len(CASES)}/{len(CASES)} fictional classification assertions")
