import sys

# Inert normalized rows, not wire bytes, client messages or a protocol implementation.
def review(rows, coverage=True, known_no_extensions=True):
    if not coverage or not known_no_extensions:
        return ("unsupported-coverage",)
    active = None
    lengths = []
    controls = 0
    for seq, (position, kind, final, size) in enumerate(rows, 1):
        if position != seq or size < 0:
            return ("receipt-gap-or-order-review",)
        if kind in ("ping", "pong"):
            if not final or size > 125:
                return ("control-receipt-review",)
            controls += 1
        elif kind == "close":
            return ("close-boundary-review",)
        elif kind in ("text", "binary"):
            if active is not None:
                return ("data-interleave-review",)
            if final:
                lengths.append(size)
            else:
                active = size
        elif kind == "continuation":
            if active is None:
                return ("continuation-without-start",)
            active += size
            if final:
                lengths.append(active)
                active = None
        else:
            return ("unsupported-frame-kind",)
    if active is not None:
        return ("incomplete-message-receipt", tuple(lengths), controls)
    return ("bounded-complete", tuple(lengths), controls)

def frame(i, kind, final, size):
    return i, kind, final, size

f = frame
cases = [
    ("single", [f(1,"text",True,7)], True,True,("bounded-complete",(7,),0)),
    ("fragmented", [f(1,"text",False,3),f(2,"continuation",False,2),f(3,"continuation",True,4)],True,True,("bounded-complete",(9,),0)),
    ("ping-between", [f(1,"text",False,3),f(2,"ping",True,5),f(3,"continuation",True,4)],True,True,("bounded-complete",(7,),1)),
    ("two-messages", [f(1,"binary",True,2),f(2,"binary",True,6)],True,True,("bounded-complete",(2,6),0)),
    ("zero-size-message", [f(1,"text",True,0)],True,True,("bounded-complete",(0,),0)),
    ("trailing-fragment", [f(1,"text",True,2),f(2,"binary",False,3)],True,True,("incomplete-message-receipt",(2,),0)),
    ("gap", [f(1,"text",False,1),f(3,"continuation",True,5)],True,True,("receipt-gap-or-order-review",)),
    ("unknown-extension", [f(1,"text",True,7)],True,False,("unsupported-coverage",)),
    ("unverified-coverage", [f(1,"text",True,7)],False,True,("unsupported-coverage",)),
    ("no-start", [f(1,"continuation",True,4)],True,True,("continuation-without-start",)),
    ("second-start", [f(1,"text",False,2),f(2,"binary",True,6)],True,True,("data-interleave-review",)),
    ("control-review", [f(1,"ping",False,1)],True,True,("control-receipt-review",)),
    ("close-review", [f(1,"close",True,0)],True,True,("close-boundary-review",)),
]
print("CPython", ".".join(map(str, sys.version_info[:3])))
for name, rows, coverage, ext, expected in cases:
    result = review(rows, coverage, ext)
    assert result == expected, (name, result, expected)
    print(name + ":", result)
print("PASS", len(cases), "known-answer normalized receipt checks")
