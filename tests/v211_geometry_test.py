from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content((R/'public/index.html').read_text());p.evaluate('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('title').value='Sample reviewer';$('size').value='0';$('choiceOrder').value='original';$('start').click();answer(0);next();renderLibrary();$('dismissReceipt').click();$('avatarOpen').onclick();$('avatarCustom').value='(=^･ω･^=)';$('avatarCustom').dispatchEvent(new Event('input'));$('avatarSave').click()}''')
 eid=p.evaluate('library.exams[0].id');sid=p.evaluate('mySessions()[0].id')
 pages={'library':'renderLibrary()','history':'renderHistory()','statistics':'$("statisticsBtn").click()','profiles':'renderProfiles()','overview':'renderOverview('+repr(eid)+')','setup':'openImport()'}
 count=0
 for theme in ['cream','white','dark']:
  p.evaluate('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [801,1024,1050,1280,1440,1536,1920,2560]:
   p.set_viewport_size({'width':w,'height':900});base=None
   for name,js in pages.items():
    p.evaluate(js);p.evaluate('''()=>{window.scrollTo(0,0);return new Promise(requestAnimationFrame)}''')
    m=p.evaluate('''name=>{const r=e=>{let b=e.getBoundingClientRect();return [b.x,b.right,b.width]};return {nav:r($('appNav')),main:r(document.querySelector('main')),header:r(document.querySelector('header')),panel:r($(name)),overflow:document.documentElement.scrollWidth>innerWidth+1}}''',name)
    assert not m['overflow'],(theme,w,name,m)
    if base is None:base=m
    else:
     for el in ['nav','main','header']:
      assert all(abs(a-c)<1.1 for a,c in zip(m[el],base[el])),(theme,w,name,el,m,base)
    if name!='library':assert abs(m['panel'][0]-m['header'][0])<1.1 and abs(m['panel'][1]-m['header'][1])<1.1,(theme,w,name,m)
    count+=1
    if theme=='cream' and w==1536 and name in ['library','history','statistics','profiles']:p.screenshot(path=str(R.parent/f'fixed-{name}.png'),full_page=True)
 print(f'PASS {count} desktop combinations: identical rail and main frame widths/positions; every page panel aligned with header edges')
 # Explicitly inspect active profile header and profile avatars after navigating without manually calling paintAvatar.
 for w in [320,390,768,1440]:
  p.set_viewport_size({'width':w,'height':900});p.evaluate('''()=>{renderProfiles();$('avatarOpen').click();$('avatarCustom').value='(=^･ω･^=)';$('avatarCustom').dispatchEvent(new Event('input'));$('avatarSave').click()}''');p.evaluate('''()=>new Promise(requestAnimationFrame)''')
  assert p.evaluate('''()=>['#navFace .custom-avatar','#avatarCurrent','#profileList .custom-avatar'].every(sel=>{let e=document.querySelector(sel);if(!e.getClientRects().length)return true;let x=e.getBoundingClientRect(),y=e.firstElementChild.getBoundingClientRect();return e.textContent==='(=^･ω･^=)'&&y.left>=x.left+1&&y.right<=x.right-1&&y.top>=x.top+1&&y.bottom<=x.bottom-1})'''),w
 print('PASS profile avatar saved and correctly fitted across 4 viewport sizes, including real navigation header')
 assert not errors,errors;b.close()
