from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent; src=(R/'public/index.html').read_text(); W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
 p=b.new_page(viewport={'width':390,'height':844},has_touch=True);p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();window.testStore=m;window.testWrites=0;Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>{testWrites++;m.set(k,String(v))},removeItem:k=>m.delete(k)}});window.confirm=()=>true;}''');p.set_content(src)
 ev=p.evaluate
 ev('''()=>{$('profileName').value='Vianca';createProfile();openImport();$('title').value='Fishing test';$('source').value=JSON.stringify({questions:[['Object storage?','Amazon S3','Amazon EC2','Amazon RDS','Amazon VPC'],['Availability?','Availability','Integrity','Confidentiality','Authentication'],['Which command has this meaning?','A substantially longer answer for testing the fish choice container on a small smartphone','A short choice','Another answer','A different choice']].map(([question,...choices])=>({question,choices,correctIndex:0}))});$('start').click();renderLibrary();reviewerArcade.open()}''')
 assert not errors,errors
 eid=ev('library.exams[0].id');pid=ev('activeProfileId');original=ev('localStorage.getItem(libraryKey)')
 assert ev('id=>reviewerArcade.start("fish",id,60,3)',eid)
 fish=p.locator('.fish-swimmer30').first;p.locator(".fish-pond30").evaluate("e=>e.scrollIntoView({block:'center'})")
 a=fish.evaluate('e=>getComputedStyle(e).transform');p.wait_for_timeout(550);c=fish.evaluate('e=>getComputedStyle(e).transform');assert a!=c,(a,c)
 assert ev('Array.from(document.querySelectorAll(".fish-lane30")).every(l=>{const a=l.getBoundingClientRect(),b=l.firstChild.getBoundingClientRect();return b.left>=a.left-1&&b.right<=a.right+1&&b.top>=a.top-1&&b.bottom<=a.bottom+1})')
 p.screenshot(path=str(W/'fishing-swimming.png'),full_page=True)
 ev('''()=>{const a=reviewerArcade,q=a.run.questions[0];document.querySelectorAll('.fish-choice314')[q.order.indexOf(q.correct)].click()}''');p.wait_for_timeout(130)
 assert p.locator('.fish-line30').count()==1 and p.locator('.fish-landed30').count()==1
 y1=p.locator('.fish-landed30').bounding_box()['y'];p.wait_for_timeout(350);y2=p.locator('.fish-landed30').bounding_box()['y'];assert y2<y1-2,(y1,y2)
 p.screenshot(path=str(W/'fishing-reeling.png'),full_page=True)
 assert ev('reviewerArcade.run.feedback.ok&&reviewerArcade.run.score===1');p.wait_for_timeout(700);assert p.locator('.fish-landed30').count()==0;assert ev('reviewerArcade.run.score===1')
 ev('reviewerArcade.next()');p.emulate_media(reduced_motion='reduce');assert ev('getComputedStyle(document.querySelector(".fish-swimmer30")).animationName')=='none';ev('document.querySelector(".fish-choice314").click()');p.wait_for_timeout(80);assert p.locator('.fish-landed30').count()==0;assert ev('!!reviewerArcade.run.feedback');p.emulate_media(reduced_motion='no-preference');print('PASS swimming fish remain within lanes; actual reel moves upward; exactly one score; reduced motion fallback',flush=True)
 ev('renderLibrary()');
 for w in [320,390,768,1440]:
  p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(40);r=ev('''()=>{const d=$('retroSyncDot'),r=d.getBoundingClientRect();return {visible:r.width>0,last:d.parentElement.lastElementChild===d,inside:r.right<=innerWidth+1,overflow:document.documentElement.scrollWidth<=innerWidth+1, right:r.right, avatar:$('navFace').getBoundingClientRect().right}}''');assert r['visible'] and r['last'] and r['inside'] and r['overflow'] and r['right']>=r['avatar'],(w,r)
 print('PASS sync indicator rightmost and no header overflow at four widths',flush=True)
 # recovery includes full library and all per-profile records; excludes auth storage; inspection is non-mutating.
 ev('''()=>{const e=library.exams[0],q=e.questions[0];studyFavorite24(e.id,q.id,true);plannerChange25(uid(),{kind:'task',title:'Review',date:arcadeDay22()});reviewerStudy24.open();reviewerStudy24.start('flash',reviewerStudy24.rows().slice(0,2));}''')
 snapshot=ev('buildRecovery30()');assert snapshot['library']['exams'][0]['id']==eid;assert snapshot['profiles'][pid]['study']['items'];assert snapshot['profiles'][pid]['planner']['items'];assert snapshot['profiles'][pid]['arcadeCheckpoint'];assert snapshot['profiles'][pid]['practice'];assert 'reviewer-cloud-v1' not in json.dumps(snapshot);assert ev('d=>inspectRecovery30(d).profiles[activeProfileId].nickname',snapshot)=='Vianca';assert ev('localStorage.getItem(libraryKey)')==original
 assert ev('''d=>{d.profiles[activeProfileId].nickname='Bad';try{inspectRecovery30(d);return false}catch{return true}}''',snapshot)
 print('PASS unified recovery bundle includes practice, Arcade checkpoint, planner, favorites and library; rejects nickname mismatch without mutation',flush=True)
 # Confirm unchanged data avoids writes.
 assert ev('''()=>{const d=studyRead24();studyWrite24(activeProfileId,d);let n=testWrites;studyWrite24(activeProfileId,d);return n===testWrites}''')
 assert ev('''()=>{const d=plannerRead25();plannerWrite25(activeProfileId,d);let n=testWrites;plannerWrite25(activeProfileId,d);return n===testWrites}''')
 assert ev('''()=>{const d=arcadeRead22();arcadeWrite22(activeProfileId,d);let n=testWrites;arcadeWrite22(activeProfileId,d);return n===testWrites}''')
 print('PASS byte-identical merged records avoid repeated storage writes',flush=True)
 # Benchmark synthetic lookup workload without persisting any synthetic data.
 res=ev('''()=>{const before=library;try{const n=500,m=10000,exams=Array.from({length:n},(_,i)=>({id:'bench-'+i})),sessions=Array.from({length:m},(_,i)=>({id:'s'+i,examId:exams[i%n].id,profileId:activeProfileId,updatedAt:new Date(1700000000000+i*1000).toISOString()}));library={...library,exams,sessions};let t=performance.now(),sum1=0;for(const e of exams){sum1+=library.sessions.filter(s=>s.profileId===activeProfileId&&s.examId===e.id).sort((a,b)=>b.updatedAt.localeCompare(a.updatedAt)).length;}let baseline=performance.now()-t;t=performance.now();let sum2=0;for(const e of exams){sum2+=mySessions(e.id).length;}let indexed=performance.now()-t;return {baseline,indexed,sum1,sum2,lookup:examBy('bench-399').id};}finally{library=before;}}''');assert res['sum1']==res['sum2']==10000 and res['lookup']=='bench-399';print('PASS synthetic indexed lookup benchmark',res,flush=True)
 # Kaomoji changes on every wrong guess and survives reload checkpoint; right letters don't cost a stage.
 ev('reviewerArcade.open()');assert ev('id=>reviewerArcade.start("hangman",id,60,2,{replace:true})',eid)
 initial=p.locator('.hang-face30').inner_text();seen=[initial]
 for j in range(1,7):
  ev("""()=>{const a=reviewerArcade,q=a.run.questions[a.run.at];const k=[...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'].find(k=>!q.opts[q.correct].toUpperCase().includes(k)&&!a.run.hangGuesses.includes(k));a.guessLetter(k)}""")
  seen.append(p.locator('.hang-face30').inner_text());assert p.locator('.hang-face30').get_attribute('data-stage')==str(j)
  if j==3:p.screenshot(path=str(W/'word-guess-distressed.png'),full_page=True)
 assert len(set(seen))==7 and ev('reviewerArcade.run.feedback.ok===false')
 ev('reviewerArcade.next()');assert p.locator('.hang-face30').inner_text()==initial
 ev('reviewerArcade.guessFull("WRONG ANSWER")');assert p.locator('.hang-face30').get_attribute('data-stage')=='1'
 ev("""()=>{const a=reviewerArcade,q=a.run.questions[a.run.at];a.guessFull(q.opts[q.correct])}""");assert p.locator('.hang-face30').inner_text()=='(≧▽≦)'
 print('PASS seven unique kaomoji stages, wrong full guess, happy correct answer and new-question reset',flush=True)
 assert not errors,errors;b.close()
