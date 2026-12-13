from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent;src=(R/'public/index.html').read_text();W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 def ok(t):print('PASS '+t,flush=True)
 ev(r'''()=>{$('profileName').value='Vianca';createProfile();openImport();$('title').value='Information Security';$('source').value=Array.from({length:17},(_,i)=>`${i+1}. Question ${i+1}?\nA. Answer ${i+1}\nB. Wrong ${i+1}\nANSWER: A`).join('\n\n');$('start').click();answer(1);next();renderLibrary();$('arcadeBtn').click()}''');eid=ev('library.exams[0].id');base=ev('canonical(library)')
 for mode in ['survival','streak','speed']:
  assert ev('([m,id])=>reviewerArcade.start(m,id,60,7)',[mode,eid]);assert ev('reviewerArcade.run.questions.length')==7;ev('()=>{const a=reviewerArcade;while(!a.run.done){a.answer(0);a.next()}}');assert ev('reviewerArcade.run.correct')==7
 assert not ev('id=>reviewerArcade.start("streak",id,60,18)',eid);ok('custom count applies to survival, streak and speed; invalid count rejected')
 assert ev('id=>reviewerArcade.start("match",id,60,14)',eid)
 for round,size in [(0,6),(1,6),(2,2)]:
  assert ev('reviewerArcade.run.matchRound')==round;assert ev('reviewerArcade.run.matchOrder.length')==size
  ev('()=>{const a=reviewerArcade;for(const id of [...a.run.matchOrder]){a.pickQuestion(id);a.pickAnswer(id)}}')
  if round<2:
   assert ev('reviewerArcade.run.roundReady && !reviewerArcade.run.done');p.get_by_role('button',name='Next round →',exact=True).click()
 assert ev('reviewerArcade.run.done && reviewerArcade.run.matched.length===14');assert ev('canonical(library)')==base;ok('14 matches across 3 rounds, explicit next round, academic data untouched')
 ev('renderLibrary()');p.get_by_role('button',name='Rankings',exact=True).click();ev('''()=>{rankingRows=Array.from({length:12},(_,i)=>({id:'player-'+i,name:'Player '+(i+1),total:17,firstTotal:17,firstCorrect:17-i,reviewed:17,mastered:17-i,streak:17-i,examTotal:17,examCorrect:17-i}));drawRankings()}''');assert ev('$("rankingRows").querySelectorAll(".ranking-row").length')==10;assert ev('$("rankingRows").querySelectorAll(".podium23 .ranking-row").length')==3;assert ev('$("statistics").firstElementChild.textContent.includes("leaderboards")');assert ev('$("statistics").lastElementChild.classList.contains("personal23")');p.screenshot(path=str(W/'rankings-podium-desktop.png'),full_page=True)
 p.get_by_role('button',name='Show more (12)',exact=True).click();assert p.locator('dialog.rank-modal23 .ranking-row').count()==12;p.locator('dialog.rank-modal23').get_by_role('button',name='Close',exact=True).click();ok('top 3 podium + 7 rows, all 12 in modal, personal statistics below')
 p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'rankings-podium-mobile.png'),full_page=True)
 for w in [320,390,768,1024,1440]:
  p.set_viewport_size({'width':w,'height':844})
  for theme in ['cream','white','dark','rose','lavender','ocean','sepia','midnight']:
   ev('t=>{appearance={...appearance,theme:t};applyAppearance();renderHistory()}',theme);assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(w,theme);assert ev('()=>{const a=[...document.querySelectorAll("#appNav>button")].map(b=>b.getBoundingClientRect().width);return Math.max(...a)-Math.min(...a)<=1}'),(w,theme)
   ev('renderLibrary()');assert ev('document.documentElement.scrollWidth<=innerWidth+1'),(w,theme,'home');assert ev('$("studyCalendar23").querySelectorAll(".calendar-grid23 button").length>=28')
 ok('40 navigation/theme combinations and dashboard calendar at five widths')
 ev('renderProfiles();$("settingsBtn").click();$("appearanceTheme").value="lavender";$("appearanceFont").value="mono";$("appearanceAccent").value="teal";changeAppearance()');assert ev('profileBy().appearance.theme==="lavender" && profileBy().appearance.font==="mono" && profileBy().appearance.accent==="teal"');assert ev('profilePayload(profileBy()).appearance.accent==="teal"');assert ev('document.documentElement.dataset.accent')=='teal';p.screenshot(path=str(W/'appearance-expanded.png'),full_page=True);ev('$("settingsDialog").close()');ok('theme, font, accent saved in synchronized profile payload')
 ev('renderLibrary()');p.screenshot(path=str(W/'calendar-desktop.png'),full_page=True);p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'calendar-mobile.png'),full_page=True);assert not errors,errors;b.close()
