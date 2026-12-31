"""Parse only embedded, invented messages; no network, HTML rendering, or attachments written."""
from email import policy
from email.parser import BytesParser
import hashlib
import sys
prefix = (b"From: fictional@example.invalid\r\nTo: reader@example.invalid\r\n"
          b"Date: Thu, 31 Dec 2026 12:00:00 +0000\r\n"
          b"Message-ID: <training-1@example.invalid>\r\nMIME-Version: 1.0\r\n")
def message(body, content_type):
    return prefix + b"Content-Type: " + content_type + b"\r\n\r\n" + body
body_a = b"--lab\r\nContent-Type: text/plain\r\n\r\nTraining note\r\n--lab\r\nContent-Type: application/octet-stream\r\nContent-Disposition: attachment; filename=note.txt\r\nContent-Transfer-Encoding: base64\r\n\r\nYWJj\r\n--lab--\r\n"
body_b = body_a.replace(b"YWJj", b"YW\r\nJj")
body_c = body_a.replace(b"filename=note.txt", b"filename=other.txt")
body_d = body_a.replace(b"YWJj", b"YWJk")
def parse(raw):
    msg = BytesParser(policy=policy.default).parsebytes(raw)
    parts = [p for p in msg.walk() if not p.is_multipart()]
    return msg, parts
raws = [message(b, b'multipart/mixed; boundary="lab"') for b in (body_a,body_b,body_c,body_d)]
m, parts = parse(raws[0])
known = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
sha = lambda b: hashlib.sha256(b).hexdigest()
checks = [
 ("leaf count", len(parts) == 2),
 ("MIME order", [p.get_content_type() for p in parts] == ["text/plain","application/octet-stream"]),
 ("decoded known digest", sha(parts[1].get_payload(decode=True)) == known),
 ("folded encoding raw bytes differ", sha(raws[0]) != sha(raws[1])),
 ("folded encoding same decoded bytes", parse(raws[1])[1][1].get_payload(decode=True) == b"abc"),
 ("renamed attachment raw bytes differ", sha(raws[0]) != sha(raws[2])),
 ("renamed attachment same decoded bytes", parse(raws[2])[1][1].get_payload(decode=True) == b"abc"),
 ("renamed attachment filename differs", parse(raws[2])[1][1].get_filename() == "other.txt"),
 ("changed payload", parse(raws[3])[1][1].get_payload(decode=True) == b"abd"),
 ("reused message id", all(str(parse(r)[0]["Message-ID"]) == "<training-1@example.invalid>" for r in raws)),
 ("no defects in original", not m.defects and all(not p.defects for p in parts)),
]
for label, passed in checks:
    if not passed: raise SystemExit("FAIL "+label)
    print("PASS "+label)
print(f"{len(checks)}/{len(checks)} known answers; Python {sys.version.split()[0]}")
