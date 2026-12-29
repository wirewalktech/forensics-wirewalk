#!/usr/bin/env python3
"""Offline decisions over invented, already-normalized metadata. No tokens or I/O."""
from dataclasses import dataclass, replace
import platform


@dataclass(frozen=True)
class Review:
    trusted_validation: bool = True
    audience: str = "training-catalog"
    principal: str = "reader-a"
    tenant: str = "team-a"
    resource_tenant: str = "team-a"
    scope: str = "catalog.read"
    action: str = "read_checklist"
    grant: str = "read_checklist"
    policy_revision: str = "r3"
    grant_revision: str = "r3"
    grant_current: bool = True
    approval: bool = False
    downstream_identity: str = "catalog-service"
    forwards_inbound: bool = False


# Illustrative application policy, not a definition of MCP scope names.
POLICY = {
    "read_checklist": ("catalog.read", False),
    "prepare_draft": ("catalog.draft", True),
}


def decide(review):
    # A real trusted verifier establishes validity and audience from authenticated
    # issuer data. Here all fields are invented facts, not untrusted claim input.
    if not review.trusted_validation:
        return "unvalidated_metadata"
    if review.audience != "training-catalog":
        return "wrong_audience"
    if review.principal != "reader-a":
        return "unknown_principal"
    if review.tenant != review.resource_tenant or review.tenant != "team-a":
        return "tenant_mismatch"
    if review.action not in POLICY:
        return "unapproved_action"
    required_scope, needs_approval = POLICY[review.action]
    if review.scope != required_scope:
        return "scope_missing"
    if review.grant != review.action or not review.grant_current:
        return "grant_missing_or_stale"
    if review.policy_revision != "r3" or review.grant_revision != review.policy_revision:
        return "policy_revision_mismatch"
    if needs_approval and not review.approval:
        return "approval_required"
    if review.forwards_inbound:
        return "credential_passthrough_forbidden"
    if review.downstream_identity != "catalog-service":
        return "downstream_identity_mismatch"
    return "allow_simulated"


def main():
    base = Review()
    draft = replace(base, action="prepare_draft", scope="catalog.draft",
                    grant="prepare_draft", approval=True)
    # Independent, hand-labelled expected outcomes, including positive controls.
    cases = [
        ("approved read", base, "allow_simulated"),
        ("approved draft", draft, "allow_simulated"),
        ("validation not established", replace(base, trusted_validation=False), "unvalidated_metadata"),
        ("recipient mismatch", replace(base, audience="other-catalog"), "wrong_audience"),
        ("unknown principal", replace(base, principal="reader-b"), "unknown_principal"),
        ("resource in another team", replace(base, resource_tenant="team-b"), "tenant_mismatch"),
        ("unapproved operation", replace(base, action="unknown"), "unapproved_action"),
        ("scope mismatch", replace(draft, scope="catalog.read"), "scope_missing"),
        ("grant for different operation", replace(draft, grant="read_checklist"), "grant_missing_or_stale"),
        ("expired or revoked grant", replace(base, grant_current=False), "grant_missing_or_stale"),
        ("grant revision stale", replace(base, grant_revision="r2"), "policy_revision_mismatch"),
        ("unapproved policy revision", replace(base, policy_revision="r4", grant_revision="r4"), "policy_revision_mismatch"),
        ("draft absent approval", replace(draft, approval=False), "approval_required"),
        ("credential forwarding", replace(base, forwards_inbound=True), "credential_passthrough_forbidden"),
        ("downstream identity mismatch", replace(base, downstream_identity="other-service"), "downstream_identity_mismatch"),
        ("audience and scope correct, grant absent", replace(draft, grant=""), "grant_missing_or_stale"),
    ]
    print("Python", platform.python_version())
    failures = 0
    for title, case, expected in cases:
        observed = decide(case)
        match = observed == expected
        failures += not match
        print(f"{'PASS' if match else 'FAIL'} | {title}: {observed}")
    print(f"{len(cases) - failures}/{len(cases)} known-answer cases matched")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
