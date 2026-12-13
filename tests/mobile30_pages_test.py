from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent; src=(R/'public/index.html').read_text();OUT=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 ev('''()=>{$('profileName').value='vianca';createProfile();openImport();$('title').value='Information Security';$('source').value=JSON.stringify({questions:[{question:'Which security element ensures authorized access when needed?',choices:['Availability','Confidentiality','Integrity'],correctIndex:0},{question:'A firewall can filter network traffic.',choices:['True','False'],correctIndex:0}]});$('size').value='0';$('choiceOrder').value='original';$('start').click();answer(1);next();answer(0);next();renderLibrary();$('dismissReceipt').click()}''')
 eid=ev('library.exams[0].id');sid=ev('mySessions()[0].id')
 pages={'overview':'renderOverview('+repr(eid)+')','history':'renderHistory()','setup':'openImport()','statistics':'$("statisticsBtn").click()','profiles':'renderProfiles()','results':f'resumeExam({eid!r},{sid!r})'}
 # Test read-only screen opening, separately from editing / answer operations.
 count=0
 for theme in ['cream','white','dark','rose','lavender','ocean','sepia','midnight','amoled','graphite','navy','espresso','burgundy','deepteal']:
  ev('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [320,390,768]:
   p.set_viewport_size({'width':w,'height':900})
   for name,js in pages.items():
    ev(js);assert ev(f'!$("{name}").hidden'),(name,theme,w)
    assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(name,theme,w,ev('document.documentElement.scrollWidth'))
    assert ev('''()=>[...document.querySelectorAll('main .panel:not([hidden]) button:not([disabled])')].filter(e=>e.getBoundingClientRect().height>0).every(e=>{const s=getComputedStyle(e);return s.color!==s.backgroundColor})'''),(name,theme,w)
    count+=1
    if theme=='cream' and w in [390,1440]:p.screenshot(path=str(OUT/f'{name}-{w}.png'),full_page=True)
   # Actual review with readable bordered choices. Starting new reviews is a deliberate test mutation.
   ev('id=>{openConfig(id);$("choiceOrder").value="original";$("start").click()}',eid)
   assert ev('!$("review").hidden && [...$("choices").children].every(e=>e.getBoundingClientRect().height>=44&&getComputedStyle(e).borderTopWidth==="1px")')
   assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(theme,w,'review');count+=1
   if theme=='cream' and w in [390,1440]:p.screenshot(path=str(OUT/f'review-{w}.png'),full_page=True)
   ev('$("settingsBtn").click()');assert ev('$("settingsDialog").open && $("settingsDialog").scrollWidth<=$("settingsDialog").clientWidth+1');ev('$("closeSettings").click()')
   ev('id=>{renderOverview(id);$("editQuestions").click()}',eid);assert ev('$("questionEditor").open && $("questionEditor").scrollWidth<=$("questionEditor").clientWidth+1');ev('$("questionEditor").close()')
   ev('$("pdfExport").click()');assert ev('$("pdfDialog").open && $("pdfDialog").scrollWidth<=$("pdfDialog").clientWidth+1');ev('$("pdfClose").click()')
 assert not errors,errors
 print(f'PASS {count} page combinations; 126 appearance/editor/PDF dialog checks; all 14 themes and 3 widths; no JS errors')
 b.close()
