from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent; src=(R/'public/index.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
 def page():
  p=b.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();window.testStore=m;Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true;}''');p.set_content(src);return p
 a=page();a.evaluate('''()=>{$('profileName').value='Test One';createProfile();openImport();$('sample').click();$('choiceOrder').value='original';$('start').click();answer(0);next();renderLibrary();const e=library.exams[0];studyFavorite24(e.id,e.questions[0].id,true);plannerChange25(uid(),{title:'Task one',kind:'task',date:arcadeDay22()});reviewerStudy24.open();reviewerStudy24.start('flash',reviewerStudy24.rows().slice(0,2));reviewerArcade.open();reviewerArcade.start('fish',e.id,60,2,{replace:true});}''')
 a.evaluate('''()=>{renderProfiles();$('profileName').value='Test Two';createProfile();const e=library.exams[0];studyFavorite24(e.id,e.questions[1].id,true);plannerChange25(uid(),{title:'Task two',kind:'task',date:arcadeDay22()});}''')
 d=a.evaluate('buildRecovery30()');assert len(d['profiles'])==2 and len(d['library']['sessions'])==1
 p1,p2=[p['id'] for p in d['library']['profiles']];assert d['profiles'][p1]['practice'] and d['profiles'][p1]['arcadeCheckpoint'];assert d['profiles'][p2]['practice'] is None and d['profiles'][p2]['arcadeCheckpoint'] is None
 assert d['profiles'][p1]['study']!=d['profiles'][p2]['study'];assert d['profiles'][p1]['planner']!=d['profiles'][p2]['planner']
 a.evaluate('''d=>{const before=JSON.stringify([...testStore]);inspectRecovery30(d);if(before!==JSON.stringify([...testStore]))throw Error('Inspection mutated data')}''',d)
 print('PASS two-profile recovery bundle isolation, checkpoint ownership and non-mutating inspection',flush=True)
 c=page();c.evaluate('''async d=>{await restoreBackup(new File([JSON.stringify({format:'offline-exam-reviewer-library',version:3,library:d.library})],'library.json'));}''',d)
 assert c.evaluate('library.profiles.length')==2 and c.evaluate('library.sessions.length')==1
 for pid in [p1,p2]:
  # Exercise the same validated merge/write paths used by the per-profile restore controls.
  c.evaluate('''([id,x])=>{setActive(id);arcadeWrite22(id,arcadeMerge22(arcadeRead22(id),arcadeValidate22(x.arcade)));studyWrite24(id,studyMerge24(studyRead24(id),studyValidate24(x.study)));plannerWrite25(id,plannerMerge25(plannerRead25(id),plannerValidate25(x.planner)));}''',[pid,d['profiles'][pid]])
  assert c.evaluate('studyRead24()')==d['profiles'][pid]['study'];assert c.evaluate('plannerRead25()')==d['profiles'][pid]['planner']
 print('PASS academic library restore into fresh browser plus independent validated per-profile study/planner/Arcade merge paths',flush=True)
 assert not errors,errors;b.close()
