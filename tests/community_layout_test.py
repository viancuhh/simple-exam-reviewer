from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent; src=(R/'public/index.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None): return p.evaluate(s,a) if a is not None else p.evaluate(s)
 ev('()=>{$("profileName").value="vianca";createProfile()}')
 for title in ['Information Security','Network Technology 2','Game Development','Emerging Technologies']:
  ev('''t=>{openImport();$('title').value=t;$('source').value=JSON.stringify({questions:Array.from({length:500},(_,i)=>({question:`Question ${i+1}`,choices:['A choice','B choice'],correctIndex:0}))});$('saveExam').click();}''',title)
 ev('''()=>{renderLibrary();$('dismissReceipt').click();const e=library.exams[0];openConfig(e.id);$('choiceOrder').value='original';$('start').click();answer(0);next();renderLibrary();$('dismissReceipt').click();boardRows=[{id:'note-one',name:'mika',text:'cute ng site!! ♡',createdAt:Date.now(),avatar:{face:'(≧▽≦)',color:'sage'}},{id:'note-two',name:'sam',text:'good luck finals!\\n /\\\\_/\\\\\\n( o.o )\\n > ^ <',createdAt:Date.now(),avatar:{face:'(=^･ω･^=)',color:'sage'}},{id:'note-three',name:'vianca',text:'those who know...',createdAt:Date.now(),avatar:{face:'(¬‿¬)',color:'sage'}}];boardStats={count:2,average:5};boardDraw();}''')
 raw=ev('localStorage.getItem(libraryKey)')
 for theme in ['cream','white','dark']:
  ev('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [320,390,768,1024,1440,1920]:
   p.set_viewport_size({'width':w,'height':900});ev('boardPlace()');assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(theme,w)
   assert ev('''()=>{const r=s=>document.querySelector(s).getBoundingClientRect();return r('.ui-set-area').bottom<=r('.ui-continue-area').top+1&&r('.ui-continue-area').bottom<=r('.ui-rank-area').top+1}'''),(theme,w)
   assert ev('''()=>[...document.querySelectorAll('#newExam,#uiHistoryLink,#uiRankLink,#examList .ui-card-actions button')].every(e=>e.getBoundingClientRect().width>0&&e.textContent.trim()&&getComputedStyle(e).color!==getComputedStyle(e).backgroundColor)''')
   assert ev('''()=>{let r=s=>document.querySelector(s).getBoundingClientRect();return innerWidth<=350||r('#examList article:nth-child(1)').top===r('#examList article:nth-child(2)').top}''')
   if w==1440 and theme=='cream':p.screenshot(path=str(R.parent/'approved-layout-desktop.png'),full_page=True)
   if w==390 and theme=='cream':p.screenshot(path=str(R.parent/'approved-layout-mobile.png'),full_page=True)
  p.set_viewport_size({'width':1440,'height':900});p.click('#boardComposeOpen');assert ev('$("boardComposer").open');p.click('#boardArtOpen');assert ev('$("boardArtDialog").open');p.locator('#boardArtList button').first.click();assert ev('boardText.value.length>0');p.click('#boardComposeClose');assert ev('!$("boardComposer").open')
 assert ev('localStorage.getItem(libraryKey)')==raw;assert not errors,errors
 print('PASS 18 viewport/theme layouts, full-width section order, visible action labels, two-column exam cards, compact board and dialog picker, unchanged library storage; no JS errors.');b.close()
