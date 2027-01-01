"""Known-answer model of fictional snapshot rows, not Kafka implementation."""
from dataclasses import dataclass
import sys

@dataclass(frozen=True)
class Row:
    partition: int
    offset: int
    key: str
    value: str | None

def retained_projection(rows):
    """Map latest observed non-tombstone key in each partition, not global state."""
    state = {}
    positions = set()
    for r in sorted(rows, key=lambda r:(r.partition,r.offset)):
        pos=(r.partition,r.offset)
        if pos in positions:
            raise ValueError("duplicate position")
        positions.add(pos)
        k=(r.partition,r.key)
        if r.value is None:
            state.pop(k,None)
        else:
            state[k]=r.value
    return state

def run():
    assert len(sys.argv)==1, "No external input supported"
    early = [Row(0,10,"a","red"),Row(0,11,"b","yellow"),
             Row(0,12,"a","blue"),Row(0,13,"b",None),Row(0,14,"c","black")]
    alternate = [Row(0,10,"a","green"),Row(0,11,"b","white"),
                 Row(0,12,"a","blue"),Row(0,13,"b",None),Row(0,14,"c","black")]
    partial = [early[2],early[3],early[4]]
    expired_tombstone = [early[2],early[4]]
    expected={(0,"a"):"blue",(0,"c"):"black"}
    tests=[
      ("full fictional history A", lambda: retained_projection(early), expected),
      ("full fictional history B", lambda: retained_projection(alternate), expected),
      ("retained rows with tombstone",lambda:retained_projection(partial),expected),
      ("retained rows after tombstone expiry",lambda:retained_projection(expired_tombstone),expected),
      ("earlier histories differ",lambda:early!=alternate,True),
      ("retained offsets with gaps",lambda:[r.offset for r in expired_tombstone],[12,14]),
      ("same key other partition",lambda:retained_projection(early+[Row(1,12,"a","gold")]),expected|{(1,"a"):"gold"}),
      ("order within partition",lambda:retained_projection(early[::-1]),expected),
      ("partial slice missing newest row",lambda:retained_projection(early[:2]),{(0,"a"):"red",(0,"b"):"yellow"}),
      ("tombstone without earlier row",lambda:retained_projection([Row(0,13,"b",None)]),{}),
      ("absent key without tombstone",lambda:retained_projection([]),{}),
    ]
    print(f"Python {sys.version.split()[0]}; fixed invented log rows")
    for name,fn,expected_value in tests:
        actual=fn()
        if actual != expected_value:
            raise AssertionError((name,actual,expected_value))
        if isinstance(actual,dict):
            actual=sorted(actual.items())
        print(f"{name}: {actual!r}")
    try:
        retained_projection([early[0],early[0]])
    except ValueError as exc:
        if str(exc)!="duplicate position":
            raise
        print("duplicate position: rejected")
    else:
        raise AssertionError("duplicate accepted")
    print(f"PASS {len(tests)+1} known-answer checks")
if __name__=="__main__":
    run()
