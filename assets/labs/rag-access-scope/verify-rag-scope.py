#!/usr/bin/env python3
"""Offline known-answer test of an invented RAG context-selection policy.

No model, embeddings, authentication, files, network or real permissions.
The score and identifiers are fabricated; this is not production middleware.
"""
from dataclasses import dataclass, replace
from collections import Counter
import platform

@dataclass(frozen=True)
class Identity:
    tenant: str
    groups: frozenset[str]

@dataclass(frozen=True)
class Source:
    tenant: str
    revision: int
    permission_revision: int
    groups: frozenset[str]

@dataclass(frozen=True)
class Chunk:
    doc_id: str
    chunk_id: str
    tenant: str
    revision: int
    permission_revision: int
    groups: frozenset[str] | None
    score: int

def context(identity, index, sources, k=1):
    """Return IDs only: reject ambiguity and check authority before ranking.

    sources=None represents an unavailable authority. Identities and scores
    are pre-established test values, not attacker-controlled inputs.
    """
    if identity is None or sources is None or k < 1:
        return ()
    duplicates = Counter((c.doc_id, c.chunk_id) for c in index)
    eligible = []
    for c in index:
        if duplicates[(c.doc_id, c.chunk_id)] != 1:
            continue
        if c.tenant != identity.tenant or c.groups is None:
            continue
        s = sources.get(c.doc_id)
        if s is None or s.tenant != identity.tenant:
            continue
        if (s.revision, s.permission_revision, s.groups) != (
            c.revision, c.permission_revision, c.groups
        ):
            continue
        if not identity.groups.intersection(s.groups):
            continue
        eligible.append(c)
    ranked = sorted(eligible, key=lambda c: (-c.score, c.doc_id, c.chunk_id))
    return tuple(f"{c.doc_id}/{c.chunk_id}" for c in ranked[:k])

def main():
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; "
          f"{platform.system()} {platform.machine()}")
    group = frozenset({"readers"})
    review = frozenset({"reviewers"})
    alpha = Identity("tenant-a", group)
    beta = Identity("tenant-b", group)  # same local group name, different tenant
    sources = {
        "a-guide": Source("tenant-a", 1, 1, group),
        "a-review": Source("tenant-a", 1, 1, review),
        "b-guide": Source("tenant-b", 1, 1, group),
    }
    a1 = Chunk("a-guide", "c1", "tenant-a", 1, 1, group, 50)
    a2 = replace(a1, chunk_id="c2", score=40)
    ar = Chunk("a-review", "c1", "tenant-a", 1, 1, review, 90)
    b1 = Chunk("b-guide", "c1", "tenant-b", 1, 1, group, 100)
    index = (a1, a2, ar, b1)
    revoked = {**sources, "a-guide": replace(sources["a-guide"],
                                           permission_revision=2, groups=review)}
    refreshed = tuple(replace(c, permission_revision=2, groups=review)
                      if c.doc_id == "a-guide" else c for c in index)
    gone = {key: value for key, value in sources.items() if key != "a-guide"}
    changed = {**sources, "a-guide": replace(sources["a-guide"], revision=2)}
    tests = (
        ("authorized A, restricted higher scores excluded", alpha, index, sources, 1, ("a-guide/c1",)),
        ("authorized B, same group label isolated", beta, index, sources, 1, ("b-guide/c1",)),
        ("two authorized sibling chunks", alpha, index, sources, 3, ("a-guide/c1", "a-guide/c2")),
        ("different allowed group, same tenant", Identity("tenant-a", review), index,
         sources, 1, ("a-review/c1",)),
        ("no permitted group", Identity("tenant-a", frozenset()), index, sources, 1, ()),
        ("missing identity", None, index, sources, 1, ()),
        ("unavailable permission authority", alpha, index, None, 1, ()),
        ("missing indexed ACL", alpha, (replace(a1, groups=None),), sources, 1, ()),
        ("mismatched indexed ACL, same revision", alpha, (replace(ar, groups=group),), sources, 1, ()),
        ("ambiguous duplicate chunk", alpha, (a1, a1), sources, 1, ()),
        ("removed source, stale index", alpha, index, gone, 1, ()),
        ("changed content revision, stale index", alpha, index, changed, 1, ()),
        ("revoked grant, stale index", alpha, index, revoked, 1, ()),
        ("revoked grant, refreshed index", alpha, refreshed, revoked, 1, ()),
        ("new group, refreshed index", Identity("tenant-a", review), refreshed,
         revoked, 3, ("a-review/c1", "a-guide/c1", "a-guide/c2")),
        ("original snapshot untouched", alpha, index, sources, 1, ("a-guide/c1",)),
    )
    empty = 0
    for name, identity, chunks, authority, k, expected in tests:
        got = context(identity, chunks, authority, k)
        if got != expected:
            raise SystemExit(f"FAIL: {name}: expected {expected!r}, got {got!r}")
        empty += not got
        print(f"PASS: {name}: {', '.join(got) or '(empty)'}")
    print(f"Verified: {len(tests)} known-answer cases; {empty} empty contexts; "
          f"{len(tests)-empty} nonempty contexts")

if __name__ == "__main__":
    main()
