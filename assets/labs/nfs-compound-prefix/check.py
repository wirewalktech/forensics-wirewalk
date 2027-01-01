def classify(request, results, terminal, covered=True, paired=True):
    # Closed abstract labels; not an RPC or NFS parser.
    if not paired:
        return 'unpaired'
    if not covered:
        return 'incomplete'
    if terminal == 'minor-mismatch':
        return 'pre-evaluation-rejection' if not results else 'inconsistent'
    if not request or not results or len(results) > len(request):
        return 'inconsistent'
    for i, (label, state) in enumerate(results):
        if label != request[i] or state not in {'ok','error'}:
            return 'inconsistent'
        if state == 'error':
            if i != len(results)-1 or terminal != 'error':
                return 'inconsistent'
            return 'failure-prefix'
    if terminal == 'ok' and len(results) == len(request):
        return 'all-reported-success'
    return 'inconsistent'

r = ['scope','action','verify','inspect']
ok = [(x,'ok') for x in r]
prefix = ok[:2]+[('verify','error')]
cases = [
    ('all',r,ok,'ok',True,True,'all-reported-success'),
    ('middle',r,prefix,'error',True,True,'failure-prefix'),
    ('first',r,[('scope','error')],'error',True,True,'failure-prefix'),
    ('truncated',r,ok[:2],'ok',False,True,'incomplete'),
    ('unpaired',r,ok,'ok',True,False,'unpaired'),
    ('short-ok',r,ok[:2],'ok',True,True,'inconsistent'),
    ('wrong-order',r,[('action','ok')]+ok[1:],'ok',True,True,'inconsistent'),
    ('after-failure',r,prefix+[('inspect','ok')],'error',True,True,'inconsistent'),
    ('wrong-terminal',r,prefix,'ok',True,True,'inconsistent'),
    ('minor-mismatch',r,[],'minor-mismatch',True,True,'pre-evaluation-rejection'),
    ('repeat-name',['scope','scope'],[('scope','ok'),('scope','error')],'error',True,True,'failure-prefix'),
]
for name, request, results, status, covered, paired, expected in cases:
    actual=classify(request,results,status,covered,paired)
    assert actual == expected, (name, actual, expected)
    print(f'{name}: {actual}')
print(f'PASS {len(cases)} known-answer checks')
