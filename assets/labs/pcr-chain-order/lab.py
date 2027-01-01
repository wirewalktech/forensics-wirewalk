"""Closed SHA-256 extension-chain arithmetic, not a TPM/UEFI event parser."""
from hashlib import sha256
from enum import Enum
class Result(Enum):
    MATCH = "match"
    MISMATCH = "mismatch"
    BAD_WIDTH = "unsupported-width"

def chain(base, digests):
    if len(base) != 32 or any(len(d) != 32 for d in digests):
        raise ValueError("SHA-256 operands must be 32 bytes")
    pcr = base
    for d in digests:
        pcr = sha256(pcr+d).digest()
    return pcr

def compare(base, digests, reference):
    try:
        got = chain(base,digests)
    except ValueError:
        return Result.BAD_WIDTH.value
    if len(reference) != 32:
        return Result.BAD_WIDTH.value
    return Result.MATCH.value if got == reference else Result.MISMATCH.value

def check(label,got,expected):
    assert got == expected,(label,got,expected)
    print(f"PASS {label}: {got}")

# Inert labels hashed into classroom operands; not measurements from firmware.
A = sha256(b"classroom measurement A").digest()
B = sha256(b"classroom measurement B").digest()
zero = bytes(32)
ref = sha256(sha256(zero+A).digest()+B).digest()
check("reference matches",compare(zero,[A,B],ref),"match")
check("order changed",compare(zero,[B,A],ref),"mismatch")
check("missing second",compare(zero,[A],ref),"mismatch")
check("extra duplicate",compare(zero,[A,B,B],ref),"mismatch")
check("wrong initial state",compare(b"X"*32,[A,B],ref),"mismatch")
check("wrong operand width",compare(zero,[A[:20],B],ref),"unsupported-width")
check("wrong target width",compare(zero,[A,B],ref[:20]),"unsupported-width")
check("zero events stay at supplied base",chain(zero,[]).hex(),zero.hex())
check("explicit replay value",chain(zero,[A,B]).hex(),ref.hex())
print("9 known-answer checks; no TPM, event log, quote, PCR read or boot measured")
