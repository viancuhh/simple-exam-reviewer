from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent;src=(R/'public/index.html').read_text();W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();window.testStore=m;Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 ev('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('choiceOrder').value='original';$('start').click();renderLibrary();}''');assert not errors,errors
 eid=ev('library.exams[0].id');pid=ev('activeProfileId');before=ev('localStorage.getItem(libraryKey)');assert ev('plannerDays25("2027-01-01","2026-12-31")')==1;assert ev('plannerDays25("2026-12-30","2026-12-31")')==-1;assert ev('plannerDate25("2026-02-30")')==False
 panel=p.locator('#planner25');panel.get_by_role('button',name='+ Task',exact=True).click();d=p.locator('.planner-dialog25');d.get_by_label('Title').fill('Review 20 questions');d.get_by_label('Linked Exam Set').select_option(eid);d.get_by_role('button',name='Save',exact=True).click();assert panel.get_by_label('Complete Review 20 questions').count()==1;panel.get_by_label('Complete Review 20 questions').check();assert '1/1 done' in panel.inner_text();assert ev('localStorage.getItem(libraryKey)')==before
 print('PASS dated linked task, completion, date arithmetic, academic library unchanged',flush=True)
 panel.get_by_role('button',name='+ Goal',exact=True).click();d=p.locator('.planner-dialog25');d.get_by_label('Title').fill('Master the sample');d.get_by_label('Linked Exam Set').select_option(eid);d.get_by_label('Target mastery (%)').fill('80');d.get_by_role('button',name='Save',exact=True).click();assert '0% / 80% target' in panel.inner_text();assert ev('localStorage.getItem(libraryKey)')==before
 ev('''()=>{const d=plannerRead25();const id=Object.keys(d.items).find(k=>d.items[k].kind==='task');const stale=copy(d);plannerChange25(id,{deleted:true});const m=plannerMerge25(plannerRead25(),stale);if(!m.items[id].deleted)throw Error('resurrection');plannerWrite25(activeProfileId,m);reviewerPlanner25.draw();}''');assert not panel.get_by_label('Complete Review 20 questions').count()
 print('PASS mastery target and stale deletion protection',flush=True)
 ev('''()=>{plannerChange25(uid(),{title:'Read chapter 3',date:arcadeDay22()});reviewerPlanner25.draw();}''');
 for width in [320,390,768,1440]:
  p.set_viewport_size({'width':width,'height':900})
  for theme in ['cream','white','dark','rose','lavender','ocean','sepia','midnight','amoled','graphite','navy','espresso','burgundy','deepteal']:
   ev('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme);assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(width,theme)
 print('PASS 56 planner page theme/width checks',flush=True)
 ev('appearance={...appearance,theme:"cream"};applyAppearance()');panel.screenshot(path=str(W/'planner-desktop.png'));p.set_viewport_size({'width':390,'height':844});panel.screenshot(path=str(W/'planner-mobile.png'))
 assert not errors,errors;b.close()
