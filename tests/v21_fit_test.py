from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content((R/'public/index.html').read_text());p.evaluate('''()=>{$('profileName').value='vianca';createProfile();renderLibrary()}''')
 for theme in ['cream','white','dark']:
  p.evaluate('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [320,390,768,1440]:
   p.set_viewport_size({'width':w,'height':900})
   for face in ['(=^･ω･^=)','(⌐⊙_⊙)','(づ ᴗ _ᴗ)づ','(ABCDEFGHIJKLMNOPQRSTUVWXYZ1234)']:
    result=p.evaluate('''async f=>{const a=document.querySelector('#navFace .ui-face');paintAvatar(a,{face:f,color:'blue'});await new Promise(requestAnimationFrame);fitAvatar(a);const t=a.firstElementChild,x=a.getBoundingClientRect(),y=t.getBoundingClientRect();return {face:a.textContent,outer:[x.x,x.y,x.right,x.bottom],inner:[y.x,y.y,y.right,y.bottom],fits:y.left>=x.left+1&&y.right<=x.right-1&&y.top>=x.top+1&&y.bottom<=x.bottom-1,transform:getComputedStyle(t).transform}}''',face)
    assert result['fits'] and result['face']==face,(theme,w,face,result)
 print('PASS 48 fitted avatar cases; actual glyph bounds inside header across 3 themes, 4 widths and 4 faces',flush=True)
 p.evaluate('''()=>{openImport();$('sample').click();$('title').value='Sample';$('size').value='0';$('choiceOrder').value='original';$('start').click();answer(0);next()}''');raw=p.evaluate('localStorage.getItem(libraryKey)');p.click('#v21Previous');assert p.locator('#v21PreviousDialog').is_visible();assert 'Correct answer:' in p.locator('#v21PreviousBody').inner_text();p.locator('#v21PreviousDialog button').click();assert p.evaluate('localStorage.getItem(libraryKey)')==raw
 print('PASS Previous question preview does not change review checkpoint',flush=True)
 assert not errors,errors;b.close()
