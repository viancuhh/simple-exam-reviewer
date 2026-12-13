from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent;src=(R/'public/index.html').read_text(); W=R.parent
new=['amoled','graphite','navy','espresso','burgundy','deepteal']
old=['cream','white','dark','rose','lavender','ocean','sepia','midnight']
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 ev('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('start').click();answer(0);next();renderLibrary();$('dismissReceipt').click()}''')
 eid=ev('library.exams[0].id'); ev('renderProfiles();$("settingsBtn").click()')
 assert p.locator('#appearanceTheme option').count()==14
 for theme in old+new:
  ev('t=>{$("appearanceTheme").value=t;changeAppearance()}',theme)
  assert ev('profilePayload(profileBy()).appearance.theme')==theme
  assert ev('document.documentElement.dataset.theme')==theme
  ev('loadProfileAppearance()');assert ev('appearance.theme')==theme
 print('PASS all 14 themes selectable, persist in profile, and survive appearance reload',flush=True)
 for theme in new:
  ev('t=>{$("appearanceTheme").value=t;changeAppearance()}',theme)
  for accent in ['theme','sage','rose','purple','teal','amber']:
   ev('a=>{$("appearanceAccent").value=a;changeAppearance()}',accent)
   assert ev('getComputedStyle(document.documentElement).colorScheme')=='dark'
   assert ev('''()=>{const s=getComputedStyle(document.documentElement);const L=c=>{const v=c.trim().replace('#','');const t=v.length===3?v.split('').map(x=>x+x).join(''):v;return [0,2,4].map(i=>parseInt(t.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0)};const ratio=(a,b)=>{const x=L(s.getPropertyValue('--'+a)),y=L(s.getPropertyValue('--'+b));return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};return [['ink','bg'],['ink','card'],['muted','card'],['ink','soft'],['accent','card'],['accent-ink','accent'],['strip-ink','strip'],['good','good-bg'],['bad','bad-bg']].every(([a,b])=>ratio(a,b)>=4.5)}'''),(theme,accent)
  ev('()=>{$("appearanceAccent").value="theme";changeAppearance()}')
  p.locator('#previewChoices .choice').first.click();assert p.locator('#previewChoices .choice.correct').count()==1;assert p.locator('#previewChoices .choice.wrong').count()==1
  p.screenshot(path=str(W/f'{theme}-preview.png'))
 print('PASS 36 new theme/accent combinations meet 4.5:1 contrast for tested text pairs; correct/wrong preview states retained',flush=True)
 ev('$("settingsDialog").close()')
 for w in [320,390,768,1440]:
  p.set_viewport_size({'width':w,'height':900})
  for theme in new:
   ev('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
   for view in ['renderLibrary()','renderHistory()','renderProfiles()',f'openConfig({eid!r})']:
    ev(view);assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(w,theme,view)
 print('PASS 96 page/theme/width layout checks',flush=True)
 assert not errors,errors;b.close()
