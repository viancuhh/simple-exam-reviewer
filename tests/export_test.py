from pathlib import Path
from playwright.sync_api import sync_playwright
import json, hashlib, re, fitz
P=Path(__file__).resolve().parent/'fixtures'; W=P.parent/'generated-pdfs'; W.mkdir(exist_ok=True); src=(P.parent.parent/'public/index.html').read_text(); base=P/'Offline_Exam_Reviewer_v1.6.2.html'; digest=hashlib.sha256(base.read_bytes()).hexdigest()
def report(x):print('PASS',x,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']); page=b.new_page(viewport={'width':1440,'height':900}); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)));page.goto('about:blank');page.evaluate('''()=>{const data=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data.has(k)?data.get(k):null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)}});window.confirm=()=>true;}''');page.set_content(src)
 def ev(js,arg=None):return page.evaluate(js,arg) if arg is not None else page.evaluate(js)
 def setopts(d):ev('''d=>{for(const [k,v] of Object.entries(d)){const el=$(k);if(typeof v==='boolean')el.checked=v;else el.value=v;}pdfInvalidate();pdfGenerate();}''',d);assert ev('!!pdfReady'),ev('$("pdfStatus").textContent')
 def layout():
  return ev('''()=>{const d=$('pdfFrame').contentDocument;return {pages:d.querySelectorAll('.paper-page').length,over:[...d.querySelectorAll('.paper-col')].flatMap(col=>[...col.children].filter(el=>el.getBoundingClientRect().bottom>col.getBoundingClientRect().bottom+0.2).map(el=>el.textContent.slice(0,70))),num:[...d.querySelectorAll('.paper-footer')].map(e=>e.textContent),plan:pdfReady.plan.map(q=>[q.original,q.answer,q.choices[q.answer]]),borders:[...d.querySelectorAll('.paper-q,.paper-q p')].every(e=>d.defaultView.getComputedStyle(e).borderTopWidth==='0px'),markup:'<!doctype html>'+d.documentElement.outerHTML};}''')
 def print_pdf(name):
  l=layout(); assert not l['over'],l['over']; p=b.new_page();p.set_content(l['markup']);p.pdf(path=str(W/name),prefer_css_page_size=True,print_background=False,display_header_footer=False);p.close();d=fitz.open(W/name);assert len(d)==l['pages'],(len(d),l['pages']);
  for i,x in enumerate(d):
   assert abs(x.rect.width-595.28)<2 and abs(x.rect.height-841.89)<2,(x.rect,i)
   assert x.get_text().strip(),('blank',i)
   if l['num']: assert f'Page {i+1} of {len(d)}' in x.get_text(),(i,x.get_text()[-100:])
   for block in x.get_text('blocks'):
    assert block[0]>=0 and block[1]>=0 and block[2]<=x.rect.width+0.5 and block[3]<=x.rect.height+0.5,(i,block[:4])
  return d,l
 ev('''()=>{$('profileName').value='Vianca';createProfile();openImport();$('title').value='Information Security — Final Examination';$('source').value=JSON.stringify({questions:Array.from({length:500},(_,i)=>({question:`Question TOKEN${String(i+1).padStart(4,'0')}: Which choice is correct for this practice item?`,choices:Array.from({length:2+i%5},(_,j)=>`Option ${j+1} for item ${i+1}`),correctIndex:i%(2+i%5)}))});$('saveExam').click();}''')
 eid=ev('selectedId'); raw=ev('localStorage.getItem(libraryKey)'); questions=ev('JSON.stringify(examBy().questions)'); assert ev('examBy().questions.length')==500
 ev('$(&quot;pdfExport&quot;).click()'.replace('&quot;','"'));assert ev('$('+'"pdfDialog"'+').open');assert ev('pdfReady.plan.length')==500
 d,l=print_pdf('sample-a4-500.pdf'); text='\n'.join(x.get_text() for x in d);tokens=re.findall(r'TOKEN\d{4}',text);assert len(tokens)==500 and len(set(tokens))==500;assert 'ANSWER KEY' not in text and 'ANSWER:' not in text;assert l['borders'];report(f'500-question two-column A4 PDF: {len(d)} pages, all questions present, no answers, no overflow or blank pages')
 setopts({'pdfSelection':'range','pdfRange':'1-5, 5, 10, 499-500','pdfOrder':'shuffle','pdfChoiceOrder':'shuffle','pdfAnswers':'end','pdfFields':True});d,l=print_pdf('sample-shuffled-key.pdf');assert len(l['plan'])==8;assert set(q[0] for q in l['plan'])=={1,2,3,4,5,10,499,500};text='\n'.join(p.get_text() for p in d);key=text.split('ANSWER KEY')[1]
 for n,(orig,index,answer) in enumerate(l['plan'],1):assert answer==f'Option {(orig-1)%(2+(orig-1)%5)+1} for item {orig}';assert f'{n}. {chr(65+index)}. {answer}' in key,(n,key)
 assert 'Name:' in text;report('subset selection, duplicate range deduplication, shuffled questions and choices, correct end key, name/date fields')
 setopts({'pdfColumns':'1','pdfFont':'sans','pdfSize':'14','pdfSpacing':'1.5','pdfMargin':'20','pdfAnswers':'inline','pdfNumber':False,'pdfTitle':'Selected practice'});d,l=print_pdf('sample-inline.pdf');text='\n'.join(p.get_text() for p in d);assert 'Page 1 of' not in text;assert text.count('ANSWER:')==8;assert 'ANSWER KEY' not in text;assert all(f'ANSWER: {chr(65+idx)}. {ans}' in text for _,idx,ans in l['plan']);report('one column, sans serif, 14pt, 1.5 spacing, 20mm margins, inline answers and optional page numbering')
 # Confirm changing settings invalidates preview; malformed numbers never print.
 ev('''()=>{$('pdfRange').value='501';$('pdfRange').dispatchEvent(new Event('input'));}''');assert ev('!pdfReady && $("pdfPrint").disabled');ev('pdfGenerate()');assert ev('!pdfReady && $("pdfStatus").className==="error"');assert ev('(()=>{try{pdfSelection("3-1",500);return false}catch{return true}})()');report('invalid ranges and stale previews blocked from printing')
 setopts({'pdfRange':'1-5','pdfTitle':'<script>document.body.innerHTML="BAD"</script>','pdfAnswers':'none','pdfNumber':True});assert ev('$('+'"pdfFrame"'+').contentDocument.querySelectorAll("script").length')==0;assert '<script>' in ev('$('+'"pdfFrame"'+').contentDocument.querySelector("h1").textContent');report('user title rendered as literal text, no script injection')
 # Directly inject synthetic oversized source into the export snapshot only.
 ev('''()=>{pdfSnapshot.questions=[{q:'Long question '+Array.from({length:2500},(_,i)=>'word'+i).join(' '),opts:['FIRST','SECOND '+ 'verylong'.repeat(500)],correct:1},{q:'ENDTOKEN normal question',opts:['A','B'],correct:0}]}''');setopts({'pdfSelection':'all','pdfTitle':'Oversized question test','pdfColumns':'2','pdfSize':'18','pdfSpacing':'2','pdfMargin':'30','pdfOrder':'original','pdfChoiceOrder':'original','pdfAnswers':'none'});d,l=print_pdf('long-question.pdf');text='\n'.join(p.get_text() for p in d);assert 'word0' in text and 'word2499' in text and 'ENDTOKEN' in text;assert len(re.findall(r'word\d+',text))==2500;report(f'oversized multiline question and long unbroken choice preserved across {len(d)} pages')
 # verify complete exported document and original data unchanged, print callback.
 ev('''()=>{window.didPrint=false;$('pdfFrame').contentWindow.print=()=>{window.didPrint=true};$('pdfPrint').click()}''');assert ev('window.didPrint');ev('$('+'"pdfDialog"'+').close()');assert ev('localStorage.getItem(libraryKey)')==raw;assert ev('JSON.stringify(examBy().questions)')==questions;report('printing uses current preview; export leaves library storage and original answer indices byte-for-byte unchanged')
 for theme in ['cream','white','dark']:
  ev('t=>{appearance={...defaultAppearance,theme:t};applyAppearance()}',theme)
  for width,height in [(320,568),(390,844),(768,1024),(844,390),(1440,900)]:
   page.set_viewport_size({'width':width,'height':height});ev('id=>openPdf(id)',eid);setopts({'pdfSelection':'range','pdfRange':'1-6','pdfTitle':'Preview layout','pdfSize':'10','pdfSpacing':'1','pdfMargin':'12'});page.wait_for_timeout(30);assert ev('$("pdfDialog").scrollWidth <= $("pdfDialog").clientWidth+2'),(theme,width);assert ev('$("pdfFrameSpace").getBoundingClientRect().width <= $("pdfViewport").clientWidth+1');assert ev('$("pdfFrame").contentDocument.defaultView.getComputedStyle($("pdfFrame").contentDocument.body).color')=='rgb(0, 0, 0)';ev('$('+'"pdfDialog"'+').close()')
 report('15 theme/viewport combinations: responsive dialog, scaled white-paper preview, black print text')
 assert not errors,errors;assert hashlib.sha256(base.read_bytes()).hexdigest()==digest;report('no uncaught JS errors; accepted v1.6.2 source unchanged');b.close()
