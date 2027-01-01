"""Inert classroom formatter; not a model template or a tokenizer."""
import hashlib, json
MESSAGES = [("user", "A"), ("assistant", "B")]
def canonical_messages(messages):
    return json.dumps(messages, ensure_ascii=True, separators=(",", ":")).encode("ascii")

def render(messages, style, start_new):
    if type(start_new) is not bool or style not in ("compact", "lines"):
        raise ValueError("unknown classroom framing")
    if any(role not in ("user", "assistant") or content not in ("A", "B", "C") for role, content in messages):
        raise ValueError("not a classroom record")
    sep = "|" if style == "compact" else "\n"
    body = sep.join(role + "=" + content for role, content in messages)
    return (body + sep + "assistant=" if start_new else body).encode("ascii")

def digest(b):
    return hashlib.sha256(b).hexdigest()

checks = []
def check(label, actual, expected):
    assert actual == expected, (label, actual)
    checks.append(label)
    print(label, actual)

a = render(MESSAGES, "compact", False)
b = render(MESSAGES, "lines", False)
c = render(MESSAGES, "compact", True)
d = render(list(reversed(MESSAGES)), "compact", False)
check("compact:", a, b"user=A|assistant=B")
check("lines:", b, b"user=A\nassistant=B")
check("new-record:", c, b"user=A|assistant=B|assistant=")
check("reverse:", d, b"assistant=B|user=A")
check("same-input digest:", digest(canonical_messages(MESSAGES)) == digest(canonical_messages(list(MESSAGES))), True)
check("newlines change rendered digest:", digest(a) != digest(b), True)
check("new-record option changes digest:", digest(a) != digest(c), True)
check("ordering changes digest:", digest(a) != digest(d), True)
check("same settings reproduce bytes:", render(MESSAGES, "compact", False) == a, True)
check("compact byte count:", len(a), 18)
check("continuation is not modeled:", b"assistant=" in c[len(a):], True)
for invalid in [("unknown", False), ("compact", "yes")]:
    try:
        render(MESSAGES, *invalid)
    except ValueError:
        print("unknown setting rejected")
        checks.append("reject")
    else:
        raise AssertionError("unknown setting accepted")
print(f"PASS {len(checks)} inert framing checks; no tokenizer or model")
