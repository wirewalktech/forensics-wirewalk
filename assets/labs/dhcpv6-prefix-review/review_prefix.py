"""Review only the adjacent fictional classroom records; no network or packet input."""
from pathlib import Path
from ipaddress import IPv6Network, IPv6Address
import json

def classify(c):
    if c["record_kind"] != "interpreted_delegation":
        return "NOT_DELEGATION_EVIDENCE"
    if c["domain"] != c["observation_domain"]:
        return "DOMAIN_MISMATCH"
    if c["kind"] != "IA_PD":
        return "NOT_PREFIX_ASSOCIATION"
    if c["iaid"] is None or not c["duid"]:
        return "IDENTITY_CONTEXT_INCOMPLETE"
    if not c["receipt_known"]:
        return "RECEPTION_TIME_UNRESOLVED"
    pref, valid = c["preferred"], c["valid"]
    if type(pref) is not int or type(valid) is not int or not (0 <= pref <= valid <= 0xffffffff):
        return "LIFETIME_UNSUPPORTED"
    # Infinity requires special handling; this finite exercise does not infer an interval.
    if valid == 0xffffffff:
        return "INFINITE_LIFETIME_REVIEW"
    if not c["history_qualified"]:
        return "INTERVENING_STATE_UNKNOWN"
    if IPv6Address(c["observed_address"]) not in IPv6Network(c["prefix"], strict=True):
        return "ADDRESS_OUTSIDE_PREFIX"
    elapsed = c["elapsed"]
    if elapsed < 0 or elapsed >= valid:
        return "OUTSIDE_VALID_INTERVAL"
    if elapsed >= pref:
        return "WITHIN_DEPRECATED_PREFIX_CANDIDATE"
    return "WITHIN_PREFERRED_PREFIX_CANDIDATE"

def main():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    passed = 0
    for c in cases:
        actual = classify(c)
        assert actual == c["expected"], (c["id"], actual, c["expected"])
        print(f'{c["id"]}: {actual}')
        passed += 1
    print(f"PASS {passed}/{len(cases)} known-answer classifications; no native DHCPv6 implementation tested.")

if __name__ == "__main__":
    main()
