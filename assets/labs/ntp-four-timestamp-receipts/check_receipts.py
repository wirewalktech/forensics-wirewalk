from fractions import Fraction
def calc(row,matched=True):
    if not matched or any(x is None for x in row): return 'unavailable'
    t1,t2,t3,t4=row
    if t3<t2 or t4<t1: return 'inconsistent-local-order'
    theta=Fraction((t2-t1)+(t3-t4),2)
    delta=(t4-t1)-(t3-t2)
    if delta<0:return 'negative-residual-review'
    return (theta,delta)
tests=[
('symmetric positive',(0,130,150,80),True,(100,60)),
('symmetric negative',(0,-70,-50,80),True,(-100,60)),
('asymmetric',(0,110,130,80),True,(80,60)),
('half unit',(0,10,10,3),True,(Fraction(17,2),3)),
('missing',(0,10,None,3),True,'unavailable'),
('unmatched',(0,10,10,3),False,'unavailable'),
('server order',(0,10,9,3),True,'inconsistent-local-order'),
('client order',(2,10,10,1),True,'inconsistent-local-order'),
('negative residual',(0,10,20,2),True,'negative-residual-review'),
('zero residual',(0,10,20,10),True,(10,0))]
for name,row,matched,expected in tests:
    answer=calc(row,matched)
    assert answer==expected,(name,answer,expected)
    print(name+': '+('/'.join(map(str,answer))+' ms (offset/delay)' if isinstance(answer,tuple) else answer))
print('PASS 10 known-answer checks')
