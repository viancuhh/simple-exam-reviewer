from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib,copy
P=Path(__file__).resolve().parent/'fixtures'; source=(P.parent.parent/'public/index.html').read_text(); baseline=(P/'Offline_Exam_Reviewer_v1.4.html').read_bytes(); digest=hashlib.sha256(baseline).hexdigest()
nicknames={}; bindings={}; merges={}; receipts={}; rankings={}; accounts={}; members=set(); profiles={}; exams={}; sessions={}; counts={'exam':0,'session':0,'profile':0,'examRead':0,'ranking':0}; invite='ab'*16; errors=[]
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def rpc(op,args):
 if op=='authenticate':
  code,create=args
  if code not in accounts:
   if not create:raise ValueError('unknown code')
   accounts[code]='cloud-'+str(len(accounts)+1)
  return accounts[code]
 if op=='enroll':
  u,=args
  members.add(u)
  return None
 if op=='claimNickname':
  key,actor=args; assert actor in members
  target=nicknames.get(key,actor)
  if actor in bindings and bindings[actor]!=(key,target):raise ValueError('background account already bound')
  nicknames.setdefault(key,actor);bindings.setdefault(actor,(key,target));return target
 if op=='getMerge':return copy.deepcopy(merges.get(args[0]))
 if op=='markMerge':
  actor,target,key=args;assert bindings[actor]==(key,target);merges[actor]={'uid':target,'key':key};return None
 if op=='mergeSession':
  ctx,actor,receipt,i,fork,payload=args;target=ctx['uid'];assert bindings[actor][1]==target
  if (actor,receipt) in receipts:return receipts[actor,receipt]
  store=sessions.setdefault(target,{});old=store.get(i);dest=i
  if old and (old['deleted'] or json.loads(old['payload'])!=json.loads(payload)):dest=fork
  if dest not in store:
   data=json.loads(payload);data['id']=dest;store[dest]={'rev':1,'payload':json.dumps(data,sort_keys=True,separators=(',',':')),'deleted':False};counts['session']+=1
  receipts[actor,receipt]=dest;return dest
 if op=='transferExam':
  i,actor,target=args;h=exams[i]['header'];assert bindings[actor][1]==target
  if h['owner']==actor:h.update(owner=target,rev=h['rev']+1)
  return None
 if op=='getRanking':return copy.deepcopy(rankings.get(args[0],{}).get(args[1]))
 if op=='listRankings':return [dict(id=i,**copy.deepcopy(r)) for i,r in rankings.get(args[0],{}).items()]
 if op=='writeRanking':
  ctx,eid,value,expected=args;u=ctx['uid'];assert u in members
  store=rankings.setdefault(eid,{});old=store.get(u)
  if (old['rev'] if old else None)!=expected:raise ValueError('ranking CAS rejected')
  if value is None:store.pop(u,None)
  else:
   assert set(value)-{'avatar'}=={'name','contentHash','total','reviewed','mastered','firstCorrect','firstTotal','streak','examCorrect','examTotal'}
   if 'avatar' in value: assert set(value['avatar'])=={'face','color'} and value['avatar']['color'] in ['sage','peach','lavender','blue','cream','pink','mint','lemon','lilac','coral','sky','stone','mocha','slate','olive','berry','aqua','snow'] and 0<len(value['avatar']['face'])<=32
   assert value['contentHash']==exams[eid]['header']['contentHash']
   assert 0<=value['mastered']<=value['reviewed']<=value['total']
   store[u]=dict(value,rev=(old['rev']+1 if old else 1))
  counts['ranking']+=1;return None
 if op=='getProfile':return copy.deepcopy(profiles.get(args[0]))
 if op=='listExams':return [dict(id=i,**copy.deepcopy(e['header'])) for i,e in exams.items()]
 if op=='listSessions':return [dict(id=i,**copy.deepcopy(s)) for i,s in sessions.get(args[0],{}).items()]
 if op=='readExam':counts['examRead']+=1;return copy.deepcopy(exams[args[0]['id']]['content'])
 if op=='writeExam':
  ctx,i,meta,expected,content,contentHash=args; old=exams.get(i,{}).get('header');u=ctx['uid'];assert u in members
  if (old['rev'] if old else None)!=expected:raise ValueError('CAS rejected')
  if old and old['owner']!=u:raise ValueError('owner only')
  header={**old,**meta,'rev':old['rev']+1} if old else {**meta,'owner':u,'rev':1,'parts':1,'contentHash':contentHash}
  exams[i]={'header':header,'content':copy.deepcopy(content if not old else exams[i]['content'])};counts['exam']+=1;return header
 if op=='writeRecord':
  ctx,kind,i,payload,deleted,expected=args;u=ctx['uid'];assert u in members
  store=profiles if kind=='profile' else sessions.setdefault(u,{})
  k=u if kind=='profile' else i;old=store.get(k)
  if (old['rev'] if old else None)!=expected:raise ValueError('CAS rejected')
  data={'rev':old['rev']+1 if old else 1,'payload':payload,'deleted':deleted};store[k]=data;counts[kind]+=1;return data
 raise ValueError(op)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);
 def page(auto=False,store=None):
  p=b.new_page(viewport={'width':390,'height':844});p.on('pageerror',lambda e:errors.append(str(e)));p.expose_function('testRPC',rpc);p.expose_function('testSHA',sha);p.goto('about:blank');p.evaluate('''()=>{const data=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data.has(k)?data.get(k):null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)}});window.confirm=()=>true;}''');p.evaluate('obj=>{for(const [k,v] of Object.entries(obj))localStorage.setItem(k,v)}',store or {});p.set_content(source);p.evaluate('''()=>{cloudConfigured=()=>true;cloudHosted=()=>true;digest=async v=>testSHA(typeof v==='string'?v:canonical(v));cloudAPI={getMerge:(...a)=>testRPC('getMerge',a),markMerge:(...a)=>testRPC('markMerge',a),mergeSession:(...a)=>testRPC('mergeSession',a),transferExam:(...a)=>testRPC('transferExam',a),claimNickname:(...a)=>testRPC('claimNickname',a),authenticate:(...a)=>testRPC('authenticate',a),enroll:(...a)=>testRPC('enroll',a),getProfile:(...a)=>testRPC('getProfile',a),listExams:(...a)=>testRPC('listExams',a),listSessions:(...a)=>testRPC('listSessions',a),readExam:(...a)=>testRPC('readExam',a),writeExam:async(ctx,id,meta,expected,content)=>testRPC('writeExam',[ctx,id,meta,expected,content,await digest(canonical(content))]),writeRecord:(...a)=>testRPC('writeRecord',a),getRanking:(...a)=>testRPC('getRanking',a),listRankings:(...a)=>testRPC('listRankings',a),writeRanking:(...a)=>testRPC('writeRanking',a)};cloudIdleStatus();}''');
  if not auto:p.evaluate('cloudSchedule=()=>{}')
  else:p.evaluate('cloudSchedule(20)')
  return p
 def ev(p,x,arg=None):return p.evaluate(x,arg) if arg is not None else p.evaluate(x)
 def report(x):print('PASS',x,flush=True)
 def status(p):return ev(p,"$('cloudStatus').textContent")
 def sync(p):ev(p,'async()=>await syncCloud()');return status(p)
 def prof(p,name):ev(p,'n=>{$("profileName").value=n;createProfile()}',name)
 def connect(p):assert 'All checked' in sync(p),status(p);assert ev(p,'!!cloudLink()?.enrolled'),status(p)
 def recover(p,code):ev(p,'async c=>{$("cloudRecovery").value=c;await recoverCloud()}',code);assert ev(p,'!!cloudLink()?.enrolled'),status(p)
 a=page();prof(a,'Vianca');
 for i in range(4):ev(a,r'''i=>{openImport();$('title').value='Subject '+i;$('source').value=Array.from({length:500},(_,j)=>`${j+1}. Question ${j+1}?\nA. Alpha\nB. Beta\nC. Gamma\nANSWER: B. Beta`).join('\n\n');$('start').click();answer(0);next();answer(1);$('unsure').click();renderLibrary();}''',i)
 original=ev(a,'copy(library)');connect(a);assert 'All checked' in sync(a),status(a);assert len(exams)==4 and sum(len(x['content']['questions']) for x in exams.values())==2000;auid=ev(a,'cloudLink().uid');acode=ev(a,'cloudLink().code');assert len(sessions[auid])==4;assert ev(a,'canonical(library)')==ev(a,'x=>canonical(x)',original);report('automatic enrollment and migration: 4 x 500 questions, 4 sessions, local data unchanged');assert len(rankings)==4 and all(auid in r for r in rankings.values());assert all(r[auid]['reviewed']==1 and r[auid]['firstTotal']==1 and r[auid]['firstCorrect']==0 for r in rankings.values());assert ev(a,'lastImportReceipt.verified');assert 'confirmed online' in ev(a,"$('receiptCloud').textContent");report('only aggregate rankings published; local import receipt becomes verified online')
 oldcounts=counts.copy();assert 'All checked' in sync(a);assert counts==oldcounts;report('unchanged sync writes nothing and reuses existing exam content')
 f=page();prof(f,'Friend 1');connect(f);assert 'All checked' in sync(f),status(f);fuid=ev(f,'cloudLink().uid');assert fuid!=auid and ev(f,'library.exams.length')==4 and ev(f,'mySessions().length')==0;eid=ev(a,'library.exams[0].id');ev(f,'id=>{openConfig(id);$("start").click();answer(1);renderLibrary()}',eid);assert 'All checked' in sync(f),status(f);assert len(sessions[fuid])==1 and len(sessions[auid])==4;report('friend uses same shared exam and distinct cloud review namespace');assert fuid in rankings[eid] and auid in rankings[eid];ev(f,'async id=>{openStatistics();while(cloudBusy)await new Promise(r=>setTimeout(r,5));$("rankingExam").value=id;await fetchRankings();}',eid);assert ev(f,'rankingRows.length')==2,(ev(f,'$("rankingStatus").textContent'),ev(f,'rankingRows'),rankings.get(eid));report('two independent profiles see group leaderboard summaries, not private sessions')
 # Dashboard preview: same real ranking records and filters as the detailed rankings, no writes.
 ev(f,'()=>{renderLibrary()}');f.wait_for_function('()=>!cloudBusy',timeout=10000);ev(f,'async id=>{$("dashRankExam").value=id;await uiFetchPreview(true)}',eid);expected=ev(f,'()=>leaderboardOrder(rankingRows,"accuracy",examBy($("dashRankExam").value).questions.length).slice(0,3).map(r=>r.name)');assert expected and ev(f,'$("dashRankList").children.length')==len(expected),(expected,ev(f,'$("dashRankStatus").textContent'),ev(f,'$("dashRankList").textContent'));assert all(name in ev(f,'$("dashRankList").textContent') for name in expected);before=counts.copy();ev(f,'async()=>{await uiFetchPreview(false);await uiFetchPreview(false)}');assert counts==before;ev(f,'$("uiRankLink").click()');f.wait_for_function('()=>!cloudBusy',timeout=10000);assert ev(f,'$("rankingExam").value')==eid;assert ev(f,'rankingRows.length')==2;report('dashboard leaderboard preview uses published same-exam rankings, preserves selected exam, and cached refresh does not write')
 c=page();recover(c,acode);assert 'All checked' in sync(c),status(c);assert ev(c,'cloudLink().uid')==auid and ev(c,'library.exams.length')==4 and ev(c,'mySessions().length')==4;assert ev(c,'profileBy().name')=='Vianca';report('recovery code retrieves same cloud profile, exams, and progress on a new browser')
 # credential not in backups; per-profile appearance sync
 ev(a,'()=>{appearance={...appearance,theme:"dark",size:22};persistAppearance()}');assert 'All checked' in sync(a),status(a);assert 'All checked' in sync(c),status(c);assert ev(c,'appearance.theme==="dark"&&appearance.size===22');assert ev(f,'appearance.theme')=='cream';assert acode not in ev(a,'JSON.stringify(library)');report('preferences synchronized individually; private credentials excluded from library data')
 # progress update and no exam rewrite
 sid=ev(a,'id=>mySessions(id)[0].id',eid);before=counts['exam'];ev(a,'id=>{resumeExam(id);next();answer(1);renderLibrary()}',eid);assert 'All checked' in sync(a),status(a);assert 'All checked' in sync(c),status(c);assert ev(c,'s=>mySessions().find(x=>x.id===s).responses.length',sid)==3 and counts['exam']==before;report('personal checkpoint updates independently without writing exam content')
 # concurrent edits: same session different local progress, CAS / fork
 ev(a,'id=>{resumeExam(id);next();answer(0);renderLibrary()}',eid);ev(c,'id=>{resumeExam(id);next();answer(1);renderLibrary()}',eid);assert 'All checked' in sync(a),status(a);assert 'issue' in sync(c),status(c);assert ev(c,'cloudConflicts.some(c=>c.kind==="session")');local=ev(c,'id=>copy(mySessions().find(s=>s.id===id))',sid);ev(c,'async()=>await resolveCloudConflict(cloudConflicts.find(x=>x.kind==="session"),"fork")');assert ev(c,'mySessions().length')==5;assert ev(c,'s=>mySessions().some(x=>x.id!==s.id&&x.responses.length===s.responses.length&&x.responses.at(-1).selected===s.responses.at(-1).selected)',local);assert 'All checked' in sync(c),status(c);assert len(sessions[auid])==5;report('concurrent offline edits detected; keep both creates a separate recoverable session');assert rankings[eid][auid]['reviewed']<=500
 # active session remote pull is deferred
 ev(a,'id=>{resumeExam(id);next();answer(1);renderLibrary()}',eid);assert 'All checked' in sync(a),status(a);ev(c,'x=>resumeExam(x[0],x[1])',[eid,sid]);assert 'issue' in sync(c),status(c);assert ev(c,'state.id')==sid;ev(c,'renderLibrary()');assert 'All checked' in sync(c),status(c);report('active session not replaced in memory by remote pull; safe navigation then resumes latest')
 # owner-only rename + archive with history preserved
 ev(f,'id=>{renderOverview(id);$("renameTitle").value="Unauthorized";renameExam()}',eid);assert ev(f,'id=>examBy(id).title',eid)!='Unauthorized';ev(a,'id=>{renderOverview(id);$("renameTitle").value="Renamed by owner";renameExam();renderLibrary()}',eid);assert 'All checked' in sync(a),status(a);assert 'All checked' in sync(f),status(f);assert ev(f,'id=>examBy(id).title',eid)=='Renamed by owner';ev(a,'id=>{renderOverview(id);deleteExam()}',eid);assert 'All checked' in sync(a),status(a);assert 'All checked' in sync(f),status(f);assert ev(f,'id=>examBy(id).archived',eid) and ev(f,'mySessions().length')==1;ev(f,'renderLibrary()');assert ev(f,'$("examList").children.length')==3;report('owner rename and archive synchronize; existing review history remains intact')
 # deletion sync; choose a session not active
 todelete=ev(c,'mySessions()[0].id');ev(c,'id=>{renderHistory();removeSession(id)}',todelete);assert 'All checked' in sync(c),status(c);assert sessions[auid][todelete]['deleted'];assert 'All checked' in sync(a),status(a);assert not ev(a,'id=>mySessions().some(x=>x.id===id)',todelete);report('explicit session deletion propagates as a tombstone without deleting other user sessions')
 # no internet local testing and post reconnect
 ev(f,"Object.defineProperty(navigator,'onLine',{configurable:true,value:false})");e2=ev(f,'library.exams.find(e=>!e.archived).id');ev(f,'id=>{openConfig(id);$("start").click();answer(1);renderLibrary()}',e2);assert 'Offline' in sync(f);assert ev(f,'mySessions().length')==2;ev(f,"Object.defineProperty(navigator,'onLine',{configurable:true,value:true})");assert 'All checked' in sync(f),status(f);assert len(sessions[fuid])==2;report('offline review writes locally, later sync uploads pending session')
 # check ranking deletions for an exam with no remaining sessions, and stable CAS writes
 target=ev(f,'mySessions().find(s=>!examBy(s.examId).archived).id');target_exam=ev(f,'id=>mySessions().find(s=>s.id===id).examId',target)
 assert fuid in rankings[target_exam];ev(f,'id=>{renderHistory();removeSession(id)}',target);assert 'All checked' in sync(f);assert fuid not in rankings[target_exam];report('deleting last session removes its published ranking')
 # explicit CAS conflict cannot overwrite a newer summary
 old=copy.deepcopy(rankings[eid][auid]);assert old
 try:rpc('writeRanking',[{'uid':auid},eid,{k:v for k,v in old.items() if k!='rev'},old['rev']-1]);raise AssertionError('CAS accepted stale revision')
 except ValueError:pass
 report('ranking revision conflict rejected by simulated transaction')
 # no credentials in backup and correct UI dialog sizing
 for p in [a,f,c]:
  ev(p,'()=>{$("cloudBtn").click()}');assert ev(p,'document.documentElement.scrollWidth<=innerWidth+1');ev(p,'$("cloudClose").click()')
 # Actual timer-driven enrollment: no manual sync, no invitation UI, shared data visible.
 d=page(auto=True);assert ev(d,'!document.getElementById("cloudInvite")');assert ev(d,'cloudConfigured()');prof(d,'Auto friend');d.wait_for_function('()=>!cloudBusy&&cloudLink()?.enrolled&&$("cloudStatus").textContent.startsWith("All checked")',timeout=10000);assert ev(d,'library.exams.length')==4;assert ev(d,'mySessions().length')==0;report('automatic initial enrollment via actual timer; no invite or connection dialog')
 # Simulate an existing v1.6 link on reload, including stored credential and cloud UID.
 store=ev(a,'Object.fromEntries([libraryKey,activeProfileKey,cloudKey].map(k=>[k,localStorage.getItem(k)]))');account_count=len(accounts);e=page(auto=True,store=store);e.wait_for_function('()=>!cloudBusy&&$("cloudStatus").textContent.startsWith("All checked")',timeout=10000);assert ev(e,'cloudLink().uid')==auid and ev(e,'cloudLink().code')==acode;assert len(accounts)==account_count;report('existing v1.6 identity, recovery code, membership and sessions retained on automatic reload')
 # Authentication failure during first signup must retain a single pending code and local data.
 g=page(auto=True);ev(g,"()=>{window.originalAuthenticate=cloudAPI.authenticate;cloudAPI.authenticate=async()=>{const e=Error('config');e.code='auth/configuration-not-found';throw e}}");prof(g,'Retry test');g.wait_for_function('()=>!cloudBusy&&$("cloudStatus").textContent.includes("not initialized")',timeout=10000);pending=ev(g,'cloudLink().code');assert ev(g,'cloudLink().pending&&!cloudLink().uid&&!cloudLink().enrolled');ev(g,'()=>{cloudAPI.authenticate=window.originalAuthenticate;$("cloudSyncNow").click()}');g.wait_for_function('()=>!cloudBusy&&cloudLink()?.enrolled&&$("cloudStatus").textContent.startsWith("All checked")',timeout=10000);assert ev(g,'cloudLink().code')==pending;report('authentication configuration failure preserves pending recovery code; retry completes without new profile')
 # Welcome recovery does not create a second account.
 h=page(auto=True);account_count=len(accounts);ev(h,'$("recoverWelcome").click()');assert ev(h,'$("cloudDialog").open');recover(h,acode);h.wait_for_function('()=>!cloudBusy&&$("cloudStatus").textContent.startsWith("All checked")',timeout=10000);assert ev(h,'cloudLink().uid')==auid and len(accounts)==account_count;report('recover existing account from welcome before creating nickname')
 # No recovery code: a new device joins by case/space normalized nickname.
 n=page();prof(n,'  vIaNcA  ');connect(n);assert ev(n,'cloudTarget()')==auid and ev(n,'cloudLink().uid')!=auid
 assert ev(n,'mySessions().map(s=>s.id).sort()')==ev(a,'mySessions().map(s=>s.id).sort()') and ev(n,'appearance.theme')=='dark'
 assert ev(n,'profileBy().name')=='Vianca';assert len([r for r in rankings[eid] if r==auid])==1
 report('new device enters Vianca without recovery code; sessions, scores and appearance use the original cloud namespace')
 # Separate offline session on nickname-linked device merges, no duplicate leaderboard identity.
 another=ev(n,'library.exams.find(x=>!x.archived).id');ev(n,'id=>{openConfig(id);$("start").click();answer(1);renderLibrary()}',another);connect(n);connect(a)
 assert ev(a,'mySessions().map(s=>s.id).sort()')==ev(n,'mySessions().map(s=>s.id).sort()');assert ev(n,'cloudLink().uid') not in rankings.get(another,{})
 report('same nickname new session merges across devices and does not create a second leaderboard entry')
 # Old profile before alias registration, using original stored UID and data.
 legacy=page();prof(legacy,'Old nickname');connect(legacy);lu=ev(legacy,'cloudLink().uid');key=ev(legacy,'cloudLink().nicknameKey');legacy_store=ev(legacy,'Object.fromEntries([libraryKey,activeProfileKey,cloudKey].map(k=>[k,localStorage.getItem(k)]))');raw=json.loads(legacy_store['reviewer-cloud-v1']);ll=next(iter(raw['links'].values()));ll.pop('nicknameUid');ll.pop('nicknameKey');legacy_store['reviewer-cloud-v1']=json.dumps(raw);nicknames.pop(key);bindings.pop(lu);old_remote=copy.deepcopy(profiles[lu]);legacy2=page(store=legacy_store);connect(legacy2);assert ev(legacy2,'cloudTarget()')==lu and profiles[lu]==old_remote
 report('legacy profile registers original UID without rewriting existing online record')
 # Two previously populated legacy cloud identities must merge both remote-only and local saves.
 old_exam=ev(legacy2,'library.exams.find(e=>!e.archived).id');ev(legacy2,'id=>{openConfig(id);$("start").click();answer(0);renderLibrary()}',old_exam);connect(legacy2);original_session=ev(legacy2,'mySessions()[0]');original_id=original_session['id'];target_before=len(sessions[lu]);
 other_store=copy.deepcopy(legacy_store);raw=json.loads(other_store['reviewer-cloud-v1']);ll=next(iter(raw['links'].values()));ll['code']='RV1-'+'a'*32+'-'+'b'*64;ll['uid']='legacy-duplicate';actor=ll['uid'];accounts[ll['code']]=actor;members.add(actor);profiles[actor]=copy.deepcopy(old_remote);other_store['reviewer-cloud-v1']=json.dumps(raw)
 def session_record(data):return {'rev':1,'payload':json.dumps({k:v for k,v in data.items() if k!='profileId'},sort_keys=True,separators=(',',':')),'deleted':False}
 different=copy.deepcopy(original_session);different['name']='Different saved attempt';remote_only=copy.deepcopy(original_session);remote_only['id']='legacy-remote-only';remote_only['name']='Remote only';deleted=copy.deepcopy(original_session);deleted['id']='old-deleted';sessions[actor]={original_id:session_record(different),'legacy-remote-only':session_record(remote_only),'old-deleted':{'rev':2,'payload':'{"id":"old-deleted"}','deleted':True}}
 rankings.setdefault(old_exam,{})[actor]=copy.deepcopy(rankings[old_exam][lu]);exams[old_exam]['header']['owner']=actor;dup=page(store=other_store);ev(dup,'id=>{openConfig(id);$("start").click();answer(1);renderLibrary()}',old_exam);local_id=ev(dup,'mySessions()[0].id');connect(dup);assert ev(dup,'cloudTarget()')==lu;assert len(sessions[lu])==target_before+3;assert ev(dup,'mySessions().length')==target_before+3;assert original_id in sessions[lu] and local_id in sessions[lu] and 'legacy-remote-only' in sessions[lu];assert any(i.startswith('merge_') and json.loads(r['payload'])['name']=='Different saved attempt' for i,r in sessions[lu].items());assert 'old-deleted' not in sessions[lu];assert actor not in rankings[old_exam];assert exams[old_exam]['header']['owner']==lu;assert merges[actor]['uid']==lu;assert profiles[actor]==old_remote and len(sessions[actor])==3;report('same-nickname legacy remote and local sessions merged; divergent ID forked, deleted session excluded, old ranking removed, source retained')
 connect(legacy2);assert ev(legacy2,'mySessions().length')==target_before+3;before=counts.copy();connect(dup);assert counts==before;report('canonical nickname receives all merged data; repeated sync does not duplicate sessions')
 # Stale original device after merge must not resurrect deleted merged sessions.
 ev(legacy2,'()=>{renderHistory();removeSession("legacy-remote-only")}');connect(legacy2);assert sessions[lu]['legacy-remote-only']['deleted'];stale=page(store=other_store);connect(stale);assert not ev(stale,'mySessions().some(s=>s.id==="legacy-remote-only")');assert sessions[lu]['legacy-remote-only']['deleted'];report('completed merge marker prevents stale legacy cloud data from resurrecting a deleted canonical session')
 assert not errors,errors;assert hashlib.sha256((P/'Offline_Exam_Reviewer_v1.4.html').read_bytes()).hexdigest()==digest;report('mobile cloud dialog, no uncaught errors, v1.4 original unchanged');b.close()
 print('Mock server write counts:',counts,flush=True)
