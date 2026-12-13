from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent; SRC=(R/'public/index.html').read_text(); W=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
 def load(store=None):
  p=b.new_page(viewport={'width':1440,'height':900});p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''s=>{const m=new Map(Object.entries(s||{}));Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true;window.testStore=m;}''',store);p.set_content(SRC);return p
 def ev(p,s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 def ok(s):print('PASS',s,flush=True)
 p=load();ev(p,'''()=>{$('profileName').value='Vianca';createProfile();openImport();$('sample').click();$('start').click();answer(0);next();renderLibrary();$('dismissReceipt').click();renderProfiles()}''');eid=ev(p,'library.exams[0].id');academic=ev(p,'canonical({exams:library.exams,sessions:library.sessions})');pid=ev(p,'activeProfileId');assert ev(p,'canonical(normalizeAppearance(defaultAppearance))===canonical(defaultAppearance)');ok('legacy default appearance normalization unchanged')
 p.locator('#bioPanel27 summary').click();p.locator('#bioInput27').fill('Finals survivor ♡ <b>literal text</b>');p.locator('#bioSave27').click();assert ev(p,'appearance.bio')=='Finals survivor ♡ <b>literal text</b>';assert ev(p,'$("profileBio27").children.length')==0
 p.locator('#avatarOpen').click();assert p.locator('#avatarColors button').count()==18;p.locator('#avatarColors button[data-color="mint"]').click();p.locator('#avatarSave').click();assert ev(p,'appearance.avatar.color')=='mint';assert ev(p,'appearance.bio').startswith('Finals survivor');ok('18 colors, profile bio safely rendered and survives avatar changes')
 ev(p,'$("settingsBtn").click()');p.locator('#personalization27 summary').click();p.locator('#pattern27').select_option('gingham');p.locator('#density27').select_option('comfortable');ev(p,'''()=>{$('accent27').value='#fc99bb';$('accent27').dispatchEvent(new Event('change'));$('outer27').value='#a18392';$('outer27').dispatchEvent(new Event('change'));}''');assert ev(p,'appearance.accent')=='custom';assert ev(p,'appearance.outerColor')=='#a18392';assert ev(p,'document.documentElement.dataset.pattern')=='gingham';assert ev(p,'document.documentElement.dataset.density')=='comfortable';assert ev(p,'getComputedStyle(document.body).backgroundImage.includes("linear-gradient")');ok('actual appearance controls apply and persist color, pattern and density')
 p.screenshot(path=str(W/'appearance-desktop.png'));p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'appearance-mobile.png'))
 for theme in ['cream','white','dark','rose','lavender','ocean','sepia','midnight','amoled','graphite','navy','espresso','burgundy','deepteal']:
  ev(p,'t=>{$("appearanceTheme").value=t;changeAppearance()}',theme)
  for color in ['#000000','#ffffff','#ff0000','#00ff00','#777777','#fc99bb']:
   ev(p,'c=>{appearance=normalizeAppearance({...appearance,accent:"custom",customAccent:c});applyAppearance()}',color)
   assert ev(p,'''()=>{const c=getComputedStyle(document.documentElement),g=k=>c.getPropertyValue('--'+k).trim();return [['accent','card'],['accent','bg'],['accent','soft'],['accent-ink','accent'],['strip-ink','strip']].every(([a,b])=>contrast27(g(a),g(b))>=4.5)}'''),(theme,color)
 ok('84 theme/custom accent combinations pass 4.5:1 contrast for tested pairs')
 ev(p,'$("settingsDialog").close()');ev(p,'''()=>{appearance=normalizeAppearance({...appearance,theme:'cream',pattern:'gingham',customAccent:'#fc99bb',outerColor:'#a18392'});applyAppearance();persistAppearance();renderLibrary()}''');p.set_viewport_size({'width':1440,'height':900});p.screenshot(path=str(W/'custom-gingham-desktop.png'));p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(W/'custom-gingham-mobile.png'))
 for w in [320,390,768,1440]:
  p.set_viewport_size({'width':w,'height':900})
  for pat in ['grid','dots','gingham','lines','diagonal','plain']:
   for density in ['compact','comfortable']:
    ev(p,'([pat,d])=>{appearance=normalizeAppearance({...appearance,pattern:pat,density:d});applyAppearance()}',[pat,density]);assert ev(p,'document.documentElement.dataset.pattern')==pat
    for view in ['renderLibrary()','renderHistory()','renderProfiles()']:
     ev(p,view);assert ev(p,'document.documentElement.scrollWidth<=innerWidth+1'),(w,pat,density,view)
 ok('144 pattern/density/viewport/page combinations fit without horizontal overflow')
 ev(p,'''()=>{appearance=normalizeAppearance({...appearance,theme:'navy',pattern:'dots',density:'comfortable',customAccent:'#c091ed',outerColor:'#242842'});applyAppearance();persistAppearance();renderProfiles()}''');preset=ev(p,'appearancePreset27()');assert 'avatar' not in preset['style'] and 'bio' not in preset['style'];assert 'name' not in preset;store=ev(p,'Object.fromEntries(testStore)');q=load(store);assert ev(q,'appearancePreset27()')==preset;assert ev(q,'appearance.bio').startswith('Finals survivor');assert ev(q,'appearance.avatar.color')=='mint';ok('reload preserves all personalization and bio/avatars')
 ev(q,'renderProfiles();$("settingsBtn").click();$("resetAppearance").click()');assert ev(q,'appearance.bio').startswith('Finals survivor');assert ev(q,'appearance.avatar.color')=='mint';assert ev(q,'document.documentElement.dataset.pattern')=='grid';assert ev(q,'document.documentElement.style.getPropertyValue("--outer")')==''
 ev(q,'d=>applyPreset27(d)',preset);assert ev(q,'appearancePreset27()')==preset;assert ev(q,'appearance.avatar.color')=='mint';assert ev(q,'appearance.bio').startswith('Finals survivor');before=ev(q,'canonical(appearance)')
 for bad in [{'format':'wrong','version':1,'style':{}},{'format':preset['format'],'version':1,'style':{'avatar':{'face':'bad'}}},{'format':preset['format'],'version':1,'style':{'outerColor':'url(evil)'}},{'format':preset['format'],'version':1,'style':{'theme':'invalid'}}]:
  assert ev(q,'d=>{try{applyPreset27(d);return false}catch{return true}}',bad);assert ev(q,'canonical(appearance)')==before
 ok('preset round-trip and reset preserve identity; invalid presets rejected without modification')
 # Exercise actual file upload/download rather than just functions.
 q.locator('#presets27 summary').click();with_download=q.expect_download();
 with with_download as d:q.locator('#export27').click()
 downloaded=d.value;assert json.loads(Path(downloaded.path()).read_text())==preset
 q.locator('#import27').set_input_files({'name':'preset.json','mimeType':'application/json','buffer':json.dumps(preset).encode()});q.wait_for_timeout(80);assert ev(q,'appearancePreset27()')==preset;ok('actual preset file download/import')
 ev(q,'$("settingsDialog").close()');ev(q,'renderProfiles();$("bioPanel27").open=false');p.set_viewport_size({'width':390,'height':844});ev(q,'renderLibrary()');q.screenshot(path=str(W/'custom-dark-desktop.png'))
 assert ev(q,'canonical({exams:library.exams,sessions:library.sessions})')==academic;ev(q,'()=>{$("profileName").value="Friend";createProfile()}');assert ev(q,'appearance.bio||""')=='';assert ev(q,'document.documentElement.dataset.pattern')=='grid';ev(q,'id=>setActive(id)',pid);assert ev(q,'appearancePreset27()')==preset;assert not errors,errors;ok('profile isolation, academic data unchanged, no page errors');b.close()
