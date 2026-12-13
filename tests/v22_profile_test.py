from pathlib import Path
from playwright.sync_api import sync_playwright
import copy, json, textwrap
root=Path(__file__).resolve().parent.parent
base=(root/'tests/new_cloud_test.py').read_text();exec(base.split('with sync_playwright() as pw:')[0],globals());source=(root/'public/index.html').read_text();base_rpc=rpc;pubs={}
def rpc(op,args):
 if op=='getNicknameTarget':return nicknames.get(args[0])
 if op=='renameNickname':
  ctx,key,name,expected=args;u=ctx['uid'];r=profiles[u];assert r['rev']==expected and not r['deleted'];assert key not in nicknames or nicknames[key]==u
  payload=json.loads(r['payload']);payload['name']=name;nicknames[key]=u;r=dict(rev=expected+1,payload=json.dumps(payload,sort_keys=True,separators=(',',':')),deleted=False);profiles[u]=r;return copy.deepcopy(r)
 if op=='publishPublicAvatar':
  ctx,key=args;u=ctx['uid'];r=profiles[u];return {'uid':u,'rev':r['rev'],'avatar':json.loads(r['payload'])['appearance'].get('avatar',{'face':'(˶ᵔ ᵕ ᵔ˶)','color':'sage'})}
 if op=='getPublicAvatar':return None
 if op=='getPublicProfile':return copy.deepcopy(pubs.get(args[0]))
 if op=='publishPublicProfile':
  u=args[0]['uid'];r=profiles[u];p=json.loads(r['payload']);v={'uid':u,'rev':r['rev'],'name':p['name'],'avatar':p['appearance'].get('avatar',{'face':'(˶ᵔ ᵕ ᵔ˶)','color':'sage'})};pubs[u]=v;return copy.deepcopy(v)
 return base_rpc(op,args)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);helpers=base.split(' def page(auto=False,store=None):')[1].split(" a=page();prof(a,'Vianca');")[0];exec(textwrap.dedent(' def page(auto=False,store=None):'+helpers),globals())
 def new():
  p=page();p.evaluate('''()=>{boardQueue=()=>{};uiQueuePreview=()=>{};for(const n of ['getNicknameTarget','renameNickname','publishPublicProfile','getPublicProfile','publishPublicAvatar','getPublicAvatar'])cloudAPI[n]=(...a)=>testRPC(n,a);}''');return p
 a=new();prof(a,'Vianca');ev(a,'''()=>{openImport();$('sample').click();$('start').click();answer(0);renderLibrary();}''');connect(a);u=ev(a,'cloudTarget()');orig=ev(a,'copy(mySessions())');ev(a,'renderProfiles()');ev(a,'async()=>await reviewer22.rename("Nerd")');assert ev(a,'profileBy().name')=='Nerd',ev(a,'$("profileManageStatus").textContent');assert ev(a,'cloudTarget()')==u;assert ev(a,'copy(mySessions())')==orig;assert 'All checked' in sync(a),status(a);print('PASS canonical account renamed without rewriting review sessions or changing UID',flush=True)
 for name in ['Vianca','Nerd']:
  c=new();prof(c,name);connect(c);assert ev(c,'cloudTarget()')==u;assert ev(c,'profileBy().name')=='Nerd';assert len(ev(c,'mySessions()'))==1;assert 'All checked' in sync(c),status(c);c.close()
 print('PASS old and new nicknames resolve same profile on fresh browsers',flush=True)
 f=new();prof(f,'Friend');connect(f);ev(a,'async()=>await reviewer22.rename("Friend")');assert ev(a,'profileBy().name')=='Nerd';print('PASS occupied nickname does not overwrite another profile',flush=True)
 # stable public UID resolves older posts/rankings after nickname change
 ev(f,'async uid=>{await readPublicAvatars(cloudAPI,[{owner:uid,name:"Vianca"}])}',u);assert ev(f,'uid=>display22Name("Vianca",uid)',u)=='Nerd';print('PASS old public author name resolves to renamed profile',flush=True)
 profiles[u]={'rev':profiles[u]['rev']+1,'payload':'{}','deleted':True};assert 'permanently deleted' in sync(a),status(a);print('PASS deleted profile cannot resume automatic writes',flush=True)
 assert not errors,errors;b.close()
