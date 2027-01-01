def state(status,pid=None,scope=True):
    if not scope:
        return 'unresolved-instance'
    if status in {'created','running'} and (type(pid) is not int or pid<1):
        return 'linux-process-field-unqualified'
    return {
        'creating':'creation-in-progress',
        'created':'created-program-not-yet-executed',
        'running':'program-executed-not-exited',
        'stopped':'exit-reported-cause-unresolved',
    }.get(status,'implementation-status-unresolved')

def config(scope,bound,current_digest):
    if not scope or not current_digest:
        return 'configuration-unresolved'
    if not bound:
        return 'observed-bytes-only'
    return 'create-bound-configuration'

cases=[
 ('creating',state('creating'),'creation-in-progress'),
 ('created',state('created',123),'created-program-not-yet-executed'),
 ('running',state('running',123),'program-executed-not-exited'),
 ('stopped',state('stopped'),'exit-reported-cause-unresolved'),
 ('created-missing-pid',state('created'),'linux-process-field-unqualified'),
 ('running-invalid-pid',state('running',0),'linux-process-field-unqualified'),
 ('vendor-status',state('paused',123),'implementation-status-unresolved'),
 ('unresolved-instance',state('running',123,False),'unresolved-instance'),
 ('create-bound',config(True,True,'digest-A'),'create-bound-configuration'),
 ('later-config',config(True,False,'digest-B'),'observed-bytes-only'),
 ('missing-digest',config(True,True,None),'configuration-unresolved'),
 ('other-instance',config(False,True,'digest-A'),'configuration-unresolved'),
]
for name,actual,expected in cases:
    assert actual==expected,(name,actual,expected)
    print(f'{name}: {actual}')
print(f'PASS {len(cases)} known-answer checks')
