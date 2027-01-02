"""Fixed inert XML strings only; no files, external inputs or network."""
import platform
from hashlib import sha256
from xml.etree.ElementTree import canonicalize

A = '<r xmlns:p="urn:fixture" b="2" a="1"><p:item> x </p:item><!--note--></r>'
B = '<r a="1" b="2" xmlns:p="urn:fixture"><p:item> x </p:item></r>'
C = '<r a="1" b="2" xmlns:q="urn:fixture"><q:item> x </q:item></r>'
D = B.replace(' x ', 'x')
E = B.replace(' x ', 'y')
F = B.replace('urn:fixture', 'urn:other')
def h(s): return sha256(s.encode("utf-8")).hexdigest()
def norm(s, **kw): return canonicalize(s, **kw)
checks = [
    ("original bytes differ", h(A)!=h(B)),
    ("canonical defaults reconcile A/B", norm(A)==norm(B)),
    ("comment-inclusive comparison differs", norm(A, with_comments=True)!=norm(B, with_comments=True)),
    ("comment not present in default", "<!--note-->" not in norm(A)),
    ("prefix difference remains by default", norm(B)!=norm(C)),
    ("prefix rewrite reconciles B/C", norm(B, rewrite_prefixes=True)==norm(C, rewrite_prefixes=True)),
    ("text whitespace preserved by default", norm(B)!=norm(D)),
    ("strip_text reconciles B/D", norm(B, strip_text=True)==norm(D, strip_text=True)),
    ("changed text still differs", norm(B, strip_text=True)!=norm(E, strip_text=True)),
    ("namespace URI still differs", norm(B,rewrite_prefixes=True)!=norm(F,rewrite_prefixes=True)),
]
print("Python", platform.python_version())
print("A raw SHA-256:",h(A))
print("B raw SHA-256:",h(B))
print("A/B default normalized SHA-256:",h(norm(A)),h(norm(B)))
for label, ok in checks:
    assert ok, label
    print("PASS", label)
print(f"PASS {len(checks)}/{len(checks)} known-answer checks")
