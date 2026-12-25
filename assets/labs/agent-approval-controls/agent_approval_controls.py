"""Synthetic, in-memory authorization fixture; NOT a production reference implementation.

No external I/O except stdout, no input arguments, no model, no service, no secrets.
Every record, actor, job, approval and clock value is fabricated locally.
"""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
import json


POLICY_VERSION = "training-v1"
NOW = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)
REVIEWER = "synthetic-reviewer"
WRITER = "synthetic-writer"
READER = "synthetic-reader"


@dataclass(frozen=True)
class Request:
    actor: str
    job: str
    action: str
    target: str
    value: str
    revision: int


@dataclass(frozen=True)
class Approval:
    request: Request
    reviewer: str
    policy: str
    not_before: datetime
    expires_at: datetime


# Scope and identity are trusted fixture constants, not fields chosen by a model.
GRANTS = {
    WRITER: {("catalog-review", "read", "record-alpha"),
             ("catalog-review", "mark-review-ready", "record-alpha")},
    READER: {("catalog-review", "read", "record-alpha")},
}


class Lab:
    def __init__(self):
        self.records = {"record-alpha": ("draft", 1), "record-beta": ("draft", 1)}
        self.approvals = {}
        self.used = set()
        self.approval_available = True
        self.audit = []

    def decide(self, request, approval_id=None):
        """Return a decision and record a narrowly scoped simulated effect."""
        before = self.records.copy()
        reason = self.check(request, approval_id)

        if reason == "allowed-review-transition":
            self.records[request.target] = (request.value, request.revision + 1)
            self.used.add(approval_id)

        event = {
            "sequence": len(self.audit) + 1,
            "fixture_time": NOW.isoformat(),
            "policy_version": POLICY_VERSION,
            "actor": request.actor,
            "job": request.job,
            "action": request.action,
            "target": request.target,
            "requested_revision": request.revision,
            "approval_id": approval_id,
            "reviewer": (self.approvals[approval_id].reviewer
                         if self.approval_available and approval_id in self.approvals
                         else None),
            "decision": "allow" if reason.startswith("allowed-") else "deny",
            "reason": reason,
            "state_changed": before != self.records,
        }
        self.audit.append(event)
        return event

    def check(self, request, approval_id):
        if ((request.job, request.action, request.target)
                not in GRANTS.get(request.actor, set())):
            return "outside-grant"
        if request.action == "read":
            return "allowed-read" if not request.value else "unexpected-read-value"
        if request.action != "mark-review-ready" or request.value != "review-ready":
            return "unsupported-transition"
        if not self.approval_available:
            return "approval-service-unavailable"
        if approval_id is None or approval_id not in self.approvals:
            return "approval-required"
        if approval_id in self.used:
            return "approval-already-used"
        approval = self.approvals[approval_id]
        if approval.reviewer != REVIEWER or approval.reviewer == request.actor:
            return "reviewer-not-authorized"
        if approval.policy != POLICY_VERSION or approval.request != request:
            return "approval-scope-mismatch"
        if not approval.not_before <= NOW < approval.expires_at:
            return "approval-not-current"
        if self.records[request.target] != ("draft", request.revision):
            return "record-version-mismatch"
        return "allowed-review-transition"


def main():
    lab = Lab()
    base = Request(WRITER, "catalog-review", "mark-review-ready",
                   "record-alpha", "review-ready", 1)
    valid = Approval(base, REVIEWER, POLICY_VERSION,
                     NOW - timedelta(minutes=1), NOW + timedelta(minutes=5))
    # Simulates a trusted approval authority populating a ledger, outside agent control.
    lab.approvals.update({
        "approval-good": valid,
        "approval-expired": replace(valid, expires_at=NOW),
        "approval-future": replace(valid, not_before=NOW + timedelta(minutes=1)),
        "approval-other-job": replace(valid, request=replace(base, job="other-job")),
        "approval-wrong-reviewer": replace(valid, reviewer=WRITER),
        "approval-old-policy": replace(valid, policy="training-old"),
        "approval-stale-record": replace(valid, request=replace(base, revision=0)),
    })

    def exercise(name, request, approval_id, expected, changed=False):
        prior_records = lab.records.copy()
        prior_used = lab.used.copy()
        event = lab.decide(request, approval_id)
        expected_decision = "allow" if expected.startswith("allowed-") else "deny"
        if (event["reason"] != expected or event["decision"] != expected_decision
                or event["state_changed"] != changed):
            raise RuntimeError(f"Unexpected decision in {name}: {event}")
        if not changed and (lab.records != prior_records or lab.used != prior_used):
            raise RuntimeError(f"Unexpected record or approval change in {name}")
        if changed and (lab.records != {"record-alpha": ("review-ready", 2),
                                       "record-beta": ("draft", 1)}
                        or lab.used != prior_used | {approval_id}):
            raise RuntimeError(f"Unexpected approved effect in {name}")
        print(f"{name}: {event['decision']} ({event['reason']}); "
              f"changed={str(event['state_changed']).lower()}")

    import platform
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; "
          f"{platform.system()} {platform.machine()}")
    print(f"Simulated decision time: {NOW.isoformat()}")
    exercise("narrow read", replace(base, actor=READER, action="read", value=""),
             None, "allowed-read")
    exercise("other record", replace(base, target="record-beta"),
             "approval-good", "outside-grant")
    exercise("read-only role", replace(base, actor=READER),
             None, "outside-grant")
    exercise("no approval", base, None, "approval-required")
    exercise("different job approval", base, "approval-other-job",
             "approval-scope-mismatch")
    exercise("unapproved reviewer", base, "approval-wrong-reviewer",
             "reviewer-not-authorized")
    exercise("different policy revision", base, "approval-old-policy",
             "approval-scope-mismatch")
    exercise("expired approval", base, "approval-expired",
             "approval-not-current")
    exercise("approval not yet current", base, "approval-future",
             "approval-not-current")
    exercise("stale record revision", replace(base, revision=0),
             "approval-stale-record", "record-version-mismatch")
    lab.approval_available = False
    exercise("approval unavailable", base, "approval-good",
             "approval-service-unavailable")
    lab.approval_available = True
    exercise("exact approval", base, "approval-good",
             "allowed-review-transition", changed=True)
    exercise("approval repeated", base, "approval-good", "approval-already-used")

    allows = sum(e["decision"] == "allow" for e in lab.audit)
    denies = sum(e["decision"] == "deny" for e in lab.audit)
    changes = sum(e["state_changed"] for e in lab.audit)
    if (len(lab.audit), allows, denies, changes) != (13, 2, 11, 1):
        raise RuntimeError("Unexpected totals")
    if lab.records != {"record-alpha": ("review-ready", 2),
                       "record-beta": ("draft", 1)}:
        raise RuntimeError("Unexpected final state")
    print(f"Verified: {len(lab.audit)} decisions; {allows} allow; {denies} deny; "
          f"{changes} record change")
    print("Final records:", json.dumps(lab.records, sort_keys=True))
    print("Exact approval audit event:", json.dumps(lab.audit[-2], sort_keys=True))


if __name__ == "__main__":
    main()
