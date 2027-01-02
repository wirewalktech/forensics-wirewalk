def compare(a,b):
    if any(x is None for x in a+b):return 'not-assessable'
    if a[:4]!=b[:4]: return 'different-scope'
    return 'same-revision-pair' if a[4:]==b[4:] else 'different-revision-pair'
a=('cluster-A','index-instance-A','route-A','document-A',12,3)
tests=[
('same pair',a,a,'same-revision-pair'),
('higher seq',a,a[:4]+(15,3),'different-revision-pair'),
('term differs',a,a[:4]+(12,4),'different-revision-pair'),
('missing term',a,a[:4]+(12,None),'not-assessable'),
('different cluster',a,('cluster-B',)+a[1:],'different-scope'),
('recreated index',a,(a[0],'index-instance-B')+a[2:],'different-scope'),
('different route',a,a[:2]+('route-B',)+a[3:],'different-scope'),
('different document',a,a[:3]+('document-B',)+a[4:],'different-scope')]
for name,x,y,expected in tests:
    answer=compare(x,y);assert answer==expected;print(name+': '+answer)
print('PASS 8 known-answer checks')
