"""Fictional ordered catalog receipts; no IBM runtime, JCL or allocation actions."""
import re

def resolve(receipt, base, relative):
    if receipt['base'] != base:
        return 'different base'
    if not receipt['complete']:
        return 'scope unresolved'
    names=receipt['ordered']
    if len(set(names))!=len(names):
        return 'duplicate receipt row'
    if any(not re.fullmatch(re.escape(base)+r'\.G\d{4}V\d{2}', n) for n in names):
        return 'invalid membership'
    if type(relative) is not int or relative > 0:
        return 'outside retrospective model'
    i=-relative
    return names[i] if i<len(names) else 'not represented in receipt'

def compare(left,right):
    if left is None or right is None: return 'association unresolved'
    if left[0]!=right[0]: return 'different catalog context'
    if left[1]!=right[1]: return 'different absolute generation name'
    if left[2]!=right[2]: return 'byte identity not established'
    return 'same stipulated digest and qualified name'

def test(name, got, expected):
    assert got==expected,(name,got,expected)
    print(f'{name}: {got}')

if __name__=='__main__':
    b='DEMO.ARCHIVE'
    g1=b+'.G0001V00';g3=b+'.G0003V00';g4=b+'.G0004V00';v1=b+'.G0003V01'
    a={'base':b,'complete':True,'ordered':[g3,g1]}
    c={'base':b,'complete':True,'ordered':[g4,g3]}
    test('T1 current',resolve(a,b,0),g3)
    test('T1 prior skips absent number',resolve(a,b,-1),g1)
    test('T2 current',resolve(c,b,0),g4)
    test('T2 previous now same absolute name as T1 current',resolve(c,b,-1),g3)
    test('older generation outside T2 receipt',resolve(c,b,-2),'not represented in receipt')
    test('incomplete ordered export',resolve(dict(a,complete=False),b,0),'scope unresolved')
    test('duplicate rows',resolve(dict(a,ordered=[g3,g3]),b,-1),'duplicate receipt row')
    test('base mismatch',resolve(a,'OTHER.ARCHIVE',0),'different base')
    test('foreign member',resolve(dict(a,ordered=['OTHER.ARCHIVE.G0001V00']),b,0),'invalid membership')
    test('allocation request excluded',resolve(a,b,+1),'outside retrospective model')
    # All digest tokens below are stipulated abstract labels, not calculated hashes.
    test('qualified name but conflicting digest',compare(('CAT-A',g3,'h1'),('CAT-A',g3,'h2')),'byte identity not established')
    test('same absolute suffix in different catalog',compare(('CAT-A',g3,'h1'),('CAT-B',g3,'h1')),'different catalog context')
    test('same generation number different version',compare(('CAT-A',g3,'h1'),('CAT-A',v1,'h1')),'different absolute generation name')
    test('same qualified identity and represented digest',compare(('CAT-A',g3,'h1'),('CAT-A',g3,'h1')),'same stipulated digest and qualified name')
    print('PASS 14 known-answer checks (fictional catalog and identity receipts only)')
