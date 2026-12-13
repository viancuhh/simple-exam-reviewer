from pathlib import Path
import textwrap
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent
base=(R/'tests/new_cloud_test.py').read_text();exec(base.split('with sync_playwright() as pw:')[0],globals())
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 helpers=base.split(' def page(auto=False,store=None):')[1].split(" a=page();prof(a,'Vianca');")[0];exec(textwrap.dedent(' def page(auto=False,store=None):'+helpers),globals())
 a=page();prof(a,'Vianca');connect(a)
 ev(a,'''()=>{appearance=normalizeAppearance({...appearance,theme:'navy',font:'mono',size:20,spacing:'relaxed',pattern:'dots',density:'comfortable',accent:'custom',customAccent:'#b5acdc',outerColor:'#202036',bio:'Certified nerd ♡',avatar:{face:'(⌐⊙_⊙)',color:'mint'}});applyAppearance();persistAppearance()}''');expected=ev(a,'profilePayload(profileBy()).appearance');assert 'All checked' in sync(a),status(a)
 c=page();prof(c,'VIANCA');connect(c);assert ev(c,'profilePayload(profileBy()).appearance')==expected;assert ev(c,'document.documentElement.dataset.pattern')=='dots';assert ev(c,'document.documentElement.dataset.density')=='comfortable';print('PASS same nickname retrieves custom colors, pattern, density, avatar and bio on second browser',flush=True)
 f=page();prof(f,'Friend');connect(f);assert ev(f,'appearance.bio||""')=='';assert ev(f,'appearance.theme')=='cream';assert ev(f,'document.documentElement.dataset.pattern')=='grid';print('PASS unrelated nickname keeps independent settings',flush=True)
 ev(c,'''()=>{appearance=normalizeAppearance({...appearance,pattern:'plain',bio:'',outerColor:null});applyAppearance();persistAppearance()}''');assert 'All checked' in sync(c),status(c);assert 'All checked' in sync(a),status(a);assert ev(a,'appearance.bio||""')=='';assert ev(a,'appearance.pattern')=='plain';assert ev(a,'document.documentElement.style.getPropertyValue("--outer")')=='';print('PASS clearing a bio and custom background syncs back without resurrecting values',flush=True)
 assert not errors,errors;b.close()
