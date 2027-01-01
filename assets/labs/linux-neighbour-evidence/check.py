def state(value):
    return {
        'reachable':'reported-valid-reachability-period',
        'stale':'binding-freshness-uncertain',
        'delay':'validation-deferred',
        'probe':'validation-in-progress',
        'incomplete':'resolution-incomplete',
        'failed':'validation-failed-not-global-absence',
        'permanent':'administrative-lifetime',
        'noarp':'valid-without-validation-attempt',
        'none':'pseudo-state',
    }.get(value,'unknown-state')

def compare(a,b,scope=True,ordered=True):
    if not scope or not ordered:
        return 'unresolved-comparison'
    if not a or not b:
        return 'binding-unresolved'
    return 'same-reported-binding' if a==b else 'different-reported-binding'

cases=[
 ('reachable',state('reachable'),'reported-valid-reachability-period'),
 ('stale',state('stale'),'binding-freshness-uncertain'),
 ('delay',state('delay'),'validation-deferred'),
 ('probe',state('probe'),'validation-in-progress'),
 ('incomplete',state('incomplete'),'resolution-incomplete'),
 ('failed',state('failed'),'validation-failed-not-global-absence'),
 ('permanent',state('permanent'),'administrative-lifetime'),
 ('noarp',state('noarp'),'valid-without-validation-attempt'),
 ('none',state('none'),'pseudo-state'),
 ('unknown',state('other'),'unknown-state'),
 ('same',compare('A','A'),'same-reported-binding'),
 ('different',compare('A','B'),'different-reported-binding'),
 ('foreign-scope',compare('A','B',False),'unresolved-comparison'),
 ('unknown-order',compare('A','B',True,False),'unresolved-comparison'),
 ('missing-binding',compare('A',None),'binding-unresolved'),
]
for label,actual,expected in cases:
    assert actual==expected,(label,actual,expected)
    print(f'{label}: {actual}')
print(f'PASS {len(cases)} known-answer checks')
