from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent; src=(R/'public/index.html').read_text(); W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();window.testStore=m;Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 ev('''()=>{$('profileName').value='vianca';createProfile();openImport();$('sample').click();$('choiceOrder').value='original';$('start').click();}'''); assert not errors,errors
 eid=ev('state.examId');pid=ev('activeProfileId');ev('$('+'"studyHeart24"'+').click()');assert ev('Object.values(studyRead24().items)[0].favorite.value');ev('answer(1);next();answer(0);next();answer(2);next();renderLibrary();$("dismissReceipt").click()');before=ev('localStorage.getItem(libraryKey)');ev('reviewerStudy24.open()');assert p.locator('#studyList24 article').count()==3;assert ev('reviewerStudy24.rows().filter(r=>r.weak).length')==1
 print('PASS academic heart, mistake derivation, study library',flush=True)
 p.get_by_label('Find questions or answers').fill('shadow');assert p.locator('#studyList24 article').count()==1;p.get_by_label('Find questions or answers').fill('');p.get_by_label('Question filter').select_option('favorites');assert p.locator('#studyList24 article').count()==1;p.get_by_label('Question filter').select_option('all');p.locator('#studyList24 input[type=checkbox]').first.check();p.get_by_label('Question filter').select_option('selected');assert p.locator('#studyList24 article').count()==1
 print('PASS global search, favorites and manual selection filters',flush=True)
 p.get_by_role('button',name='Practice MCQs →',exact=True).click();assert ev('reviewerStudy24.run.cards.length')==1;p.locator('#studyTools24 .choice').nth(1).click();assert p.locator('#studyTools24 .choice.correct').count()==1;p.get_by_role('button',name='← Back',exact=True).click();p.get_by_role('button',name='Resume practice',exact=True).click();assert ev('reviewerStudy24.run.selected')==1;p.get_by_role('button',name='Next →',exact=True).click();assert ev('reviewerStudy24.run.at')==1;p.get_by_role('button',name='Study tools',exact=True).click();assert ev('localStorage.getItem(libraryKey)')==before
 print('PASS filtered MCQ practice, answer lock, local resume, academic bytes unchanged',flush=True)
 p.get_by_label('Question filter').select_option('all');p.get_by_label('Practice question count').fill('2');p.get_by_role('button',name='Flashcards ↻',exact=True).click();assert p.get_by_role('button',name='Again · 10 min',exact=True).is_disabled();p.get_by_role('button',name='Reveal answer',exact=True).click();p.get_by_role('button',name='Good · 1d',exact=True).click();p.get_by_role('button',name='Reveal answer',exact=True).click();p.get_by_role('button',name='Again · 10 min',exact=True).click();assert ev('reviewerStudy24.run.at')==2;assert ev('Object.values(studyRead24().items).filter(r=>r.schedule).length')==2;assert ev('localStorage.getItem(libraryKey)')==before
 print('PASS flashcard flip, grading, scheduling, no academic mutation',flush=True)
 p.get_by_role('button',name='Study tools',exact=True).click();p.get_by_label('Question filter').select_option('all');
 for width in [320,390,768,1440]:
  p.set_viewport_size({'width':width,'height':900})
  for theme in ['cream','white','dark','rose','lavender','ocean','sepia','midnight','amoled','graphite','navy','espresso','burgundy','deepteal']:
   ev('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme);assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(width,theme)
 print('PASS 56 study page theme/width checks',flush=True)
 ev('appearance={...appearance,theme:"cream"};applyAppearance()');p.screenshot(path=str(W/'study-desktop.png'));p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'study-mobile.png'));p.get_by_role('button',name='Flashcards ↻',exact=True).click();p.get_by_role('button',name='Reveal answer',exact=True).click();p.screenshot(path=str(W/'flashcards-mobile.png'))
 assert not errors,errors;b.close()
