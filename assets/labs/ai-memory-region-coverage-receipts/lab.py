"""In-memory interval exercise; no dumps, real addresses, memory content or external input."""

def coverage(query, intervals, source):
    """Return coverage of synthetic byte-offset interval in one stipulated source."""
    lo, hi = query
    if type(lo) is not int or type(hi) is not int or lo < 0 or hi <= lo:
        return "invalid-query"
    chosen = []
    for s, start, end, verified in intervals:
        if s != source:
            continue
        if type(start) is not int or type(end) is not int or start < 0 or end <= start:
            return "invalid-metadata"
        if verified:
            a, b = max(start, lo), min(end, hi)
            if a < b:
                chosen.append((a, b))
    union = []
    for a, b in sorted(chosen):
        if union and a <= union[-1][1]:
            union[-1] = (union[-1][0], max(b, union[-1][1]))
        else:
            union.append((a, b))
    count = sum(b-a for a,b in union)
    return f"{'full' if count == hi-lo else 'partial' if count else 'unobserved'}:{count}/{hi-lo}"

R = [("S1", 0, 8, True), ("S1", 8, 16, True), ("S1", 24, 32, True),
     ("S1", 16, 24, False), ("S2", 16, 24, True)]
cases = [
    ("one range", (2, 7), R, "S1", "full:5/5"),
    ("adjacent ranges", (4, 12), R, "S1", "full:8/8"),
    ("gap between verified ranges", (12, 28), R, "S1", "partial:8/16"),
    ("unverified range", (16, 24), R, "S1", "unobserved:0/8"),
    ("other source is separate", (16, 24), R, "S2", "full:8/8"),
    ("no matching source", (0, 10), R, "S3", "unobserved:0/10"),
    ("boundary touch", (32, 36), R, "S1", "unobserved:0/4"),
    ("overlap counted once", (0, 16), R+[("S1", 4, 10, True)], "S1", "full:16/16"),
    ("duplicate counted once", (2, 10), R+[R[0]], "S1", "full:8/8"),
    ("not stated range", (40, 48), R, "S1", "unobserved:0/8"),
    ("empty query", (2, 2), R, "S1", "invalid-query"),
    ("reversed range", (6, 2), R, "S1", "invalid-query"),
    ("malformed metadata", (0, 8), R+[("S1", 4, 3, True)], "S1", "invalid-metadata"),
    ("metadata from another source irrelevant", (0, 8), R+[("S2", 4, 3, True)], "S1", "full:8/8"),
]
if __name__ == "__main__":
    for name, query, rows, source, expected in cases:
        observed = coverage(query, rows, source)
        assert observed == expected, (name, observed, expected)
        print(f"{name}: {observed}")
    print(f"PASS {len(cases)} known-answer metadata checks (invented records only)")
