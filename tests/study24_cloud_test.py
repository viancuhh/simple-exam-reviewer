from pathlib import Path
from playwright.sync_api import sync_playwright
import copy,textwrap
root=Path(__file__).resolve().parent.parent
base=(root/'tests/new_cloud_test.py').read_text();exec(base.split('with sync_playwright() as pw:')[0],globals());source=(root/'public/index.html').read_text();base_rpc=rpc;records={};rev={};fail=False
def rpc(op,args):
 if op=='studyGet':
  u=args[0];return {'record':copy.deepcopy(records.get(u)),'rev':rev.get(u,0)}
 if op=='studyCommit':
  u,d,r=args
  if fail:raise ValueError('Simulated network failure')
  if rev.get(u,0)!=r:return False
  records[u]=copy.deepcopy(d);rev[u]=r+1;return True
 return base_rpc(op,args)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);helpers=base.split(' def page(auto=False,store=None):')[1].split(" a=page();prof(a,'Vianca');")[0];exec(textwrap.dedent(' def page(auto=False,store=None):'+helpers),globals())
 def new():
  p=page();p.evaluate('''()=>{boardQueue=()=>{};uiQueuePreview=()=>{};cloudAPI.mergeStudyTools=async(ctx,local)=>{for(let i=0;i<4;i++){const old=await testRPC('studyGet',[ctx.uid]);const d=studyMerge24(old.record||studyEmpty24(),local);if(await testRPC('studyCommit',[ctx.uid,d,old.rev]))return d;}throw Error('Study conflict');};}''');return p
 a=new();prof(a,'Vianca');ev(a,"()=>{openImport();$('sample').click();$('start').click();renderLibrary()}");connect(a);eid=ev(a,'library.exams[0].id');qids=ev(a,'library.exams[0].questions.map(q=>q.id)');u=ev(a,'cloudTarget()');
 ev(a,'([e,q])=>{studyFavorite24(e,q,true);studyRate24(e,q,"good")}',[eid,qids[0]]);assert 'All checked' in sync(a),status(a);assert records[u]['items'][eid+'|'+qids[0]]['favorite']['value']
 c=new();prof(c,'vIaNcA');connect(c);assert ev(c,'cloudTarget()')==u;assert ev(c,'Object.values(studyRead24().items)[0].favorite.value');assert ev(c,'Object.values(studyRead24().items)[0].schedule.rating')=='good';report('Same-nickname fresh device retrieves favorite and flashcard schedule')
 ev(a,'([e,q])=>studyFavorite24(e,q,false)',[eid,qids[0]]);ev(c,'([e,q])=>studyRate24(e,q,"easy")',[eid,qids[0]]);ev(c,'([e,q])=>studyFavorite24(e,q,true)',[eid,qids[1]]);assert 'All checked' in sync(a);assert 'All checked' in sync(c);assert 'All checked' in sync(a);d=records[u]['items'];assert not d[eid+'|'+qids[0]]['favorite']['value'];assert d[eid+'|'+qids[0]]['schedule']['rating']=='easy';assert d[eid+'|'+qids[1]]['favorite']['value'];report('Independent fields merge, unstar tombstone survives stale device, separate question retained')
 f=new();prof(f,'Friend');connect(f);assert ev(f,'Object.keys(studyRead24().items).length')==0;report('Separate nickname cannot receive personal study records in the mock workflow')
 fail=True;ev(a,'([e,q])=>studyFavorite24(e,q,true)',[eid,qids[2]]);sync(a);assert 'pending' in ev(a,'studyStatus24');assert ev(a,'([e,q])=>studyRead24().items[e+"|"+q].favorite.value',[eid,qids[2]]);fail=False;assert 'All checked' in sync(a);assert records[u]['items'][eid+'|'+qids[2]]['favorite']['value'];report('Failed upload retains local data, next sync retries')
 assert ev(a,'()=>{const d=studyRead24();return canonical(studyMerge24(d,d))===canonical(d)}');assert not errors,errors;b.close()
