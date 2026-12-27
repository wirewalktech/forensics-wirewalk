#!/usr/bin/env python3
"""Known-answer review gates for synthetic metadata only, not a Volatility parser."""
import json
import hashlib
from pathlib import Path

FIXTURE = Path(__file__).with_name("metadata-cases.json")

def review(record):
    # Gate order reflects this training worksheet, not Volatility behavior.
    if not record["hash_match"]:
        return "HOLD_IMAGE_INTEGRITY"
    if record["acquisition_scope"] != "documented":
        return "HOLD_SOURCE_SCOPE"
    if record["image_os"] != record["symbol_os"]:
        return "HOLD_OS_FAMILY"
    if record["image_arch"] != record["symbol_arch"]:
        return "HOLD_ARCHITECTURE"
    if not record["symbol_provenance"]:
        return "HOLD_SYMBOL_PROVENANCE"
    if not record["symbol_hash_match"]:
        return "HOLD_SYMBOL_INTEGRITY"
    os_family = record["image_os"]
    if os_family == "Windows":
        expected = record["image_identity"]
        actual = record["symbol_identity"]
        if not all(expected.get(k) is not None and actual.get(k) is not None
                   for k in ("pdb_name", "guid", "age")):
            return "HOLD_IDENTITY_UNKNOWN"
        if expected != actual:
            return "HOLD_PDB_IDENTITY"
    elif os_family in ("Linux", "macOS"):
        expected = record["image_identity"].get("banner")
        actual = record["symbol_identity"].get("banner")
        if not expected or not actual:
            return "HOLD_IDENTITY_UNKNOWN"
        if expected != actual:
            return "HOLD_BANNER_IDENTITY"
    else:
        return "HOLD_OS_FAMILY"
    if record["layer_status"] != "resolved":
        return "HOLD_LAYER_REQUIREMENTS"
    return "ELIGIBLE_FOR_SEPARATE_VALIDATION"

def main():
    original = FIXTURE.read_bytes()
    data = json.loads(original)
    assert data["scope"] == "synthetic metadata only"
    counts = {}
    seen = set()
    for entry in data["cases"]:
        case = entry["case"]
        assert case not in seen
        seen.add(case)
        result = review(entry["record"])
        if result != entry["expected"]:
            raise SystemExit(f"FAIL {case}: expected {entry['expected']}; got {result}")
        counts[result] = counts.get(result, 0) + 1
        print(f"{case}: {result}")
    assert FIXTURE.read_bytes() == original
    assert len(seen) == 13
    print("Fixture SHA-256:", hashlib.sha256(original).hexdigest())
    print(f"PASS: {len(seen)}/{len(data['cases'])} known-answer cases; "
          f"{counts['ELIGIBLE_FOR_SEPARATE_VALIDATION']} eligible for independent validation")
    print("No memory image, symbol parser, Volatility plugin or real acquisition tested.")

if __name__ == "__main__":
    main()
