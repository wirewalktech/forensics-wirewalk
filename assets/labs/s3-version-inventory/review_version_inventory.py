#!/usr/bin/env python3
"""An offline known-answer review of simplified, fictional S3 page inventories."""
from copy import deepcopy
import platform
import sys

PREFIX, KEY = "training/", "training/report.txt"

def review(pages, *, scope_confirmed=True):
    """Conservative checks for this narrow synthetic fixture, not a provider parser."""
    if not scope_confirmed or not pages:
        return "scope_unresolved"
    expected_marker = ("", "")
    seen_markers, seen_ids, rows = set(), set(), []
    for i, page in enumerate(pages):
        if page["Prefix"] != PREFIX or page["CommonPrefixes"]:
            return "scope_unresolved"
        marker = page["KeyMarker"], page["VersionIdMarker"]
        if marker != expected_marker or marker in seen_markers:
            return "page_chain_unresolved"
        seen_markers.add(marker)
        for kind in ("Versions", "DeleteMarkers"):
            for item in page[kind]:
                if not item["Key"].startswith(PREFIX):
                    return "scope_unresolved"
                version = item["VersionId"]
                if not isinstance(version, str) or not version:
                    return "version_id_unresolved"
                item_id = (item["Key"], version)
                if item_id in seen_ids:
                    return "duplicate_identity"
                seen_ids.add(item_id)
                if item["Key"] == KEY:
                    rows.append((kind, version, item["IsLatest"]))
        last_page = i == len(pages) - 1
        if page["IsTruncated"]:
            if last_page or not page.get("NextKeyMarker") or not page.get("NextVersionIdMarker"):
                return "page_chain_unresolved"
            expected_marker = page["NextKeyMarker"], page["NextVersionIdMarker"]
        elif not last_page:
            return "page_chain_unresolved"
    if not rows:
        return "key_not_listed"
    if any(type(latest) is not bool for _, _, latest in rows):
        return "latest_state_unresolved"
    latest = [r for r in rows if r[2]]
    if len(latest) != 1:
        return "latest_state_unresolved"
    if latest[0][0] == "DeleteMarkers":
        return "marker_with_prior_data" if any(r[0] == "Versions" for r in rows) else "marker_only"
    if latest[0][1] == "null":
        return "current_null_version"
    return "current_version_metadata"

def fixture_cases():
    def record(version, latest=False, key=KEY):
        return {"Key": key, "VersionId": version, "IsLatest": latest}

    def page(versions=(), markers=(), **kwargs):
        p = {"Prefix": PREFIX, "CommonPrefixes": [], "KeyMarker": "",
             "VersionIdMarker": "", "IsTruncated": False,
             "Versions": list(versions), "DeleteMarkers": list(markers)}
        p.update(kwargs)
        return p

    first = page(markers=[record("marker-b", True)], IsTruncated=True,
                 NextKeyMarker=KEY, NextVersionIdMarker="marker-b")
    second = page(versions=[record("version-a")], KeyMarker=KEY, VersionIdMarker="marker-b")
    wrong_marker = deepcopy(second)
    wrong_marker["VersionIdMarker"] = "wrong"
    duplicates = deepcopy(second)
    duplicates["DeleteMarkers"] = [record("marker-b")]
    missing_next = deepcopy(first)
    missing_next.pop("NextVersionIdMarker")
    return [
        ("hidden_prior_version", [first, second], True, "marker_with_prior_data"),
        ("only_first_page", [first], True, "page_chain_unresolved"),
        ("missing_version_marker", [missing_next, second], True, "page_chain_unresolved"),
        ("wrong_marker", [first, wrong_marker], True, "page_chain_unresolved"),
        ("repeated_identity", [first, duplicates], True, "duplicate_identity"),
        ("marker_only", [page(markers=[record("marker-a", True)])], True, "marker_only"),
        ("current_version", [page([record("version-b", True), record("version-a")])], True, "current_version_metadata"),
        ("current_null", [page([record("null", True)])], True, "current_null_version"),
        ("latest_missing", [page([record("v1")])], True, "latest_state_unresolved"),
        ("two_latest", [page([record("v1", True)], [record("marker-a", True)])], True, "latest_state_unresolved"),
        ("missing_version_id", [page([record("", True)])], True, "version_id_unresolved"),
        ("wrong_prefix", [page([record("v1", True, "outside/scope.txt")])], True, "scope_unresolved"),
        ("rolled_up_prefix", [page(CommonPrefixes=["training/sub/"])], True, "scope_unresolved"),
        ("key_not_listed", [page([record("v1", True, "training/other.txt")])], True, "key_not_listed"),
        ("unknown_scope", [page([record("v1", True)])], False, "scope_unresolved"),
    ]

def main():
    print(f"Python {platform.python_version()} ({platform.system()} {platform.machine()})")
    checks = fixture_cases()
    for name, pages, scoped, expected in checks:
        actual = review(pages, scope_confirmed=scoped)
        if actual != expected:
            print(f"FAIL {name}: {actual} != {expected}", file=sys.stderr)
            return 1
        print(f"PASS {name}: {actual}")
    print(f"{len(checks)}/{len(checks)} known-answer cases; no AWS requests")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
