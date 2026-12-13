from pathlib import Path
from playwright.sync_api import sync_playwright
import json, copy, textwrap
root=Path(__file__).resolve().parent.parent
base=(root/'tests/new_cloud_test.py').read_text();exec(base.split('with sync_playwright() as pw:')[0],globals());source=(root/'public/index.html').read_text();base_rpc=rpc;progress={};public={};revision={};fail=False
def rpc(op,args):
 if op=='arcadeGet':
  u=args[0];return {'record':copy.deepcopy(progress.get(u)), 'rev':revision.get(u,0)}
 if op=='arcadeCommit':
  u,p,r,summary=args
  if fail:raise ValueError('Network failure')
  if revision.get(u,0)!=r: return False
  progress[u]=copy.deepcopy(p);public[u]=copy.deepcopy(summary);revision[u]=r+1;return True
 if op=='arcadeList':return [dict(id=k,**v) for k,v in public.items()]
 return base_rpc(op,args)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);helpers=base.split(' def page(auto=False,store=None):')[1].split(" a=page();prof(a,'Vianca');")[0];exec(textwrap.dedent(' def page(auto=False,store=None):'+helpers),globals())
 def new(store=None):
  p=page(store=store);p.evaluate('''()=>{boardQueue=()=>{};uiQueuePreview=()=>{};cloudAPI.mergeArcadeProgress=async(ctx,local,name)=>{for(let i=0;i<4;i++){const old=await testRPC('arcadeGet',[ctx.uid]),merged=arcadeMerge22(old.record||arcadeEmpty22(),local);if(await testRPC('arcadeCommit',[ctx.uid,merged,old.rev,arcadePublic22(merged,name)]))return merged;}throw Error('transaction conflict');};cloudAPI.listArcadeRankings=()=>testRPC('arcadeList',[]);}''');return p
 def play(p,e,mode='streak'):
  ev(p,'([e,m])=>{reviewerArcade.start(m,e);const a=reviewerArcade;while(!a.run.done){a.answer(0);a.next();}}',[e,mode])
 a=new();prof(a,'Vianca');ev(a,r'''()=>{openImport();$('title').value='Test';$('source').value=Array.from({length:12},(_,i)=>`${i+1}. Q ${i+1}?\nA. Yes ${i+1}\nB. No ${i+1}\nANSWER: A`).join('\n\n');$('start').click();renderLibrary()}''');connect(a);eid=ev(a,'library.exams[0].id');u=ev(a,'cloudTarget()');pid=ev(a,'activeProfileId');original=ev(a,'canonical(library)')
 # Legacy personal best migrates without inventing XP.
 ev(a,'''e=>{localStorage.removeItem(arcadeProgressKey);localStorage.setItem('vianca-arcade-v1',JSON.stringify({v:1,profiles:{[activeProfileId]:{best:{[e+'|survival']:{value:7,at:'2026-12-12T00:00:00Z'}},weak:{}}}}))}''',eid)
 assert ev(a,'arcadeSummary22(arcadeRead22()).xp')==0
 play(a,eid);assert ev(a,'arcadeSummary22(arcadeRead22()).xp')==145;assert ev(a,'arcadeSummary22(arcadeRead22()).today')==12;assert ev(a,'arcadeSummary22(arcadeRead22()).level')==2;assert ev(a,'arcadeSummary22(arcadeRead22()).combo')==12;assert ev(a,'canonical(library)')==original;report('12 unique correct answers award 120 XP + 25 daily quest XP; academic data untouched')
 play(a,eid,'survival');assert ev(a,'arcadeSummary22(arcadeRead22()).xp')==145;assert ev(a,'arcadeSummary22(arcadeRead22()).games')==2;report('replaying same questions earns no additional XP; records stay distinct')
 assert 'All checked' in sync(a),status(a);assert public[u]['xp']==145;assert len(progress[u]['runs'])==2
 c=new();prof(c,'vIaNcA');connect(c);assert ev(c,'cloudTarget()')==u;assert ev(c,'arcadeSummary22(arcadeRead22()).xp')==145;assert ev(c,'arcadeSummary22(arcadeRead22()).games')==2;report('same nickname on fresh device retrieves progression, bests, quest, achievements')
 # Independent devices play separately, then upload in arbitrary order.
 play(c,eid);play(a,eid);assert 'All checked' in sync(c),status(c);assert 'All checked' in sync(a),status(a);assert 'All checked' in sync(c),status(c);assert len(progress[u]['runs'])==4;assert public[u]['xp']==145;assert ev(c,'arcadeSummary22(arcadeRead22()).games')==4;report('concurrent offline run union preserves all four attempts without duplicate XP')
 f=new();prof(f,'Friend');connect(f);assert ev(f,'arcadeSummary22(arcadeRead22()).xp')==0;play(f,eid);assert 'All checked' in sync(f),status(f);assert len(public)==2;ev(f,'reviewerArcade.open()');f.get_by_role('button',name='All games',exact=True).click();f.locator('#arcadeRankPanel23 summary').click();f.get_by_role('button',name='Refresh',exact=True).click();f.wait_for_function('()=>!cloudBusy');assert 'Vianca' in ev(f,'$("arcade").textContent');report('independent nickname and two public ranking entries; private ledger not used for ranking display')
 # Day boundary and duplicate merges are deterministic.
 assert ev(a,'''()=>arcadeDay22(Date.parse('2026-12-13T16:00:00Z'))==='2026-12-14'&&arcadeDay22(Date.parse('2026-12-13T15:59:59Z'))==='2026-12-13' ''');assert ev(a,'()=>{const p=arcadeRead22();return canonical(arcadeMerge22(p,p))===canonical(p)}');report('daily reset at Manila midnight; merging same ledger is idempotent')
 fail=True;play(a,eid);assert 'All checked' in sync(a),status(a);assert 'pending' in ev(a,'arcadeStatus22');assert ev(a,'arcadeSummary22(arcadeRead22()).games')==5;fail=False;assert 'All checked' in sync(a),status(a);assert len(progress[u]['runs'])==5;report('failed Arcade upload retains local results and retries without duplicate records')
 # Timer timeout checkpoint persists across reload and stays locked in Exam mode.
 ev(a,'id=>{renderLibrary();openConfig(id);$("size").value="50";$("mode").value="exam";$("timerKind").value="question";$("timerLimit").value="1";$("start").click();state.timerV1.deadline=Date.now()-1;reviewer22.tick()}',eid);assert ev(a,'!!state.timeoutRevealV1 && state.at===0 && state.responses[0].selected===null && !$("feedback").hidden');assert ev(a,'document.querySelectorAll("#choices .correct").length')==1;assert ev(a,'answer(0)')==False;ev(a,'reviewer22.tick()');assert ev(a,'state.at')==0;sid=ev(a,'state.id');store=ev(a,'Object.fromEntries([libraryKey,activeProfileKey,arcadeProgressKey,"vianca-arcade-v1"].map(k=>[k,localStorage.getItem(k)]))');a.screenshot(path=str(root.parent/'timeout-mobile.png'),full_page=True)
 z=new(store);ev(z,'([e,s])=>resumeExam(e,s)',[eid,sid]);assert ev(z,'!!state.timeoutRevealV1 && state.at===0 && !$("feedback").hidden');ev(z,'next()');assert ev(z,'state.at')==1;assert ev(z,'!state.timeoutRevealV1');report('expired Exam question reveals and locks answer, survives reload, waits for explicit Next')
 assert not errors,errors;b.close()
