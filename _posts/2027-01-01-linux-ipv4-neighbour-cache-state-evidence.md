---
title: 'Linux IPv4 neighbour-cache evidence: qualify link-layer bindings, state and observation
  scope'
seo_title: 'Linux ARP Cache Forensics: Neighbour State and Snapshot Coverage'
description: Interpret saved Linux IPv4 neighbour-table snapshots, link-layer bindings, proxy
  scope and evidence gaps with fifteen closed classifications.
slug: linux-ipv4-neighbour-cache-state-evidence
permalink: /writing/linux-ipv4-neighbour-cache-state-evidence/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0219
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Linux
- Incident response
- Evidence quality
tools:
- iproute2
- ARP
- Python
platforms:
- Linux
artifact_types:
- IPv4 neighbour entry
- Link-layer identifier
- NUD state
- Interface and namespace context
filesystems: []
methods:
- Scoped snapshot comparison
- State qualification
- Known-answer comparison
level: Intermediate
use_cases:
- Authorized network incident review
- Address-binding reconciliation
- Examiner training
version_scope: IETF RFC 1122 (October 1989) §2.3.2.1; iproute2 v6.12.0 ip-neighbour(8), IPv4
  scope only. CPython 3.12.16 classroom model.
execution_status: 15 closed known-answer checks executed twice with matching output. No native
  operating-system neighbour data, packet parsing, network observation, state transitions, device
  identification or performance tested.
prerequisites:
- IPv4 and link-layer addressing fundamentals
- Preserved authorized neighbour records
- Disposable Python directory
related:
- dhcp-lease-history-evidence-scope
- ipfix-flow-sampling-evidence-limitations
- ipv6-router-advertisement-lifetime-evidence
- pcap-packet-length-timestamp-coverage
content_sha256: 66c31f2e1b87049bd90d7dcbd0db0051cc9616df4cf97a1b801637ca0d2b7453
---

A preserved Linux network status export associates an IPv4 address with a link-layer identifier, and an earlier export shows a different identifier for that address. A report calls this proof that a particular physical computer appeared on the network at a particular time. In reality, a neighbour cache reports a host's local binding information and its current validation state. A cached value can reflect earlier observations, administrative configuration, another link, a proxy or a changed mapping. Even a valid binding does not establish a person or a specific application's activity.

This reference concerns authorized review of saved IPv4 neighbour-table artifacts using version-qualified Linux semantics. It does not include commands to discover devices, send address-resolution traffic, modify or flush a cache, configure a proxy, or collect other people's communications. The exercise uses abstract fictional addresses and states rather than actual device identifiers.

## A binding is a scoped view

