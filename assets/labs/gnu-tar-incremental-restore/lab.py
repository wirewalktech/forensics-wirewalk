"""Self-created ordinary files and archives only, in an exclusive temp tree."""
from pathlib import Path
import os
import platform
import shutil
import subprocess
import tempfile
import time

TAR = shutil.which("tar")
if not TAR:
    raise SystemExit("GNU tar is required")
ENV = {"PATH":os.defpath, "LC_ALL":"C", "TZ":"UTC"}
version = subprocess.check_output([TAR, "--version"], env=ENV, text=True).splitlines()[0]
if not version.startswith("tar (GNU tar)"):
    raise SystemExit("GNU tar is required; other implementations are not covered")
print(f"CPython {platform.python_version()}; {version}")

def run(cwd, *args):
    # No shell, no user-supplied paths or archive bytes, no inherited TAR_OPTIONS.
    subprocess.run([TAR, *map(str,args)], cwd=cwd, env=ENV, check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)

with tempfile.TemporaryDirectory(prefix="ww-tar-classroom-") as name:
    root = Path(name)
    for d in ("source","full_target","delta_target","chain_target"):
        (root/d).mkdir()
    src = root/"source"
    for file, contents in {"change.txt":"first\n", "keep.txt":"stable\n", "old.txt":"old\n"}.items():
        (src/file).write_text(contents)
    run(root, "--create", "--file", root/"full.tar",
        "--listed-incremental", root/"state.snar", "source")
    # Distinct timestamp interval for tar's change detection; not a timing benchmark.
    time.sleep(1.2)
    (src/"change.txt").write_text("second\n")
    (src/"new.txt").write_text("added\n")
    (src/"old.txt").unlink()  # Self-created classroom source only.
    run(root, "--create", "--file", root/"delta.tar",
        "--listed-incremental", root/"state.snar", "source")
    run(root/"full_target", "--extract", "--incremental", "--file", root/"full.tar")
    run(root/"delta_target", "--extract", "--incremental", "--file", root/"delta.tar")
    run(root/"chain_target", "--extract", "--incremental", "--file", root/"full.tar")
    run(root/"chain_target", "--extract", "--incremental", "--file", root/"delta.tar")
    def inventory(base):
        return {p.name: p.read_text() for p in base.iterdir() if p.is_file()}
    full = inventory(root/"full_target/source")
    delta = inventory(root/"delta_target/source")
    chain = inventory(root/"chain_target/source")
    expected_full = {"change.txt":"first\n","keep.txt":"stable\n","old.txt":"old\n"}
    expected_final = {"change.txt":"second\n","keep.txt":"stable\n","new.txt":"added\n"}
    checks = [
        ("base captures first state", full == expected_full),
        ("source reaches intended second state", inventory(src) == expected_final),
        ("delta alone contains changed file", delta.get("change.txt") == "second\n"),
        ("delta alone contains added file", delta.get("new.txt") == "added\n"),
        ("delta alone is missing inherited unchanged file", "keep.txt" not in delta),
        ("delta alone is not complete second state", delta != expected_final),
        ("base plus delta equals second-state file inventory and content", chain == expected_final),
        ("incremental restore removed old self-created file", "old.txt" not in chain),
        ("unchanged file comes from base", chain.get("keep.txt") == "stable\n"),
        ("changed file is second version", chain.get("change.txt") == "second\n"),
    ]
    for label, ok in checks:
        assert ok, label
        print("PASS", label)
    print("Base names:", ", ".join(sorted(full)))
    print("Delta-only names:", ", ".join(sorted(delta)))
    print("Chain names:", ", ".join(sorted(chain)))
    print(f"PASS {len(checks)}/{len(checks)} known answers")
