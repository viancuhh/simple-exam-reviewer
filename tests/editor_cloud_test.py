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
 a=page();prof(a,'Vianca');ev(a,r"""()=>{openImport();$('title').value='Security';$('source').value=Array.from({length:500},(_,i)=>`${i+1}. Question ${i+1}?\nA. Alpha\nB. Beta\nC. Gamma\nANSWER: B. Beta`).join('\n\n');$('choiceOrder').value='original';$('start').click();answer(1);next();renderLibrary()}""");connect(a);eid=ev(a,'library.exams[0].id');sid=ev(a,'library.sessions[0].id');old=copy.deepcopy(exams[eid]);
 f=page();prof(f,'Friend');connect(f);ev(f,'id=>{openConfig(id);$("start").click();answer(1);renderLibrary()}',eid);connect(f);fsid=ev(f,'library.sessions[0].id');fuid=ev(f,'cloudTarget()');before=copy.deepcopy(sessions[fuid][fsid]);
 ev(a,'id=>{renderOverview(id);openQuestionEditor(id);editOneQuestion(editDraft.questions[0].id);$("qeQuestion").value="Revised question?";$("qeChoices").children[2].querySelector("input").checked=true;saveOneQuestion();publishQuestionEdition()}',eid);rid=ev(a,'selectedId');assert rid!=eid;assert not exams[eid]['header']['archived'];connect(a);assert exams[eid]['header']['archived'] and exams[eid]['content']==old['content'] and exams[rid]['content']['questions'][0]['correct']==2;report('new immutable cloud edition uploaded; predecessor archived without changing questions')
 connect(f);assert ev(f,'id=>examBy(id).archived',eid);assert ev(f,'id=>examBy(id).questions[0].correct',rid)==2;assert sessions[fuid][fsid]==before;ev(f,'([e,s])=>resumeExam(e,s)',[eid,fsid]);assert ev(f,'state.questions[0].correct===1');report('friend receives revision and resumes old attempt with original content')
 n=page();prof(n,'  VIANCA  ');connect(n);assert ev(n,'id=>revisionInfo(examBy(id)).parent',rid)==eid;assert ev(n,'id=>mySessions().some(s=>s.id===id)',sid);report('same nickname downloads old session and revision metadata')
 ev(f,'id=>{renderOverview(id);openQuestionEditor(id);editOneQuestion(editDraft.questions[0].id);$("qeQuestion").value="Friend copy?";saveOneQuestion();publishQuestionEdition()}',rid);copyid=ev(f,'selectedId');connect(f);assert not exams[rid]['header']['archived'] and not exams[copyid]['header']['archived'];assert exams[copyid]['header']['owner']==fuid;report('non-owner revised copy does not archive existing shared edition')
 ev(a,'id=>{renderOverview(id);openQuestionEditor(id);editOneQuestion(editDraft.questions[0].id);$("qeQuestion").value="Second revision?";saveOneQuestion();publishQuestionEdition()}',rid);rid2=ev(a,'selectedId');ev(a,'()=>{window._originalWrite=cloudAPI.writeExam;cloudAPI.writeExam=async(...args)=>{if(args[1]===selectedId)throw Error("simulated upload failure");return _originalWrite(...args)}}');assert 'Sync stopped' in sync(a);assert not exams[rid]['header']['archived'] and rid2 not in exams;ev(a,'()=>{cloudAPI.writeExam=window._originalWrite}');connect(a);assert exams[rid]['header']['archived'] and rid2 in exams;report('failed replacement upload never archives online predecessor; retry succeeds')
 assert not errors,errors;b.close()