[The iproute2 v6.12.0 ip-neighbour manual](https://github.com/iproute2/iproute2/blob/v6.12.0/man/man8/ip-neighbour.8) describes entries as neighbour objects that bind protocol addresses to link-layer addresses on the shared link. For IPv4 these objects are commonly referred to as ARP entries. An observer's binding can differ from another observer's binding; it is not a global source of device inventory.

RFC 1122's [ARP cache validation requirements](https://www.rfc-editor.org/rfc/rfc1122.html#section-2.3.2.1) require a mechanism for invalidating outdated entries, and discuss possible cache mechanisms. This document does not define one universal cache lifetime to apply to all saved Linux outputs. Runtime configuration and actual state transition timing matter. A link-layer identifier in the cache can persist beyond a particular packet or activity interval. An absent entry may have aged out, been omitted by scope, been removed or never been represented. The observation cannot decide among those explanations on its own.

## Understand the state labels

The version-pinned manual describes several states under the NUD vocabulary; for this article, they apply to saved Linux IPv4 observations.

| Reported state | Qualified meaning for review |
| --- | --- |
| reachable | Binding considered valid during the reachability period |
| stale | Valid binding with uncertain freshness |
| delay | Validation deferred |
| probe | Validation in progress |
| incomplete | Resolution or confirmation not completed |
| failed | Validation attempts exhausted unsuccessfully |
| permanent | Administrative lifetime; binding not removed by ordinary aging |
| noarp | Valid entry without validation attempts, subject to its lifetime |
| none | Pseudo-state during entry creation or removal |

Preserve the underlying state rather than reducing every non-reachable state to not present. A stale entry is not proof the device is offline. A failed observation can indicate an unsuccessful validation from that vantage point without establishing that the target is globally unreachable. A permanent entry does not establish recent network traffic. A noarp entry is not equivalent to an independently observed address-resolution exchange.

Some neighbour entries have modifiers that affect retention or refresh behavior. The documented externally learned marker can identify controller-supplied entries protected from ordinary kernel garbage collection; the managed marker describes a controller-associated entry for which the kernel attempts ongoing resolution and refresh. Interpret markers only within applicable versions and actual exporter coverage. A recorded proxy entry calls for separate examination of the proxy role; it is especially unsuitable as unqualified evidence of a physical endpoint identity.

## The identity key is larger than an IP address

A host can attach the same address space to distinct links or network namespaces. An interface name is also meaningful only in its scope and time interval. Preserve evidence of the namespace and interface identity, including network or routing context where available, rather than normalizing all rows to an IPv4 address alone. If a capture supplies no namespace provenance, avoid inventing it from an interface name. Distinguish a proxy listing from an ordinary neighbour listing. If a link-layer identifier is absent from an unresolved record, do not populate it from a later cache snapshot.

| Evidence dimension | Needed for defensible comparison |
| --- | --- |
| Observer | Host identity, export producer and version, observation time and precision |
| Scope | Network namespace, interface identity, link/routing context, proxy or ordinary view |
| Entry | Raw IPv4 address, link-layer identifier if present, NUD state and export flags |
| Selection | Exact command or reporting tool used by the authorized custodian; filters, exclusion behavior, incomplete output |
| Independent records | Approved DHCP, switch, identity, endpoint, packet or workload evidence, each with its own limitations |

Scope and filters are especially important for negative findings. The reviewed iproute2 version's default neighbour listing excludes none and noarp entries unless selection is changed; it allows restrictions by interface, state, VRF and other arguments. A preserved listing may not represent all neighbour states or all interfaces. Do not attempt to repair acquisition gaps by querying an actual environment without separate authorization.

## Compare observations with a deliberately narrow conclusion

In the invented worksheet below, A and B are labels for two separate link-layer identifiers, not actual MAC addresses.

| Record | Scope | Binding label | State |
| --- | --- | --- | --- |
| 1 | observer X, interface P, namespace N | A | reachable |
| 2 | observer X, interface P, namespace N | B | stale |
| 3 | observer X, interface Q, namespace N | A | reachable |
| 4 | observer X, interface P, namespace N | unavailable | failed |

For records 1 and 2, if the IPv4 address and scope truly match and collection order is independently established, the displayed binding differs between the observations. Record 2's state qualifies its freshness. This supports reporting the observed change, not its cause or actual occurrence time. A different interface in record 3 is not interchangeable with P. Record 4 does not identify a new binding; it reports a failed state with no available identifier. If the collection time basis is uncertain, report the two values without calling one later. If one record comes from a proxy view, keep the comparison separate.

To investigate a possible change, align preserved DHCP lease and network attachment evidence where authorized, verify the time basis and interface binding, and consider administrative replacement, virtualization or changing link conditions. None of these possibilities is a conclusion from the cache alone. Link-layer identifiers can be reassigned and are not reliable person identifiers.


## Reproduce the closed classification exercise

- [Teaching script](/assets/labs/linux-neighbour-evidence/check.py)
- [Observed execution](/assets/labs/linux-neighbour-evidence/observed-run.txt)
- [Fixture scope and running instructions](/assets/labs/linux-neighbour-evidence/README.md)
- [SHA-256 manifest](/assets/labs/linux-neighbour-evidence/SHA256SUMS)

Download the four files into a disposable directory. Inspect the source before executing it. The program accepts no inputs and contains all its own invented records; do not substitute actual client evidence. Verify the bytes and execute locally.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

Observed on CPython 3.12.16; the same output was obtained on two consecutive runs.

```text
reachable: reported-valid-reachability-period
stale: binding-freshness-uncertain
delay: validation-deferred
probe: validation-in-progress
incomplete: resolution-incomplete
failed: validation-failed-not-global-absence
permanent: administrative-lifetime
noarp: valid-without-validation-attempt
none: pseudo-state
unknown: unknown-state
same: same-reported-binding
different: different-reported-binding
foreign-scope: unresolved-comparison
unknown-order: unresolved-comparison
missing-binding: binding-unresolved
PASS 15 known-answer checks
```

No native operating-system neighbour data, packet parsing, network observation, state transitions, device identification or performance tested. These are classroom assertions, not observations of production equipment or measured performance.


## Record the bounded finding

The fixture independently labels saved state categories and compares two already scope-qualified placeholder bindings. It does not infer fresh traffic from any state, detect unauthorized behavior, determine the active users or parse actual neighbour records. Its comparison flags stand for an examiner's documented scope and chronology decisions.

A useful final finding records the saved output's exact acquisition time and provenance, scoped observer, address, binding and reported state before interpreting changes between observations. State whether the relevant filter and namespace coverage are known. If the question is device presence during a historical interval, distinguish the cache's reported state at observation from other evidence of activity. Preserve gaps and avoid an attribution or causal statement unsupported by independently collected material.

## Primary references

- iproute2 v6.12.0, [ip-neighbour(8) manual source](https://github.com/iproute2/iproute2/blob/v6.12.0/man/man8/ip-neighbour.8).
- IETF, [RFC 1122: Requirements for Internet Hosts — Communication Layers](https://www.rfc-editor.org/rfc/rfc1122.html), October 1989, section 2.3.2.1.

Primary sources reviewed January 1, 2027. No neighbour query, packet generation, network capture or actual device information used.
