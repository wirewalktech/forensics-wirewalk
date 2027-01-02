"""Closed evidence receipt exercise. No real ONNX parser, model or device."""
import sys
print("CPython",sys.version.split()[0])
# Fictional reviewed schema inventory, not ONNX's actual operator index.
catalog={("","ExampleA"):(1,3,7),("org.training","ExampleB"):(2,5)}
def check(imports,nodes,receipts):
    domains={}
    for domain,version in imports:
        if domain in domains: return "duplicate-import"
        if type(version) is not int or version<1: return "invalid-version"
        domains[domain]=version
    if len(receipts)!=len(nodes): return "receipt-coverage-mismatch"
    for (domain,op),receipt in zip(nodes,receipts):
        if domain not in domains: return "missing-import"
        if (domain,op) not in catalog: return "schema-not-in-inventory"
        candidates=[v for v in catalog[domain,op] if v<=domains[domain]]
        if not candidates: return "no-compatible-schema-in-inventory"
        if receipt!=(domain,op,max(candidates)): return "binding-receipt-conflict"
    return "worksheet-consistent"
cases=[
 ("older-import",[("",2)],[("","ExampleA")],[("","ExampleA",1)],"worksheet-consistent"),
 ("version-gap",[("",6)],[("","ExampleA")],[("","ExampleA",3)],"worksheet-consistent"),
 ("new-schema",[("",7)],[("","ExampleA")],[("","ExampleA",7)],"worksheet-consistent"),
 ("wrong-schema",[("",6)],[("","ExampleA")],[("","ExampleA",7)],"binding-receipt-conflict"),
 ("other-domain",[("",7),("org.training",4)],[("org.training","ExampleB")],[("org.training","ExampleB",2)],"worksheet-consistent"),
 ("missing-domain",[("",7)],[("org.training","ExampleB")],[("org.training","ExampleB",2)],"missing-import"),
 ("unknown-schema",[("",7)],[("","Unknown")],[("","Unknown",1)],"schema-not-in-inventory"),
 ("too-early",[("org.training",1)],[("org.training","ExampleB")],[("org.training","ExampleB",2)],"no-compatible-schema-in-inventory"),
 ("duplicate-domain",[("",3),("",7)],[("","ExampleA")],[("","ExampleA",7)],"duplicate-import"),
 ("missing-receipt",[("",7)],[("","ExampleA")],[],"receipt-coverage-mismatch"),
 ("boolean-version",[("",True)],[("","ExampleA")],[("","ExampleA",1)],"invalid-version"),
]
for label,imports,nodes,receipts,expected in cases:
    observed=check(imports,nodes,receipts)
    assert observed==expected,(label,observed)
    print(label+":",observed)
print("11 known-answer checks passed. Fictional schema inventory only.")
