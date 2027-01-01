def review(event,scoped=True,matched=True,response='success',attr=None):
    # This function labels already qualified invented observations.
    if not scoped:
        return 'unresolved-scope'
    if event=='transport-loss':
        return 'loss-not-close'
    if event=='grant-request':
        return 'request-not-grant'
    if event not in {'grant','reconnect','close'}:
        return 'unresolved-event'
    if not matched or response is None:
        return 'unresolved-pair'
    if response=='error':
        return f'{event}-reported-error'
    if response!='success':
        return 'unresolved-response'
    if event=='close':
        if attr is True:
            return 'close-attributes-qualified'
        if attr is False:
            return 'close-attributes-unqualified'
        return 'close-attribute-flag-unobserved'
    return f'{event}-reported-success'

cases=[
 ('grant-request',('grant-request',),'request-not-grant'),
 ('grant',('grant',),'grant-reported-success'),
 ('loss',('transport-loss',),'loss-not-close'),
 ('reconnect',('reconnect',),'reconnect-reported-success'),
 ('reconnect-error',('reconnect',True,True,'error'),'reconnect-reported-error'),
 ('unmatched',('reconnect',True,False),'unresolved-pair'),
 ('scope-conflict',('reconnect',False),'unresolved-scope'),
 ('close-no-flag',('close',True,True,'success',False),'close-attributes-unqualified'),
 ('close-with-flag',('close',True,True,'success',True),'close-attributes-qualified'),
 ('close-flag-missing',('close',),'close-attribute-flag-unobserved'),
 ('close-no-result',('close',True,True,None),'unresolved-pair'),
 ('close-error',('close',True,True,'error',True),'close-reported-error'),
 ('unknown-status',('reconnect',True,True,'other'),'unresolved-response'),
]
for name,args,wanted in cases:
    actual=review(*args)
    assert actual==wanted,(name,actual,wanted)
    print(f'{name}: {actual}')
print(f'PASS {len(cases)} known-answer checks')
