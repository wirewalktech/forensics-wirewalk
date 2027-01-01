#!/usr/bin/env python3
"""Closed classroom arithmetic. No files, network, capture parser or external inputs."""
MOD = 2**32
ANCHOR = MOD - 4
LIMIT = 16


def positions(seq, payload, syn=False, fin=False):
    if type(seq) is not int or not 0 <= seq < MOD:
        return None
    if type(payload) is not bytes or type(syn) is not bool or type(fin) is not bool:
        return None
    start = (seq - ANCHOR) % MOD
    length = int(syn) + len(payload) + int(fin)
    if start >= LIMIT or start + length > LIMIT:
        return None
    data_begin = start + int(syn)
    return (start, start + length, tuple(range(data_begin, data_begin + len(payload))))


def reconcile(segments):
    data = {}
    duplicates = 0
    for seq, payload, syn, fin in segments:
        result = positions(seq, payload, syn, fin)
        if result is None:
            return "unsupported-window"
        for p, value in zip(result[2], payload):
            if p in data:
                if data[p] != value:
                    return "conflicting-overlap"
                duplicates += 1
            else:
                data[p] = value
    return tuple(sorted(data)), duplicates


def next_wire(seq, payload, syn=False, fin=False):
    return (seq + len(payload) + int(syn) + int(fin)) % MOD


def main():
    cases = [
        ("syn occupies position", positions(ANCHOR, b"", True), (0,1,())),
        ("pure ACK has no data", positions(ANCHOR+1, b""), (1,1,())),
        ("wrapped payload", positions(ANCHOR+1,b"abcd"), (1,5,(1,2,3,4))),
        ("wrapped continuation", positions(1,b"ef"), (5,7,(5,6))),
        ("fin occupies position", positions(3,b"",False,True), (7,8,())),
        ("data and fin", positions(1,b"ef",False,True), (5,8,(5,6))),
        ("next after wrap", next_wire(ANCHOR+1,b"abcd"), 1),
        ("next after fin", next_wire(3,b"",False,True), 4),
        ("outside anchored interval",positions(ANCHOR-1,b"x"),None),
        ("negative wire number",positions(-1,b"x"),None),
        ("overflow wire number",positions(MOD,b"x"),None),
        ("crosses bound",positions(10,b"xyz"),None),
        ("repeat payload",reconcile([(1,b"ef",False,False),(1,b"ef",False,False)]),((5,6),2)),
        ("same overlap",reconcile([(ANCHOR+1,b"abcd",False,False),(0,b"de",False,False)]),((1,2,3,4,5),1)),
        ("conflict",reconcile([(1,b"ef",False,False),(2,b"z",False,False)]),"conflicting-overlap"),
        ("reordered segments",reconcile([(1,b"ef",False,False),(ANCHOR+1,b"abcd",False,False)]),((1,2,3,4,5,6),0)),
    ]
    for name,actual,expected in cases:
        assert actual == expected, (name,actual,expected)
        print(f"{name}: {actual}")
    print(f"PASS {len(cases)} known-answer checks")


if __name__ == "__main__":
    main()
