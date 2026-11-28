import json,shutil
d='/tmp/claude-0/-home-user/6ca27b30-a662-5612-8d1f-699d722ece04/scratchpad/'
src=json.load(open('/mnt/project-files/handson/missions.json'))
keep=["slot","points","basic","boss","files_by_session","benefit","round","form_url","principles","id","zone","title","skill","form","minutes","stars","vj_intro","vj_hint","files","steps","prompt_template","learn","artifact","rule_questions"]
ms=[dict({k:m[k] for k in keep if k in m},submit=[dict({"key":q["key"],"question":q["question"],"type":q["type"]},**({"options":[str(o) for o in q["options"]]} if isinstance(q.get("options"),list) else {})) for q in m.get("submit",[])]) for m in src["missions"]]
import re as _r
for m in ms:  # form_url 검사: 구글 폼 주소만 허용
  if m.get('form_url') and not _r.match(r'^https://(docs\.google\.com/forms/|forms\.gle/)',m['form_url']): print('WARN form_url 제외',m['id']); m['form_url']=None
pts=json.load(open('/mnt/project-files/points/points-1기.json'))
# 정본: missions.json(미션=태스크, id 그대로). points-1기.json(v0.4~)은 미션 id별 포인트만 붙임. 없으면 missions.json의 points
P={t['id']:t for t in pts['tasks']}
T=[]
for m in ms:
  t=P.get(m['id'],{})
  T.append({k:v for k,v in dict(id=m['id'],source=m['id'],points=t.get('points',m.get('points',0)),submitUrl=t.get('submitUrl')).items() if v is not None})
EX=[]
CATP='/mnt/project-files/office-world/participant/tasks-catalog.json'
CAT=json.load(open(CATP))
PT={x['id']:x['points'] for x in T}
mm={m['id']:m for m in ms}
for t in CAT['tasks']:
  m=mm.get(t.get('mission'))
  if t.get('mission') and not m: print('WARN catalog mission missing',t['id']); t['round']=t.get('round') if t.get('round')=='next' else 'next'
  if m:
    t.update(minutes=m.get('minutes'),form=m.get('form'),points=PT.get(m['id']),zone=m.get('zone'),slot=m.get('slot'))
    if m.get('benefit'): t['benefit']=m['benefit']
    if m.get('round'): t['round']={'this':'current','next':'next'}.get(m['round'],t.get('round'))
have={t.get('mission') for t in CAT['tasks']}
for m in ms:
  if m['id'] not in have:
    print('INFO mission not in catalog, auto-added',m['id']); CAT['tasks'].insert(len([t for t in CAT['tasks'] if t.get('round')=='current']),dict(id=m['id'],mission=m['id'],round={'this':'current','next':'next'}.get(m.get('round'),'current'),category='basic',icon='✨',title=m['title'],desc=m.get('vj_intro',''),benefit=m.get('benefit',''),minutes=m.get('minutes'),form=m.get('form'),points=PT.get(m['id']),zone=m.get('zone')))
CR=src.get('course_rules',{}) or {}
COURSEJ=json.dumps({'slots':CR.get('slots',{}),'onboarding':CR.get('onboarding',{}),'after_deadline':CR.get('after_deadline')},ensure_ascii=False)
CATJ=json.dumps({k:CAT[k] for k in ['rounds','categories','tasks']},ensure_ascii=False)
open(d+'point-tasks.html','w').write(open(d+'point_src.html').read().replace('/*__CATALOG__*/',CATJ).replace('/*__COURSE__*/',COURSEJ))
import re as _re
LOT={'dates':[s['date'] for s in pts.get('sessions',[])],'times':sorted({m.group(0) for w in pts.get('lottery',{}).get('small',{}).get('when',[]) for m in [_re.search(r'\d{1,2}:\d{2}',w)] if m})}
print('tasks',[(x['id'],x['points'],'json' if x['id'] in P else 'missions') for x in T])
TJ=json.dumps(T,ensure_ascii=False)
open(d+'participant-mode.js','w').write(open(d+'pm_src.js').read().replace('/*__MISSIONS__*/',json.dumps(ms,ensure_ascii=False)).replace('/*__TASKS__*/',TJ).replace('/*__EXTRA__*/',json.dumps(EX,ensure_ascii=False)).replace('/*__CATALOG__*/',CATJ).replace('/*__COURSE__*/',COURSEJ).replace('/*__LOTTERY__*/',json.dumps(LOT)).replace('/*__NOTICES__*/',json.dumps([n for n in src.get('notices',[]) if isinstance(n,str)],ensure_ascii=False)))
am=[{k:m[k] for k in ["id","zone","title","stars","form","minutes"] if k in m} for m in src["missions"]]
open(d+'admin-points.html','w').write(open(d+'admin_src.html').read().replace('/*__MISSIONS__*/',json.dumps(am,ensure_ascii=False)).replace('/*__TASKS__*/',TJ).replace('/*__EXTRA__*/',json.dumps(EX,ensure_ascii=False)))
# index-participant.html은 저장소(라이언 수정 포함) 버전을 그대로 씀. 다시 만들지 않음
for f in ['participant-mode.js','admin-points.html','point-tasks.html']: shutil.copy(d+f,d+'pmtest/')
