# Synthetic bounded suffix only; not Docker's actual retention, filter or time implementation.
events=[{'n':i,'node':'node-a','scope':'local','action':'start' if i in (30,270) else 'other'} for i in range(1,301)]
events.append({'n':301,'node':'node-b','scope':'local','action':'start'})
events.append({'n':302,'node':'node-b','scope':'swarm','action':'update'})
def selected(node,manager,action=None):
    # Teaching receipt fixture defines visible records before its suffix; not product behavior.
    visible=[e for e in events if (e['scope']=='local' and e['node']==node) or (e['scope']=='swarm' and manager)]
    suffix=visible[-256:]
    return [e['n'] for e in suffix if action is None or e['action']==action]
tests=[
('node-a historical start',selected('node-a', False,'start'),[270]),
('node-b historical start',selected('node-b',False,'start'),[301]),
('manager A swarm update',selected('node-a',True,'update'),[302]),
('worker A swarm update',selected('node-a',False,'update'),[]),
('manager B swarm update',selected('node-b',True,'update'),[302]),
('suffix length A',len(selected('node-a',False)),256),
('suffix first A',selected('node-a', False)[0],45),
('earlier start omitted',30 in selected('node-a',False),False)]
for name,actual,expected in tests:
    assert actual==expected,(name,actual,expected)
    print(name+': '+str(actual))
print('PASS 8 known-answer checks')
