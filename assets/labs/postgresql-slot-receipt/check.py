import re
def lsn(value):
    if not isinstance(value,str) or not re.fullmatch(r'[0-9a-fA-F]{1,8}/[0-9a-fA-F]{1,8}', value):
        return None
    a,b=value.split('/')
    return int(a,16)*2**32+int(b,16)

def receipt(old,new,slot_type,scope,ordered):
    if slot_type=='physical':
        return 'not-applicable'
    if slot_type!='logical' or not scope or not ordered:
        return 'unresolved-scope'
    a,b=lsn(old),lsn(new)
    if a is None or b is None:
        return 'unresolved-position'
    if b>a:
        return 'reported-advance'
    if b<a:
        return 'reported-regression'
    return 'equal-position'

def retention(value):
    return {
        'reserved':'claimed-retained',
        'extended':'claimed-retained-above-threshold',
        'unreserved':'required-wal-not-retained-by-slot',
        'lost':'reported-unusable',
    }.get(value,'unresolved-retention')

checks=[
 ('advance',receipt('0/50','0/90','logical',True,True),'reported-advance'),
 ('same',receipt('0/50','0/50','logical',True,True),'equal-position'),
 ('regression',receipt('0/90','0/70','logical',True,True),'reported-regression'),
 ('low-part-rollover',receipt('0/FFFFFFFF','1/0','logical',True,True),'reported-advance'),
 ('different-scope',receipt('0/50','0/90','logical',False,True),'unresolved-scope'),
 ('uncertain-order',receipt('0/50','0/90','logical',True,False),'unresolved-scope'),
 ('physical',receipt(None,None,'physical',True,True),'not-applicable'),
 ('missing',receipt(None,'0/90','logical',True,True),'unresolved-position'),
 ('overflow',receipt('0/100000000','1/0','logical',True,True),'unresolved-position'),
 ('reserved',retention('reserved'),'claimed-retained'),
 ('extended',retention('extended'),'claimed-retained-above-threshold'),
 ('unreserved',retention('unreserved'),'required-wal-not-retained-by-slot'),
 ('lost',retention('lost'),'reported-unusable'),
 ('unknown-retention',retention(None),'unresolved-retention'),
]
for key,actual,expected in checks:
    assert actual==expected,(key,actual,expected)
    print(f'{key}: {actual}')
print(f'PASS {len(checks)} known-answer checks')
