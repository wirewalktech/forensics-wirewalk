"""In-memory, closed CPIO boundary experiment. Never extracts files."""
import hashlib
from string import hexdigits

def align4(n):
    return (n+3) & ~3

def record(name, payload=b'', *, magic=b'070701', ino=1, nlink=1, check=None,
           extra_nuls=0):
    # Generated inert names and regular records only.
    field = name.encode('ascii') + b'\0' * (1+extra_nuls)
    checksum = (sum(payload) & 0xffffffff if magic == b'070702' else 0)
    values = [ino,0o100644,0,0,nlink,0,len(payload),0,1,0,0,len(field),
              checksum if check is None else check]
    header = magic + ''.join(f'{v:08x}' for v in values).encode('ascii')
    assert len(header)==110
    out = header + field
    out += b'\0' * (align4(len(out))-len(out))
    out += payload
    out += b'\0' * (align4(len(out))-len(out))
    return out

def inventory(buf):
    # Narrow grammar: adjacent aligned uncompressed newc/crc records;
    # no arbitrary inter-member padding, compressed members, extraction,
    # name interpretation, inode restoration or general archive validation.
    pos=0; segment=0; found=[]
    while pos < len(buf):
        if len(buf)-pos < 110:
            raise ValueError('short-header')
        head=buf[pos:pos+110]
        magic=head[:6]
        if magic not in (b'070701',b'070702'):
            raise ValueError('unsupported-magic')
        fields=[head[i:i+8] for i in range(6,110,8)]
        if any(any(chr(c) not in hexdigits for c in f) for f in fields):
            raise ValueError('invalid-hex')
        ino,mode,uid,gid,nlink,mtime,size,maj,min_,rmaj,rmin,nsize,check=map(lambda f:int(f,16),fields)
        end=pos+110+nsize
        start=align4(end)
        following=align4(start+size)
        if nsize<1 or end>len(buf) or following>len(buf):
            raise ValueError('short-name-or-data')
        field=buf[pos+110:end]
        name, term, tail=field.partition(b'\0')
        if not term or any(tail) or not name:
            raise ValueError('invalid-name-field')
        if any(buf[end:start]) or any(buf[start+size:following]):
            raise ValueError('nonzero-padding')
        data=buf[start:start+size]
        if magic==b'070702' and sum(data)&0xffffffff != check:
            raise ValueError('data-sum-mismatch')
        if magic==b'070701' and check!=0:
            raise ValueError('unexpected-check-field')
        if name==b'TRAILER!!!':
            if size!=0: raise ValueError('nonempty-trailer')
            segment+=1
        else:
            found.append((segment,name.decode('ascii'),start,size,(maj,min_,ino),nlink,
                          hashlib.sha256(data).hexdigest()))
        pos=following
    return found,segment

def check(name, got, expected):
    assert got==expected, (name,got,expected)
    print(f'{name}: {got}')

def reject(name, buf, expected):
    try:
        inventory(buf)
    except ValueError as err:
        check(name,str(err),expected)
    else:
        raise AssertionError('expected rejection: '+name)

if __name__=='__main__':
    one=record('ab',b'XYZ')
    rows,trailers=inventory(one)
    check('header plus name data offset',rows[0][2],116)
    check('data bytes exclude padding',rows[0][3],3)
    check('data digest',rows[0][6],'ade099751d2ea9f3393f0f32d20c6b980dd5d3b0989dea599b966ae0d3cd5a1e')
    check('optional trailer in bounded input',trailers,0)
    trailer=record('TRAILER!!!')
    r,_=inventory(one+trailer+record('ab',b'Z',ino=1))
    check('same name different segments',[(x[0],x[1]) for x in r],[(0,'ab'),(1,'ab')])
    r,_=inventory(record('ab', b'Q', extra_nuls=4))
    check('additional name terminators',r[0][2],120)
    crc=record('x',b'AB',magic=b'070702')
    crc2=record('x',b'BA',magic=b'070702')
    check('additive sum ignores order',crc[:110]==crc2[:110],True)
    check('data digests discriminate order',inventory(crc)[0][0][6]!=inventory(crc2)[0][0][6],True)
    r,_=inventory(record('first',b'',ino=10,nlink=2)+record('second',b'z',ino=10,nlink=2))
    check('same hardlink candidate tuple',r[0][4]==r[1][4],True)
    check('zero data field distinct from inode content', [(x[1],x[3]) for x in r],[('first',0),('second',1)])
    reject('short final record',one[:-1],'short-name-or-data')
    reject('bad checksum',record('x',b'AB',magic=b'070702',check=1),'data-sum-mismatch')
    reject('nonzero data padding',one[:-1]+b'x','nonzero-padding')
    reject('nonempty trailer',record('TRAILER!!!',b'x'),'nonempty-trailer')
    print('PASS 14 known-answer checks (generated CPIO bytes only)')
