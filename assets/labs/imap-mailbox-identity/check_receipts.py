def classify(a,b):
    # normalized, approved receipts; no live IMAP protocol
    if any(x is None for x in a[:4]+b[:4]): return 'identity-not-assessable'
    if a[:2]!=b[:2]: return 'mailbox-scope-differs'
    if a[2]!=b[2]: return 'generation-differs'
    if a[3]!=b[3]: return 'uid-differs'
    return 'same-scoped-identifier'
def remove_at(seq,n):
    if not 1<=n<=len(seq): return None
    return seq[:n-1]+seq[n:]
a=('server-a','mailbox-a',17,41,3)
tests=[
('position changed',a,('server-a','mailbox-a',17,41,2),'same-scoped-identifier'),
('same position different UID',a,('server-a','mailbox-a',17,44,3),'uid-differs'),
('generation changed',a,('server-a','mailbox-a',18,41,3),'generation-differs'),
('different mailbox',a,('server-a','mailbox-b',17,41,3),'mailbox-scope-differs'),
('different server',a,('server-b','mailbox-a',17,41,3),'mailbox-scope-differs'),
('missing generation',a,('server-a','mailbox-a',None,41,3),'identity-not-assessable'),
('missing UID',a,('server-a','mailbox-a',17,None,3),'identity-not-assessable')]
for name,x,y,expected in tests:
    actual=classify(x,y); assert actual==expected; print(name+': '+actual)
seq=[11,15,41,44]; s=remove_at(seq,2); assert s==[11,41,44]; print('remove position 2: '+str(s))
s=remove_at(s,2); assert s==[11,44]; print('remove new position 2: '+str(s))
assert remove_at(s,4) is None; print('out-of-range position: rejected')
print('PASS 10 known-answer checks')
