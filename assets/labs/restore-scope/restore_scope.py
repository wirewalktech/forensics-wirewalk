#!/usr/bin/env python3
"""Known-answer restore-scope fixture. Generates only synthetic files in a new temp directory."""
import hashlib
import json
import platform
import shutil
import sys
import tempfile
from pathlib import Path

FILES = {
    "data/receipts.csv": b"id,total\n1,12\n2,31\n",
    "config/schema-version.txt": b"schema=2\n",
    "config/currency.txt": b"USD\n",
}

def manifest(root):
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*")) if p.is_file()
    }

def assess(expected, actual):
    return {
        "matching": sorted(k for k in expected.keys() & actual.keys() if expected[k] == actual[k]),
        "missing": sorted(expected.keys() - actual.keys()),
        "changed": sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k]),
        "unexpected": sorted(actual.keys() - expected.keys()),
    }

def main():
    if not __debug__:
        raise RuntimeError('Run without Python optimization; validation assertions are required')
    if len(sys.argv) != 1:
        raise SystemExit('No arguments accepted: this lab creates its own synthetic data')
    with tempfile.TemporaryDirectory(prefix="wirewalk-restore-") as temp:
        root = Path(temp)
        source = root / "source"
        for name, content in FILES.items():
            target = source / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        reference = manifest(source)
        # A generated directory-copy stand-in for a backup; not a backup product.
        backup = root / "backup"
        shutil.copytree(source, backup)
        results = {}
        variants = ("complete", "missing-config", "stale-config", "extra-file")
        for case in variants:
            dest = root / case
            shutil.copytree(backup, dest)
            if case == "missing-config":
                (dest / "config/currency.txt").unlink()
            elif case == "stale-config":
                (dest / "config/schema-version.txt").write_bytes(b"schema=1\n")
            elif case == "extra-file":
                (dest / "unexpected.txt").write_bytes(b"obsolete fixture\n")
            results[case] = assess(reference, manifest(dest))
        # Explicit known-answer controls; do not rely on a printed success message.
        assert len(reference) == 3
        assert results["complete"] == {
            "matching": sorted(FILES), "missing": [], "changed": [], "unexpected": []
        }
        assert results["missing-config"]["missing"] == ["config/currency.txt"]
        assert len(results["missing-config"]["matching"]) == 2
        assert results["stale-config"]["changed"] == ["config/schema-version.txt"]
        assert len(results["stale-config"]["matching"]) == 2
        assert results["extra-file"]["unexpected"] == ["unexpected.txt"]
        assert len(results["extra-file"]["matching"]) == 3
        assert manifest(source) == reference == manifest(backup)
        for case, result in results.items():
            print(case, " ".join(f"{key}={len(value)}" for key,value in result.items()))
        print("source and backup content manifest unchanged")
        print("Python", platform.python_version(), platform.system())
        print("PASS: 9 known-answer assertions")
        print(json.dumps({"reference_sha256": reference, "comparisons": results}, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
