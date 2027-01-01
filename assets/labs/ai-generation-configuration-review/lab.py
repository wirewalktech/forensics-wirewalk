"""Closed synthetic intended/requested/effective configuration comparison."""

base = {"do_sample":False, "num_beams":1, "max_length":30, "max_new_tokens":10, "eos_token_id":2}
def decision(saved, request, receipt):
    expected = {**saved, **request}
    if receipt is None:
        return "effective-config-unobserved"
    if set(receipt) != set(expected):
        return "effective-config-incomplete"
    if any(type(receipt[k]) is not type(v) or receipt[k] != v for k,v in expected.items()):
        return "effective-config-discrepancy"
    if expected["do_sample"]:
        return "agrees-sampling-requested"
    if expected["num_beams"] > 1:
        return "agrees-beam-requested"
    return "agrees-single-path-requested"

def expected(override):
    return {**base,**override}
cases = [
    ("untouched",{},base,"agrees-single-path-requested"),
    ("sample-override",{"do_sample":True},expected({"do_sample":True}),"agrees-sampling-requested"),
    ("beam-override",{"num_beams":4},expected({"num_beams":4}),"agrees-beam-requested"),
    ("override-missing",{"max_new_tokens":3},base,"effective-config-discrepancy"),
    ("beam-stale",{"num_beams":4},base,"effective-config-discrepancy"),
    ("no-receipt",{},None,"effective-config-unobserved"),
    ("receipt-partial",{},{"do_sample":False},"effective-config-incomplete"),
    ("token-type",{},expected({"num_beams":True}),"effective-config-discrepancy"),
    ("extra-key",{},expected({"decode_mode":"fiction"}),"effective-config-incomplete"),
]
for name, request, receipt, want in cases:
    got=decision(base,request,receipt)
    assert got==want, (name,got,want)
    print(name,got)
print(f"PASS {len(cases)} fictional receipts; no Transformers execution")
