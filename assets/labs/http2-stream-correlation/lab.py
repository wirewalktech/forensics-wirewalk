"""Closed lesson on abstract HTTP/2 evidence identifiers and peer signals.
No network, files, external arguments, payloads, or real protocol parser.
"""
from dataclasses import dataclass
from sys import version_info


@dataclass(frozen=True)
class Stream:
    leg: str
    connection: str
    stream: int


def relation(left, right, documented_links):
    if left == right:
        return "same-scoped-stream"
    if (left, right) in documented_links:
        return "documented-cross-leg-link"
    return "unlinked"


def peer_bound(stream, observed_signal_scope, signal, last=None, refused_stream=None):
    if (stream.leg, stream.connection) != observed_signal_scope:
        return "unrelated-signal"
    if signal == "GOAWAY" and last is not None:
        return "outside-peer-processing-bound" if stream.stream > last else "possibly-processed"
    if signal == "REFUSED_STREAM":
        if refused_stream == stream.stream:
            return "refused-before-application-processing"
        return "unrelated-signal"
    return "processing-unresolved"


def main():
    a = Stream("front", "f1", 3)
    b = Stream("front", "f2", 3)
    c = Stream("back", "b1", 9)
    d = Stream("front", "f1", 5)
    e = Stream("back", "b1", 3)
    links = {(a, c)}
    cases = [
        ("identity", relation(a, a, links), "same-scoped-stream"),
        ("reconnect", relation(a, b, links), "unlinked"),
        ("multiplex", relation(a, d, links), "unlinked"),
        ("same-number-other-leg", relation(a, e, links), "unlinked"),
        ("explicit-hop-map", relation(a, c, links), "documented-cross-leg-link"),
        ("different-front-stream", relation(d, c, links), "unlinked"),
        ("goaway-above", peer_bound(d, ("front", "f1"), "GOAWAY", 3), "outside-peer-processing-bound"),
        ("goaway-at", peer_bound(a, ("front", "f1"), "GOAWAY", 3), "possibly-processed"),
        ("goaway-below", peer_bound(a, ("front", "f1"), "GOAWAY", 5), "possibly-processed"),
        ("goaway-other-connection", peer_bound(b, ("front", "f1"), "GOAWAY", 2), "unrelated-signal"),
        ("refused-exact", peer_bound(a, ("front", "f1"), "REFUSED_STREAM", refused_stream=3), "refused-before-application-processing"),
        ("refused-other-stream", peer_bound(a, ("front", "f1"), "REFUSED_STREAM", refused_stream=5), "unrelated-signal"),
        ("generic-reset", peer_bound(a, ("front", "f1"), "CANCEL"), "processing-unresolved"),
        ("unobserved-goaway", peer_bound(a, ("front", "f1"), "NONE"), "processing-unresolved"),
    ]
    print("Python " + ".".join(str(n) for n in version_info[:3]))
    for name, actual, expected in cases:
        assert actual == expected, (name, actual, expected)
        print(f"{name}: {actual}")
    print(f"PASS {len(cases)}/{len(cases)} closed synthetic cases")


if __name__ == "__main__":
    main()
