from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent;src=(R/'public/index.html').read_text();W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
 p=b.new_page(viewport={'width':390,'height':844},has_touch=True);p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true;}''');p.set_content(src)
 ev=p.evaluate
 ev('''()=>{$('profileName').value='Vianca';createProfile();openImport();$('title').value='Fishing test';$('source').value=JSON.stringify({questions:[['Object storage?','Amazon S3','Amazon EC2','Amazon RDS','Amazon VPC'],['Availability?','Availability','Integrity','Confidentiality','Authentication'],['Which command has this meaning?','A substantially longer answer for testing the fish choice container on a small smartphone','A short choice','Another answer','A different choice']].map(([question,...choices])=>({question,choices,correctIndex:0}))});$('start').click();renderLibrary();reviewerArcade.open()}''')
 eid=ev('library.exams[0].id');baseline=ev('localStorage.getItem(libraryKey)')
 check='''()=>{const tip=document.querySelector('.fish-tip30').getBoundingClientRect(),svg=document.querySelector('.fish-line30'),path=svg.querySelector('.fish-thread30'),f=document.querySelector('.fish-landed30').getBoundingClientRect();const m=svg.getScreenCTM(),a=path.getPointAtLength(0).matrixTransform(m),z=path.getPointAtLength(path.getTotalLength()).matrixTransform(m);return {anchor:Math.hypot(a.x-tip.left-tip.width/2,a.y-tip.top-tip.height/2),end:Math.hypot(z.x-f.left-f.width/2,z.y-f.top-f.height/2),fishY:f.top,overflow:document.documentElement.scrollWidth>innerWidth+1}}'''
 for width in [320,390,768,1440]:
  p.set_viewport_size({'width':width,'height':844});ev('reviewerArcade.open()');assert ev('id=>reviewerArcade.start("fish",id,60,3,{replace:true})',eid)
  p.locator('.fish-pond30').evaluate("e=>e.scrollIntoView({block:'center'})")
  for correct in [True,False]:
   ev('''correct=>{const a=reviewerArcade,q=a.run.questions[a.run.at];document.querySelectorAll('.fish-choice314')[q.order.findIndex(i=>correct?i===q.correct:i!==q.correct)].click()}''',correct)
   p.wait_for_timeout(100);a=ev(check);p.wait_for_timeout(250);c=ev(check)
   assert max(a['anchor'],a['end'],c['anchor'],c['end'])<2,(width,a,c)
   assert c['fishY']<a['fishY']-1 and not c['overflow'],(width,a,c)
   if width==390 and correct:p.screenshot(path=str(W/'fishing-aligned-mobile.png'),full_page=True)
   if width==1440 and correct:p.screenshot(path=str(W/'fishing-aligned-desktop.png'),full_page=True)
   p.wait_for_timeout(780);assert p.locator('.fish-line30').count()==0 and p.locator('.fish-landed30').count()==0
   assert ev('reviewerArcade.run.feedback.ok')==correct
   ev('reviewerArcade.next()')
  print(f'PASS {width}px: correct and incorrect catches attached to tip and fish throughout reel',flush=True)
 p.emulate_media(reduced_motion='reduce');ev('document.querySelector(".fish-choice314").click()');p.wait_for_timeout(100);assert p.locator('.fish-line30').count()==0 and ev('!!reviewerArcade.run.feedback')
 assert ev('localStorage.getItem(libraryKey)')==baseline;assert not errors,errors
 print('PASS reduced motion and academic data unchanged',flush=True);b.close()
