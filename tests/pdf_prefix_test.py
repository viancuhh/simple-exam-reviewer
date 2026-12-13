from pathlib import Path
from playwright.sync_api import sync_playwright
import fitz
R=Path(__file__).resolve().parent.parent; W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
 def load(src):
  p=b.new_page(viewport={'width':1440,'height':900});p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true;}''');p.set_content(src);p.evaluate('''()=>{pdfSnapshot={id:'test',title:'IAS FINALS — Layout sample',questions:Array.from({length:120},(_,i)=>({q:i===0?'Also called pen testing, this goes a step ahead of vulnerability scanning in security assessment. It evaluates an organization’s ability to protect its infrastructure, such as networks, applications, systems, and users, from external as well as internal threats.':`Sample question ${i+1}: Which statement best describes the difference between an assessment and a test of information security controls?`,opts:['Vulnerability scanning','Security compliance audit','Configuration review','Penetration testing'],correct:3}))};$('pdfDialog').showModal();}''');return p
 def config(p,cols,blank,font,size):
  p.evaluate('''([cols,blank,font,size])=>{for(const [k,v] of Object.entries({pdfColumns:String(cols),pdfFont:font,pdfSize:String(size),pdfSpacing:'1',pdfMargin:'12',pdfSelection:'all',pdfTitle:'IAS FINALS — Layout sample',pdfAnswers:'end',pdfOrder:'original',pdfChoiceOrder:'original',pdfBlankLength:String(blank||3)}))$(k).value=v;$('pdfBlanks').checked=!!blank;$('pdfFields').checked=true;pdfGenerate();}''',[cols,blank,font,size]);assert p.evaluate('!!pdfReady'),p.evaluate('$("pdfStatus").textContent')
 def make_pdf(p,path):
  markup=p.evaluate('"<!doctype html>"+$("pdfFrame").contentDocument.documentElement.outerHTML');q=b.new_page();q.set_content(markup);q.pdf(path=str(path),prefer_css_page_size=True);q.close()
 p=load((R/'public/index.html').read_text());old=load((R/'rollback/index-v3.0-rc1.html').read_text());config(old,2,5,'sans',10);make_pdf(old,W/'before.pdf');old.close()
 for cols in [1,2]:
  for blank in [0,3,5,8]:
   for font in ['sans','serif']:
    for size in [8,10,18]:
     config(p,cols,blank,font,size)
     result=p.evaluate('''()=>{const d=$('pdfFrame').contentDocument;const g=[...d.querySelectorAll('.stem-label')].map(e=>{const n=e.querySelector('.stem-number'),b=e.nextElementSibling,option=e.parentElement.nextElementSibling,range=d.createRange();range.selectNodeContents(n);const num=range.getBoundingClientRect();range.selectNodeContents(b);const text=range.getClientRects()[0];let optionX=null;if(option?.classList.contains('option')){range.setStart(option.firstChild,0);range.setEnd(option.firstChild,1);optionX=range.getBoundingClientRect().left}return [text.left-num.right,optionX===null?0:Math.abs(optionX-text.left),e.textContent]});return {g,over:[...d.querySelectorAll('.paper-col')].flatMap(col=>[...col.children].filter(el=>el.getBoundingClientRect().bottom>col.getBoundingClientRect().bottom+.2)).length,pages:pdfReady.pages}}''')
     assert len(result['g'])==120
     assert all(.8<=x[0]<=size*4/3*.22+.2 and x[1]<.15 for x in result['g']),(cols,blank,font,size,result['g'][:3])
     assert not result['over'];assert all(x[2]==('_'*blank+' ' if blank else '')+f'{i+1}.' for i,x in enumerate(result['g']))
     if font=='sans' and size==10:
      path=W/f'prefix-{cols}col-{blank}.pdf';make_pdf(p,path);doc=fitz.open(path);assert len(doc)==result['pages'];txt='\n'.join(x.get_text() for x in doc);assert 'ANSWER KEY' in txt and '120. D. Penetration testing' in txt;assert ('___' in txt.split('Select the correct answer for each question.',1)[1].split('ANSWER KEY')[0])==bool(blank);assert '___' not in txt.split('ANSWER KEY')[1]
     print(f'PASS {cols} col, {blank} blank, {font}, {size}pt: gap {min(x[0] for x in result["g"]):.2f}–{max(x[0] for x in result["g"]):.2f}px, aligned choices',flush=True)
 assert not errors,errors;b.close()
