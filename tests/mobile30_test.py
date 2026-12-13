from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent; W=R.parent; src=(R/'public/index.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 ev('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('title').value='Information Security';$('saveExam').click();renderLibrary();$('dismissReceipt').click();const today=arcadeDay22();const d=n=>new Date(Date.parse(today+'T00:00:00Z')+n*86400000).toISOString().slice(0,10);const id=library.exams[0].id;reviewerSchedule23.rows.push(...[['Information Security',0,'exam',id,'09:00'],['Manuscript submission',1,'deadline','','17:00'],['Network Technology 2',2,'exam','','13:00'],['Game Development',4,'exam','',''],['Other event',0,'other','','']].map(([title,n,kind,examId,time])=>({id:uid(),owner:uid(),date:d(n),title,kind,examId,time,rev:1})));reviewerPlanner25.draw()}''')
 assert ev('''()=>{const x=$('upcoming30');return x.previousElementSibling.classList.contains('ui-hero')&&x.nextElementSibling.classList.contains('ui-dashboard-grid')&&x.querySelectorAll('article').length===3&&x.querySelectorAll('[data-urgent=true]').length===2&&x.textContent.includes('Today')&&x.textContent.includes('Tomorrow')&&!$('planner25').querySelector('.planner-upcoming25')}'''); print('PASS upcoming events placed before exam library; two urgent cards; no duplicated planner content',flush=True)
 p.locator('#upcoming30 details summary').click();ev('reviewerPlanner25.draw()');assert ev('$ ("upcoming30").querySelector("details").open');p.locator('#upcoming30 details summary').click()
 p.locator('#upcoming30').get_by_role('button',name='Open set →').first.click();assert ev('!$("overview").hidden');ev('renderLibrary()');p.locator('#upcoming30').get_by_role('button',name='Calendar →').click();assert ev('document.activeElement.closest("#studyCalendar23")!==null');ev('scrollTo(0,0)');print('PASS additional events, linked exam navigation and calendar shortcut',flush=True)
 themes=['cream','white','dark','rose','lavender','ocean','sepia','midnight','amoled','graphite','navy','espresso','burgundy','deepteal'];count=0
 for w in [320,360,390,768,1440]:
  p.set_viewport_size({'width':w,'height':844})
  for t in themes:
   ev('t=>{appearance={...appearance,theme:t};applyAppearance();renderLibrary()}',t)
   assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(w,t,'overflow')
   assert ev('''()=>{const x=[...$('appNav').querySelectorAll(':scope>button')].filter(e=>!e.hidden).map(e=>e.getBoundingClientRect());return Math.max(...x.map(r=>r.width))-Math.min(...x.map(r=>r.width))<=1.1&&x.every((r,i)=>x.every((q,j)=>i===j||Math.min(r.right,q.right)-Math.max(r.left,q.left)<=.5||Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)<=.5));}'''),(w,t,'nav')
   assert ev('''()=>[...$('upcoming30').querySelectorAll('article')].every(e=>e.scrollWidth<=e.clientWidth+2)'''),(w,t,'card')
   count+=1
 print(f'PASS {count} dashboard theme/width combinations; equal nonoverlapping navigation buttons',flush=True)
 ev('appearance={...appearance,theme:"cream"};applyAppearance();renderLibrary();scrollTo(0,0)');p.set_viewport_size({'width':1440,'height':900});p.screenshot(path=str(W/'home-desktop.png'));p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'home-mobile.png'));assert not errors,errors;b.close()
