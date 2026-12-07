import json
from pathlib import Path
r=Path(__file__).parent;L=lambda p:json.loads((r/p).read_text(encoding='utf-8'))
a=L('data/actors.json');c=L('data/claims.json');e=L('data/evidence.json');rs=L('data/relations.json');s=L('data/sources.json');t=L('config/taxonomy.json');m=L('data/meta.json')
for name,xs in [('actors',a),('claims',c),('evidence',e),('relations',rs),('sources',s)]:assert len({x['id'] for x in xs})==len(xs),name
A={x['id'] for x in a};E={x['id'] for x in e};S={x['id'] for x in s}
for x in a:assert set(x['categories'])<=set(t['categories']),x['id']
for x in c:assert x['subject_id'] in A and x['project_id'] in A and x['value'] in t['stances'] and x['certainty'] in t['certainty_levels'] and set(x['evidence_ids'])<=E,x['id']
for x in e:assert not x.get('source_id') or x['source_id'] in S,x['id']
for x in rs:assert x['source_id'] in A and x['target_id'] in A and x['type'] in t['relation_types'] and set(x['evidence_ids'])<=E,x['id']
for x in m.get('griefs',[]):assert set(x.get('evidence_ids',[]))<=E and set(x.get('source_ids',[]))<=S
for x in m.get('vigilance_evidence_ids',[]):assert set(x)<=E
print(f'OK: {len(a)} acteurs, {len(c)} positions, {len(rs)} relations, {len(e)} preuves, {len(s)} sources')

# Contrôles de cohérence des jalons, de la chronologie et des sources de vigilance.
from datetime import date
ct=L('data/content.json');tl=L('data/timeline.json')
assert len(m['vigilance'])==len(m['vigilance_evidence_ids'])
assert len({x['id'] for x in tl})==len(tl)==len({x['actor_id'] for x in tl})
for x in ct['milestones']+ct['fact_sheet']:
 assert x['evidence_ids'] and set(x['evidence_ids'])<=E,x['id']
for x in tl:
 assert x['actor_id'] in A and x['event_type']==t['timeline']['event_type'],x['id']
 assert x['category'] in {v['id'] for v in t['timeline']['categories']},x['id']
 if x['status']=='confirmed':
  assert x['date_precision'] in ('day','month') and date.fromisoformat(x['date'])<=date.fromisoformat(m['last_updated']),x['id']
  assert x['source_ids'] and set(x['source_ids'])<=S and x['evidence_ids'] and set(x['evidence_ids'])<=E,x['id']
 else:assert x['status']=='undated' and x['date'] is None,x['id']
print('Évolution et jalons validés:',len(tl),len(ct['milestones']))
