"""Closed arithmetic exercise; no filesystem or process access."""
from fractions import Fraction

# Every tuple is fictional: (page label, resident KiB, process mappings).
# Assume equal-sized resident pages, exactly one mapping per participant,
# complete known membership and no huge-page/rounding complications.
def account(pages, selected):
    rss = pss = union = Fraction(0)
    seen = set()
    for label, size, participants in pages:
        if (label in seen or type(size) is not int or size <= 0
                or not participants or len(set(participants)) != len(participants)):
            raise ValueError("invalid model")
        seen.add(label)
        covered = set(participants) & selected
        if covered:
            rss += size * len(covered)
            pss += Fraction(size * len(covered), len(participants))
            union += size
    return rss, pss, union

def compare_receipts(rows):
    """These are stipulated normalized metadata, not parsed proc output."""
    if not rows:
        return 'no records'
    identity = {(row['source'], row['epoch'], row['field'], row['unit']) for row in rows}
    if len(identity) != 1:
        return 'incomparable'
    if len({row['mapping'] for row in rows}) != len(rows):
        return 'duplicate mapping'
    return sum(row['amount'] for row in rows)

def test(name, got, expected):
    assert got == expected, (name, got, expected)
    print(f'{name}: {got}')

if __name__ == '__main__':
    p = [('private-A', 4, ['A']), ('shared', 4, ['A','B']),
         ('private-B', 4, ['B'])]
    test('A RSS PSS union KiB', account(p, {'A'}), (8,6,8))
    test('B RSS PSS union KiB', account(p, {'B'}), (8,6,8))
    test('A+B RSS PSS union KiB', account(p, {'A','B'}), (16,12,12))
    test('unobserved participant', account(p, {'C'}), (0,0,0))
    q = [('x', 4, ['A','B','outside'])]
    test('outside mapper remains denominator', account(q, {'A','B'}), (8,Fraction(8,3),4))
    test('all three mappers', account(q, {'A','B','outside'}), (12,4,4))
    try:
        account([('x', 4, ['A']), ('x',4,['B'])], {'A'})
    except ValueError:
        print('duplicate page: rejected')
    else:
        raise AssertionError('duplicate page accepted')
    try:
        account([('x', 4, ['A','A'])], {'A'})
    except ValueError:
        print('multiple same-process mapping outside model: rejected')
    else:
        raise AssertionError('repeat mapper accepted')
    r = {'source':'A','epoch':'T1','field':'Rss','unit':'KiB','mapping':'M1','amount':8}
    test('no records', compare_receipts([]), 'no records')
    test('same scope subtotal', compare_receipts([r,dict(r,mapping='M2',amount=4)]), 12)
    test('duplicate mapping row', compare_receipts([r,dict(r)]), 'duplicate mapping')
    test('different sampling epoch', compare_receipts([r,dict(r,epoch='T2')]), 'incomparable')
    test('different process source', compare_receipts([r,dict(r,source='B')]), 'incomparable')
    test('different field', compare_receipts([r,dict(r,field='Pss')]), 'incomparable')
    print('PASS 14 known-answer checks (closed page accounting and receipt model)')
