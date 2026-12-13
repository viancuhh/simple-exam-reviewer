from pathlib import Path
from playwright.sync_api import sync_playwright
import copy,textwrap
root=Path(__file__).resolve().parent.parent
base=(root/'tests/new_cloud_test.py').read_text();exec(base.split('with sync_playwright() as pw:')[0],globals());source=(root/'public/index.html').read_text();base_rpc=rpc;records={};fail=False

def rpc(op,args):
 if op=='presetsList':
  c=args[0];data=sorted(records.values(),key=lambda x:(x['createdAt'],x['id']),reverse=True)
  if c:data=[x for x in data if (x['createdAt'],x['id'])<(c['createdAt'],c['id'])]
  return copy.deepcopy(data[:30])
 if op=='presetPublish':
  ctx,i,d=args
  if fail:raise ValueError('Simulated network failure')
  assert set(d)=={'title','author','style'} and not set(d['style'])&{'avatar','bio','name','sessions'}
  assert i not in records;records[i]={'id':i,'owner':ctx['uid'],'createdAt':len(records)+1,**copy.deepcopy(d)};return None
 if op=='presetDelete':
  ctx,i=args;assert records[i]['owner']==ctx['uid'];del records[i];return None
 return base_rpc(op,args)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);helpers=base.split(' def page(auto=False,store=None):')[1].split(" a=page();prof(a,'Vianca');")[0];exec(textwrap.dedent(' def page(auto=False,store=None):'+helpers),globals())
 def new(name):
  p=page();p.evaluate('''()=>{boardQueue=()=>{};uiQueuePreview=()=>{};cloudAPI.listAppearancePresets=(...a)=>testRPC('presetsList',a.length?a:[null]);cloudAPI.publishAppearancePreset=(...a)=>testRPC('presetPublish',a);cloudAPI.deleteAppearancePreset=(...a)=>testRPC('presetDelete',a);}''');prof(p,name);connect(p);return p
 def show(p):
  ev(p,'()=>{renderProfiles();$("settingsBtn").click();$("presets27").open=true;}');p.wait_for_timeout(250);p.wait_for_function('()=>!cloudBusy');
 def publish(p,name):
  p.locator('#presetName313').fill(name);p.locator('#publishPreset313').click();p.wait_for_function('()=>!cloudBusy && $("presetStatus313").textContent!==""');
 a=new('Vianca');ev(a,'''()=>{appearance=normalizeAppearance({...appearance,theme:'rose',pattern:'gingham',accent:'custom',customAccent:'#936478',outerColor:'#aa8899',bio:'private bio',avatar:{face:'(⌐⊙_⊙)',color:'mint'}});applyAppearance();persistAppearance()}''');show(a);publish(a,'Rose notebook');a.wait_for_function('()=>$("presetRows313").querySelectorAll("article").length===1');assert len(records)==1;item=next(iter(records.values()));assert item['style']['theme']=='rose' and 'bio' not in item['style'] and 'avatar' not in item['style'];assert a.get_by_role('button',name='Delete',exact=True).count()==1;report('publish only visual settings and author; owner can delete')
 f=new('Friend');ev(f,'''()=>{appearance=normalizeAppearance({...appearance,bio:'Friend bio',avatar:{face:'(o_o)',color:'blue'}});applyAppearance();persistAppearance()}''');show(f);assert f.locator('.preset-card313').count()==1;assert f.locator('.preset-card313').get_by_role('button',name='Delete').count()==0;before=ev(f,'canonical({exams:library.exams,sessions:library.sessions})');f.locator('.preset-card313').get_by_role('button',name='Apply').click();assert ev(f,'appearance.theme')=='rose' and ev(f,'appearance.bio')=='Friend bio' and ev(f,'appearance.avatar.face')=='(o_o)';assert ev(f,'canonical({exams:library.exams,sessions:library.sessions})')==before;report('friend imports online preset; identity and academic data remain unchanged')
 f.locator('#sharedPresets313').scroll_into_view_if_needed();f.screenshot(path=str(root.parent/'shared-presets-mobile.png'));a.set_viewport_size({'width':1440,'height':900});a.locator('#sharedPresets313').scroll_into_view_if_needed();a.screenshot(path=str(root.parent/'shared-presets-desktop.png'))
 a.locator('.preset-card313').get_by_role('button',name='Delete').click();a.wait_for_function('()=>!cloudBusy');assert not records;f.locator('#refreshPresets313').click();f.wait_for_function('()=>!cloudBusy');assert f.locator('.preset-card313').count()==0 and ev(f,'appearance.theme')=='rose';report('owner deletes globally, applied appearance remains intact')
 fail=True;publish(a,'Retry me');assert not records and a.locator('#presetName313').input_value()=='Retry me';assert 'Simulated network failure' in a.locator('#presetStatus313').inner_text();fail=False;report('failed publish retains entered title and displays error')
 # 31 records exercise the actual paginated UI, plus rejection of unsupported fields.
 uid=ev(a,'cloudTarget()');style=item['style'];records.update({f'item{i}':{'id':f'item{i}','owner':uid,'title':f'Preset {i}','author':'Vianca','createdAt':i,'style':style} for i in range(31)});f.locator('#refreshPresets313').click();f.wait_for_function('()=>!cloudBusy');assert f.locator('.preset-card313').count()==30;f.locator('#morePresets313').click();f.wait_for_function('()=>!cloudBusy');assert f.locator('.preset-card313').count()==31;assert not f.locator('#morePresets313').is_visible();report('shared preset pagination includes more than 30 records')
 assert not errors,errors;b.close()
