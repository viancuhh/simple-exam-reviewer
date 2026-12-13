from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent
class Quiet(SimpleHTTPRequestHandler):
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.webmanifest':'application/manifest+json'}
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(R/'public')))
Thread(target=server.serve_forever,daemon=True).start(); url=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
  ctx=browser.new_context(viewport={'width':390,'height':844});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  # No live account or database access. Network is available only to the local test server.
  ctx.route('https://**/*',lambda route:route.abort())
  page.goto(url);page.wait_for_function('!!navigator.serviceWorker.controller',timeout=20000)
  page.wait_for_function("$('pwaStatus').textContent.includes('Ready for offline use')")
  manifest=page.evaluate("async()=>await (await fetch('/manifest.webmanifest')).json()")
  assert manifest['display']=='standalone' and manifest['start_url']=='/' and len(manifest['icons'])==3
  assert page.evaluate("async()=> (await (await caches.open('vianca-reviewer-shell-3.0')).keys()).length")==6
  print('PASS real service worker install, cached app shell and manifest',flush=True)
  page.evaluate('''()=>{$('profileName').value='offline tester';createProfile();openImport();$('title').value='Offline exam';$('source').value=JSON.stringify({questions:Array.from({length:500},(_,i)=>({question:`Question ${i+1}?`,choices:['True','False'],correctIndex:0}))});$('size').value='25';$('choiceOrder').value='original';$('start').click();answer(0);next();renderLibrary()}''')
  exam=page.evaluate('library.exams[0].id');sid=page.evaluate('mySessions()[0].id');pid=page.evaluate('activeProfileId')
  raw=page.evaluate('localStorage.getItem(libraryKey)');assert page.evaluate('library.exams[0].questions.length')==500
  page.close();ctx.set_offline(True);page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(url);assert page.evaluate('!$("library").hidden && library.exams[0].questions.length===500');assert page.evaluate('localStorage.getItem(libraryKey)')==raw
  page.evaluate('([e,s])=>resumeExam(e,s)',[exam,sid]);assert page.evaluate('state.at')==1;page.evaluate('answer(0);next();renderLibrary()')
  print('PASS close browser page, reopen offline, 500 questions and exact saved checkpoint retained',flush=True)
  page.goto(url+'/?exam='+exam);page.wait_for_function('!$("overview").hidden');assert page.evaluate('selectedId')==exam
  page.evaluate('([e,s])=>resumeExam(e,s)',[exam,sid]);assert page.evaluate('state.at')==2
  print('PASS offline shared-exam link resolves cached set and offline progress survives reload',flush=True)
  page.evaluate('renderProfiles()');page.wait_for_function("$('pwaStatus').textContent.includes('Offline')")
  page.click('#pwaCheck');assert 'Reconnect' in page.locator('#pwaStatus').inner_text()
  ctx.set_offline(False);page.wait_for_function('navigator.onLine');assert page.evaluate('activeProfileId')==pid
  assert page.evaluate("async()=> (await (await caches.open('vianca-reviewer-shell-3.0')).keys()).every(x=>new URL(x.url).origin===location.origin)")
  print('PASS offline status, reconnect, cache limited to static same-origin assets',flush=True)
  assert not errors,errors
  browser.close()
finally:server.shutdown()
