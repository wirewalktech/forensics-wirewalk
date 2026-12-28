"""Check an invented three-file bundle; never load or execute model files.

The expected inventory was independently computed with sha256sum from the
original harmless byte strings. This does not verify authentic attestations.
"""
from hashlib import sha256
from pathlib import Path
from platform import machine, python_implementation, python_version, system
from tempfile import TemporaryDirectory

BASE = {
    "settings.txt": b"schema=demo-1\n",
    "labels.txt": b"red\nblue\n",
    "weights-placeholder.txt": b"not model weights\n",
}
EXPECTED = {
    "settings.txt": "db2320601fb8b445e9885d7ad12018664737911cc5d8c8681eba792720101711",
    "labels.txt": "3af00c748ba328d2dede76936248d6bcdc8d4617a27d1b725c4025f3fdee43d1",
    "weights-placeholder.txt": "206f81bb8676d4e69637ff0f751ed461156198e821b2c8b4c802f1c2b7b07936",
}


def audit(directory):
    items = {p.name: p for p in directory.iterdir()}
    # The transaction operates only on lab-created, stable directories. It is
    # not a hardened file opener for concurrent/untrusted directory contents.
    if set(items) != set(EXPECTED):
        missing = sorted(set(EXPECTED) - set(items))
        unexpected = sorted(set(items) - set(EXPECTED))
        return f"MEMBER_SET_MISMATCH: missing={','.join(missing) or '-'}; unexpected={','.join(unexpected) or '-'}"
    for name in sorted(EXPECTED):
        member = items[name]
        if member.is_symlink() or not member.is_file():
            return f"UNSUPPORTED_TYPE: {name}"
        with member.open("rb") as stream:
            digest = sha256()
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
        if digest.hexdigest() != EXPECTED[name]:
            return f"DIGEST_MISMATCH: {name}"
    return "INVENTORY_MATCH"


def run():
    cases = [
        ("baseline", BASE, None, "INVENTORY_MATCH"),
        ("different_order", dict(reversed(list(BASE.items()))), None, "INVENTORY_MATCH"),
        ("configuration_changed", BASE | {"settings.txt": b"schema=demo-2\n"}, None, "DIGEST_MISMATCH: settings.txt"),
        ("labels_changed", BASE | {"labels.txt": b"red\ngreen\n"}, None, "DIGEST_MISMATCH: labels.txt"),
        ("missing_member", {k: v for k, v in BASE.items() if k != "weights-placeholder.txt"}, None, "MEMBER_SET_MISMATCH: missing=weights-placeholder.txt; unexpected=-"),
        ("unexpected_member", BASE | {"notes.txt": b"unlisted note\n"}, None, "MEMBER_SET_MISMATCH: missing=-; unexpected=notes.txt"),
        ("renamed_member", {k: v for k, v in BASE.items() if k != "labels.txt"} | {"label.txt": BASE["labels.txt"]}, None, "MEMBER_SET_MISMATCH: missing=labels.txt; unexpected=label.txt"),
        ("directory_not_file", {k: v for k, v in BASE.items() if k != "labels.txt"}, "labels.txt", "UNSUPPORTED_TYPE: labels.txt"),
        ("line_endings", BASE | {"labels.txt": b"red\r\nblue\r\n"}, None, "DIGEST_MISMATCH: labels.txt"),
    ]
    print(f"Runtime: {python_implementation()} {python_version()}; {system()} {machine()}")
    failures = 0
    for label, values, folder, expected in cases:
        with TemporaryDirectory(prefix="ww-inventory-") as name:
            root = Path(name)
            for file, value in values.items():
                (root / file).write_bytes(value)
            if folder:
                (root / folder).mkdir()
            observed = audit(root)
        matched = observed == expected
        print(f"{'PASS' if matched else 'FAIL'}: {label}: {observed}")
        if not matched:
            print(f"  expected: {expected}")
            failures += 1
    print(f"{len(cases) - failures}/{len(cases)} known answers matched.")
    print("Inert text only; no model loaded, signature checked or deployment authorized.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(run())
