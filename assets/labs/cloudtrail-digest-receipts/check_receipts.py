def classify(signature,chain,logs,kind='regular'):
    # status inputs are stipulated; no cryptographic validation here.
    if signature=='invalid':return 'signature-failure'
    if signature!='valid':return 'signature-unresolved'
    if chain=='missing':return 'chain-unresolved'
    if chain=='mismatch':return 'chain-failure'
    if chain not in ('linked','documented-start'):return 'chain-unresolved'
    if 'bad' in logs:return 'listed-log-hash-failure'
    if 'absent' in logs:return 'listed-log-unavailable'
    if any(x!='ok' for x in logs):return 'listed-log-unresolved'
    if not logs:return 'empty-listed-delivery-set'
    return 'backfill-listed-set-verified' if kind=='backfill' else 'listed-set-verified'
tests=[
('regular',('valid','linked',['ok']),'listed-set-verified'),
('start',('valid','documented-start',['ok']),'listed-set-verified'),
('empty',('valid','linked',[]),'empty-listed-delivery-set'),
('unsigned',('unknown','linked',['ok']),'signature-unresolved'),
('bad signature',('invalid','linked',['ok']),'signature-failure'),
('missing predecessor',('valid','missing',['ok']),'chain-unresolved'),
('bad predecessor',('valid','mismatch',['ok']),'chain-failure'),
('missing log',('valid','linked',['absent']),'listed-log-unavailable'),
('wrong hash',('valid','linked',['ok','bad']),'listed-log-hash-failure'),
('unknown hash',('valid','linked',['unknown']),'listed-log-unresolved'),
('backfill',('valid','linked',['ok'],'backfill'),'backfill-listed-set-verified')]
for name,args,expect in tests:
    a=classify(*args); assert a==expect; print(name+': '+a)
print('PASS 11 known-answer checks')
