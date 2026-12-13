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
 a=page();prof(a,'Vianca');ev(a,r"""()=>{openImport();$('title').value='Mastery';$('source').value=Array.from({length:6},(_,i)=>`${i+1}. Question ${i+1}?\nA. True\nB. False\nANSWER: A. True`).join('\n\n');$('choiceOrder').value='original';$('size').value='custom';$('custom').value='2';$('start').click();answer(1);next();answer(0);$('unsure').click();next();$('nextBatch').click();answer(0);next();answer(1);next();$('retry').click();answer(0);next()}""");eid=ev(a,'state.examId');sid=ev(a,'state.id');original_order=ev(a,'state.roundIds');assert sorted(original_order)==[0,1,3];ev(a,'renderLibrary()');connect(a);report('cross-batch retry and checkpoint uploaded using existing cloud schema')
 n=page();prof(n,'  VIANCA  ');connect(n);ev(n,'([e,s])=>resumeExam(e,s)',[eid,sid]);assert ev(n,'state.roundIds')==original_order;assert ev(n,'state.at')==1;assert ev(n,'state.responses[0].correct');assert ev(n,'state.carryV1.length')==3;report('same nickname resumes cross-batch remediation on new browser')
 ev(n,'while(state.screen!=="results"){answer(0);next()}');assert ev(n,'pendingWeak(state).length')==0;assert ev(n,'sessionStatistics(state).firstCorrect')==2;assert ev(n,'sessionStatistics(state).firstTotal')==4;assert ev(n,'sessionStatistics(state).mastered.size')==4;ev(n,'renderLibrary()');connect(n);connect(a);ev(a,'([e,s])=>resumeExam(e,s)',[eid,sid]);assert ev(a,'pendingWeak(state).length')==0;assert ev(a,'sessionStatistics(state).mastered.size')==4;assert ev(a,'state.firstAttempts.map(f=>f.correct)')==[1,1];report('mastery and first-pass scores synchronize back without duplicate scoring')
 before=counts.copy();ev(a,'renderLibrary()');connect(a);assert counts==before;report('unchanged progress does not create redundant cloud writes')
 assert not errors,errors;b.close()
