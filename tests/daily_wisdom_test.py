from pathlib import Path
from playwright.sync_api import sync_playwright
from datetime import datetime, timezone, timedelta
R=Path(__file__).resolve().parent.parent; W=R.parent; src=(R/'public/index.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); p=b.new_page(viewport={'width':390,'height':844}); errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true;window.nowTest=Date.parse('2026-12-14T00:00:00+08:00');Date.now=()=>window.nowTest}''');p.set_content(src)
 ev=p.evaluate
 ev('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('title').value='Information Security';$('saveExam').click();renderLibrary();$('dismissReceipt').click();const today=arcadeDay22();reviewerSchedule23.rows.push({id:uid(),owner:uid(),date:today,title:'Information Security',kind:'exam',examId:library.exams[0].id,time:'09:00',rev:1});reviewerPlanner25.draw()}''')
 p.locator('#dashboardWisdom').wait_for(state='visible')
 assert ev('''()=>{const x=$('dashboardWisdom');return x.previousElementSibling.id==='dashGreeting'&&x.nextElementSibling.classList.contains('ui-hero-stats')&&$('upcoming30').previousElementSibling.classList.contains('ui-hero')}''')
 assert 'Attributed to Rumi' in p.locator('#wisdomAuthor').inner_text();assert 'Raise your words' in p.locator('#wisdomText').inner_text()
 baseline=ev('localStorage.getItem(libraryKey)')
 def day(n,ms=0):
  ev('''([n,ms])=>{window.nowTest=Date.parse('2026-12-14T00:00:00+08:00')+n*86400000+ms;window.dispatchEvent(new Event('pageshow'))}''',[n,ms]);return p.locator('#wisdomText').inner_text()
 first=day(0);assert day(0,86399999)==first;assert day(1)!=first;assert day(20)==first;assert day(-1)!=first
 seen=set(day(i) for i in range(20));assert len(seen)==20
 assert ev('localStorage.getItem(libraryKey)')==baseline
 print('PASS greeting placement, 20 unique quotes, same-day stability, Philippine midnight boundary, cycle, no academic writes',flush=True)
 themes=['cream','white','dark','rose','lavender','ocean','sepia','midnight','amoled','graphite','navy','espresso','burgundy','deepteal']; count=0
 for w in [320,390]:
  p.set_viewport_size({'width':w,'height':844})
  for n in range(20):
   day(n)
   assert ev("""()=>{const q=$('dashboardWisdom');return parseFloat(getComputedStyle(q).fontSize)>=17&&q.scrollWidth<=q.clientWidth+1&&$('upcoming30').getBoundingClientRect().top>=q.getBoundingClientRect().bottom&&document.documentElement.scrollWidth<=innerWidth+1}"""),(w,n)
 print('PASS all 20 quotes at 320 and 390px; larger typography and no overlap',flush=True)
 day(0)
 for w in [320,360,390,768,1440]:
  p.set_viewport_size({'width':w,'height':844})
  for t in themes:
   ev('t=>{appearance={...appearance,theme:t};applyAppearance();renderLibrary()}',t)
   assert ev('''()=>{const q=$('dashboardWisdom'),r=q.getBoundingClientRect(),g=$('dashGreeting').getBoundingClientRect(),s=$('upcoming30').getBoundingClientRect();return r.width>0&&r.height>0&&r.top>=g.bottom&&s.top>=r.bottom&&q.scrollWidth<=q.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth+1}'''),(w,t)
   count+=1
 print(f'PASS {count} dashboard theme/viewport checks with long quote',flush=True)
 ev('appearance={...appearance,theme:"cream"};applyAppearance();renderLibrary();scrollTo(0,0)');p.set_viewport_size({'width':1440,'height':900});p.screenshot(path=str(W/'wisdom-desktop.png'));p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'wisdom-mobile.png'));assert not errors,errors;b.close()
