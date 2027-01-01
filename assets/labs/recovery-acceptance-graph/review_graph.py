#!/usr/bin/env python3
"""Closed synthetic acceptance graph exercise. No paths or external inputs."""
from graphlib import TopologicalSorter, CycleError
import platform

GRAPH = {
    "Identity": (),
    "Catalog": (),
    "Database": ("Identity", "Catalog"),
    "Orders": ("Database", "Identity"),
}
EXPECTED = set(GRAPH)
# A claimed accepted node needs reviewed local evidence plus accepted dependencies.
RECORDS = {"Identity": "verified", "Catalog": "verified",
           "Database": "verified", "Orders": "verified"}


def review(graph, evidence):
    if set(graph) != EXPECTED:
        return {"graph": "inventory-mismatch"}
    if set(evidence) - EXPECTED:
        return {"graph": "unexpected-evidence"}
    if any(len(set(parents)) != len(parents)
           for parents in graph.values()):
        return {"graph": "duplicate-dependency"}
    if any(parent not in EXPECTED for parents in graph.values()
           for parent in parents):
        return {"graph": "unknown-dependency"}
    if set(evidence.values()) - {"verified", "failed", "unknown"}:
        return {"graph": "invalid-evidence-status"}
    try:
        order = tuple(TopologicalSorter(graph).static_order())
    except CycleError:
        return {"graph": "dependency-cycle"}
    if any(set(graph[n]) != set(GRAPH[n]) for n in EXPECTED):
        return {"graph": "dependency-set-mismatch"}
    results = {}
    for node in order:
        if evidence.get(node) == "failed":
            results[node] = "local-failure"
        elif evidence.get(node) != "verified":
            results[node] = "local-evidence-missing"
        elif any(results[parent] != "eligible"
                 for parent in graph[node]):
            results[node] = "dependency-hold"
        else:
            results[node] = "eligible"
    return results


CASES = (
    ("complete", GRAPH, RECORDS, dict.fromkeys(GRAPH, "eligible")),
    ("missing-catalog", GRAPH,
     {n: v for n, v in RECORDS.items() if n != "Catalog"},
     {"Identity": "eligible", "Catalog": "local-evidence-missing",
      "Database": "dependency-hold", "Orders": "dependency-hold"}),
    ("database-failed", GRAPH, dict(RECORDS, Database="failed"),
     {"Identity": "eligible", "Catalog": "eligible",
      "Database": "local-failure", "Orders": "dependency-hold"}),
    ("unknown-identity", GRAPH, dict(RECORDS, Identity="unknown"),
     {"Identity": "local-evidence-missing", "Catalog": "eligible",
      "Database": "dependency-hold", "Orders": "dependency-hold"}),
    ("invented-service", dict(GRAPH, Database=("Identity", "Magic")),
     RECORDS, {"graph": "unknown-dependency"}),
    ("missing-node", {n: deps for n, deps in GRAPH.items() if n != "Catalog"},
     RECORDS, {"graph": "inventory-mismatch"}),
    ("omitted-approved-edge", dict(GRAPH, Database=("Identity",)),
     RECORDS, {"graph": "dependency-set-mismatch"}),
    ("cycle", dict(GRAPH, Catalog=("Orders",)), RECORDS,
     {"graph": "dependency-cycle"}),
    ("duplicate-edge", dict(GRAPH, Database=("Identity", "Identity")),
     RECORDS, {"graph": "duplicate-dependency"}),
    ("invented-status", GRAPH, dict(RECORDS, Orders="probably-ready"),
     {"graph": "invalid-evidence-status"}),
    ("extra-evidence", GRAPH, dict(RECORDS, Added="verified"),
     {"graph": "unexpected-evidence"}),
)
for label, graph, evidence, expected in CASES:
    result = review(graph, evidence)
    if result != expected:
        raise AssertionError((label, result, expected))
    print(label + ": " + ", ".join(f"{k}={v}"
          for k, v in sorted(result.items())))
print(f"{platform.python_implementation()} {platform.python_version()} {platform.system()}")
print(f"PASS: {len(CASES)} known-answer graph cases")
