"""Closed ext4 leaf-entry byte exercise, not a filesystem parser."""
import struct
import sys
HEADER = struct.Struct("<HHHHI")
LEAF = struct.Struct("<IHHI")

def decode_entry(raw):
    logical, encoded, high, low = LEAF.unpack(raw)
    if encoded == 0:
        raise ValueError("zero encoded length")
    count = encoded if encoded <= 32768 else encoded-32768
    return logical, logical+count, (high<<32)|low, encoded<=32768

def mapped(leaf):
    magic, count, maximum, depth, generation = HEADER.unpack_from(leaf)
    if magic != 0xf30a or depth != 0 or not 0<=count<=maximum or count>4 or maximum!=4:
        raise ValueError("not bounded inline extent leaf")
    if len(leaf)!=60:
        raise ValueError("not 60-byte fixture")
    entries = [decode_entry(leaf[12+12*i:24+12*i]) for i in range(count)]
    if any(end > 2**32 for _,end,_,_ in entries):
        raise ValueError("logical boundary")
    if any(a[1] > b[0] for a,b in zip(entries, entries[1:])):
        raise ValueError("overlap or order")
    return entries

def make(*entries, depth=0, count=None):
    data=HEADER.pack(0xf30a, len(entries) if count is None else count, 4,depth,0)
    return (data+b"".join(LEAF.pack(*e) for e in entries)).ljust(60,b"\0")
def intervals(entries, size):
    result=[]; cursor=0
    for start,end,physical,init in entries:
        if start>=size:break
        if cursor<start:result.append((cursor,start,"gap"))
        result.append((start,min(end,size),"initialized" if init else "unwritten"))
        cursor=min(end,size)
    if cursor<size:result.append((cursor,size,"gap"))
    return result
def check(ok,name):
    assert ok,name
    print("PASS",name)
def rejects(f,name):
    try:f()
    except ValueError:check(True,name)
    else:raise AssertionError(name)
def main():
    print(sys.version.split()[0])
    raw=make((0,3,1,16),(5,32770,0,100))
    rows=mapped(raw)
    check(rows==[(0,3,4294967312,True),(5,7,100,False)],"little-endian fields and high physical bits")
    check(intervals(rows,8)==[(0,3,"initialized"),(3,5,"gap"),(5,7,"unwritten"),(7,8,"gap")],"half-open logical coverage")
    check(intervals(rows,6)==[(0,3,"initialized"),(3,5,"gap"),(5,6,"unwritten")],"clip coverage to requested logical end")
    check(decode_entry(LEAF.pack(0,32768,0,1))==(0,32768,1,True),"32768 is initialized")
    check(decode_entry(LEAF.pack(0,65535,0,1))==(0,32767,1,False),"maximum unwritten encoded length")
    rejects(lambda:decode_entry(LEAF.pack(0,0,0,1)),"zero encoded length rejected")
    rejects(lambda:mapped(make((0,4,0,10),(3,1,0,20))),"overlapping extent intervals rejected")
    rejects(lambda:mapped(make(depth=1)),"internal node cannot be interpreted as leaf")
    rejects(lambda:mapped(make(count=5)),"entry count beyond inline capacity rejected")
    rejects(lambda:mapped(make((4294967295,2,0,5))),"logical block overflow rejected")
    rejects(lambda:mapped(raw[:-1]),"short inline buffer rejected")
    print("11 generated-byte checks; no disk image opened")
if __name__=="__main__":main()
