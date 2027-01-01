"""In-memory FAT32 field worksheet. No disk input, image parsing or repair."""
import struct
import platform

UNKNOWN = 0xffffffff
CLUSTERS = 70000
SIG1 = 0x41615252
SIG2 = 0x61417272

def sector(count, hint, corrupt=False):
    out = bytearray(512)
    for offset, value in ((0, SIG1), (484, 0 if corrupt else SIG2),
                          (488, count), (492, hint), (508, 0xaa550000)):
        struct.pack_into("<I", out, offset, value)
    return bytes(out)

def advisory(raw, clusters):
    if len(raw) != 512:
        return ("incomplete", None, None)
    at = lambda i: struct.unpack_from("<I", raw, i)[0]
    if (at(0), at(484)) != (SIG1, SIG2):
        return ("bad-signature", None, None)
    count, hint = at(488), at(492)
    count = None if count == UNKNOWN or count > clusters else count
    hint = None if hint == UNKNOWN or not 2 <= hint <= clusters + 1 else hint
    return ("fields-readable", count, hint)

def scan(words, clusters):
    if len(words) != clusters + 2:
        return None
    return sum((word & 0x0fffffff) == 0 for word in words[2:])

def main():
    # First two entries are reserved, not data-cluster slots. Entire fixture is fictional.
    fat = [0x0ffffff8, 0x0fffffff] + [0] * CLUSTERS
    fat[2], fat[3], fat[4], fat[5] = 4, 0x0fffffff, 0x0ffffff7, 0x10000000
    exact = CLUSTERS - 3
    rows = [
        ("zero count retained", advisory(sector(0, 2), CLUSTERS), ("fields-readable", 0, 2)),
        ("unknown sentinels", advisory(sector(UNKNOWN, UNKNOWN), CLUSTERS), ("fields-readable", None, None)),
        ("out-of-range count", advisory(sector(CLUSTERS + 1, 3), CLUSTERS), ("fields-readable", None, 3)),
        ("hint below data range", advisory(sector(4, 1), CLUSTERS), ("fields-readable", 4, None)),
        ("hint above data range", advisory(sector(4, CLUSTERS + 2), CLUSTERS), ("fields-readable", 4, None)),
        ("bad signature", advisory(sector(3, 4, True), CLUSTERS), ("bad-signature", None, None)),
        ("truncated sector", advisory(sector(3, 4)[:490], CLUSTERS), ("incomplete", None, None)),
        ("count complete selected FAT", scan(fat, CLUSTERS), exact),
        ("incomplete FAT refused", scan(fat[:-1], CLUSTERS), None),
        ("valid stale advisory differs", advisory(sector(exact + 1, 2), CLUSTERS)[1] != scan(fat, CLUSTERS), True),
        ("hint may point at allocated word", fat[advisory(sector(exact, 2), CLUSTERS)[2]] & 0x0fffffff != 0, True),
        ("reserved high bits not allocation state", fat[5] & 0x0fffffff, 0),
    ]
    print("Python", platform.python_version(), "synthetic FAT32-entry worksheet")
    for label, got, expected in rows:
        if got != expected:
            raise AssertionError(f"{label}: {got!r} != {expected!r}")
        print(f"PASS {label}: {got}")
    print(f"{len(rows)} known-answer checks; no native image or filesystem examined")


if __name__ == "__main__":
    main()
