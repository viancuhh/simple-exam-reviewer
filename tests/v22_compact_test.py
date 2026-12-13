from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent;src=(P.parent/'public/index.html').read_text();W=P.parent.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 p.evaluate('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('start').click();answer(0);next();renderLibrary();$('dismissReceipt').click();cloudStatus('All checked changes synchronized');storageStatus('Progress saved on this device.')}''');eid=p.evaluate('library.exams[0].id')
 for w in [320,390,768,1440]:
  p.set_viewport_size({'width':w,'height':900})
  for theme in ['cream','white','dark']:
   p.evaluate('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
   for view in ['renderLibrary()','renderHistory()','renderProfiles()',f'openConfig({eid!r})']:
    p.evaluate(view);p.evaluate('()=>new Promise(requestAnimationFrame)');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,theme,view)
 print('PASS 48 viewport/theme/page checks',flush=True)
 p.evaluate('renderLibrary()');p.evaluate('cloudStatus("All checked changes synchronized");storageStatus("Progress saved on this device.")');assert not p.locator('#cloudStatus').is_visible();assert not p.locator('#storageStatus').is_visible();p.evaluate('cloudStatus("Sync failed",true)');assert p.locator('#cloudStatus').is_visible();p.evaluate('cloudStatus("Offline — using local data.")');p.wait_for_timeout(50);assert p.locator('#cloudStatus').is_visible();p.evaluate('cloudStatus("All checked changes synchronized")');p.wait_for_timeout(50);assert not p.locator('#cloudStatus').is_visible();print('PASS routine status hidden; errors and offline status visible',flush=True)
 for view,name in [('renderLibrary()','home'),('renderHistory()','history'),('renderProfiles()','profile'),(f'openConfig({eid!r})','setup')]:
  p.evaluate('()=>{appearance={...appearance,theme:"cream"};applyAppearance()}');p.evaluate(view)
  if name=='setup':p.evaluate('''()=>{$('size').value='percentage';$('batchPct').value='25';$('size').dispatchEvent(new Event('change'));$('timerKind').value='question';$('timerKind').dispatchEvent(new Event('change'))}''')
  for width in [390,1440]:
   p.set_viewport_size({'width':width,'height':900});p.screenshot(path=str(W/f'compact-{name}-{width}.png'),full_page=True)
 assert not errors,errors;b.close()
