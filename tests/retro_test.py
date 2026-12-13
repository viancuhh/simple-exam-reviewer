from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent; OUT=R.parent; src=(R/'public/index.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 p.set_default_timeout(5000)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 def report(s):print('PASS',s,flush=True)
 ev('()=>{$("profileName").value="vianca";createProfile()}')
 for t in ['Information Security','Network Technology 2','Game Development','Emerging Technologies']:
  ev('''t=>{openImport();$('title').value=t;$('source').value=JSON.stringify({questions:Array.from({length:500},(_,i)=>({question:`Which information security element ensures that information remains accessible?`,choices:['Confidentiality','Integrity','Non-repudiation','Availability'],correctIndex:3}))});$('saveExam').click()}''',t)
 ev('renderLibrary()');p.click('#dismissReceipt');eid=ev('library.exams[0].id');ev('''id=>{openConfig(id);$('sessionName').value='Finals practice';$('choiceOrder').value='original';$('start').click();answer(0);next();answer(3);renderLibrary()}''',eid)
 p.fill('#examSearch','Information');p.locator('#examList article .ui-book-icon').click();assert ev('!$("overview").hidden&&selectedId===library.exams[0].id');assert ev('!document.querySelector(".retro-manage").open');p.locator('.retro-manage summary').click();assert p.locator('#renameTitle').is_visible();p.locator('.retro-manage summary').click();report('whole card navigation after live search; exam overview management remains accessible')
 p.click('#settingsBtn');assert p.locator('#settingsDialog').is_visible();p.select_option('#appearanceFont','sans');p.select_option('#appearanceSpacing','relaxed');p.locator('#appearanceSize').fill('23');p.click('#closeSettings');assert ev('appearance.font==="sans"&&appearance.spacing==="relaxed"&&appearance.size===23');p.click('#overviewResume');assert ev('!$("review").hidden&&state.at===1');assert ev('getComputedStyle($("question")).fontSize==="25px"&&getComputedStyle($("choices").firstElementChild).fontSize==="23px"');assert p.locator('#backupMenu summary').is_visible();p.click('#settingsBtn');p.click('#resetAppearance');p.click('#closeSettings');assert ev('appearance.size===16&&appearance.font==="serif"');report('appearance accessible from overview and active review; font, size, spacing and reset retained; session backup available')
 p.click('#focusExit');p.click('#profileBtn');assert p.locator('#cloudBtn').is_visible() and p.locator('#settingsBtn').is_visible() and p.locator('#backupMenu summary').is_visible();p.click('#settingsBtn');p.click('#closeSettings');p.click('#homeBtn');p.fill('#examSearch','');assert not p.locator('#backupMenu summary').is_visible();report('profile utility controls accessible and dashboard remains compact')
 for theme in ['cream','white','dark']:
  ev('t=>{appearance={...defaultAppearance,theme:t};applyAppearance()}',theme)
  for w,h in [(320,568),(390,844),(768,1024),(1440,900)]:
   p.set_viewport_size({'width':w,'height':h});ev('renderLibrary()');assert ev('document.documentElement.scrollWidth<=innerWidth+1');assert ev('getComputedStyle($("examList")).gridTemplateColumns.split(" ").length>=2');
   if w==390:p.screenshot(path=str(OUT/f'retro-dashboard-{theme}-mobile.png'),full_page=True)
   if w==1440 and theme=='cream':p.screenshot(path=str(OUT/'retro-dashboard-desktop.png'),full_page=True)
   ev('id=>renderOverview(id)',eid);assert ev('document.documentElement.scrollWidth<=innerWidth+1');
   if w==390:p.screenshot(path=str(OUT/f'retro-overview-{theme}-mobile.png'),full_page=True)
   ev('id=>resumeExam(id)',eid);assert ev('document.documentElement.scrollWidth<=innerWidth+1');assert ev('[...$("choices").children].every(x=>x.getBoundingClientRect().height>=44&&getComputedStyle(x).borderTopWidth==="1px")');
   if w==390:p.screenshot(path=str(OUT/f'retro-review-{theme}-mobile.png'),full_page=True)
   if w==1440 and theme=='cream':p.screenshot(path=str(OUT/'retro-review-desktop.png'),full_page=True)
 report('3 themes × 4 sizes × dashboard, exam overview and active review; mobile 2-column cards and 44px choice targets')
 assert not errors,errors;report('no uncaught JS errors');b.close()
