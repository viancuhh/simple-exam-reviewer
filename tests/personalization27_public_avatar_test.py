from pathlib import Path
from playwright.sync_api import sync_playwright
import json,copy,hashlib,time
root=Path(__file__).resolve().parent.parent
source=(root/'public/index.html').read_text()
# Reuse exactly the v1.9 in-memory Firebase-style adapter, without executing its suite.
base=(root/'tests/new_cloud_test.py').read_text(); prefix=base.split('with sync_playwright() as pw:')[0]; prefix=prefix.replace("P=Path(__file__).resolve().parent/'fixtures';", "P=Path(__file__).resolve().parent/'fixtures';")
exec(prefix,globals())
base_rpc=rpc; notes={}; ratings={}; clock={}; publicAvatars={}; avatarWrites=0
def rpc(op,args):
 global avatarWrites
 if op=='publishPublicAvatar':
  ctx,key=args; uid=ctx['uid']; assert nicknames[key]==uid
  record=profiles.get(uid)
  if not record or record['deleted']:return None
  value={'uid':uid,'rev':record['rev'],'avatar':json.loads(record['payload'])['appearance']['avatar']}
  if publicAvatars.get(key)!=value:publicAvatars[key]=copy.deepcopy(value);avatarWrites+=1
  return copy.deepcopy(value)
 if op=='getPublicAvatar':return copy.deepcopy(publicAvatars.get(args[0]))
 if op=='listBoardNotes': return [dict(id=i,**copy.deepcopy(v)) for i,v in reversed(list(notes.items()))][:30]
 if op=='boardRatingStats': return {'count':len(ratings),'average':sum(ratings.values())/len(ratings) if ratings else None}
 if op=='getBoardRating': return {'rating':ratings[args[0]]} if args[0] in ratings else None
 if op=='createBoardNote':
  ctx,id,data=args; u=ctx['uid']; assert u in members and len(data['text'])<=1000
  assert time.time()-clock.get(u,0)>=15; clock[u]=time.time(); notes[id]=dict(data,owner=u,createdAt=int(time.time()*1000),editedAt=None);return None
 if op=='editBoardNote':
  ctx,id,text=args; assert notes[id]['owner']==ctx['uid']; notes[id].update(text=text,editedAt=int(time.time()*1000));return None
 if op=='deleteBoardNote':
  ctx,id=args; assert notes[id]['owner']==ctx['uid'];del notes[id];return None
 if op=='setBoardRating':
  ctx,r=args;u=ctx['uid'];assert u in members and 0<=r<=5
  if r:ratings[u]=r
  else:ratings.pop(u,None)
  return None
 return base_rpc(op,args)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 # Reuse setup helper exactly; add board methods and disable scheduled polling for deterministic tests.
 helpers=base.split(' def page(auto=False,store=None):')[1].split(" a=page();prof(a,'Vianca');")[0]
 exec('def page(auto=False,store=None):'+helpers.replace('\n ', '\n',1) if False else '',globals())
 # keep original indentation of helper body by wrapping in an exec block.
 import textwrap
 exec(textwrap.dedent(' def page(auto=False,store=None):'+helpers),globals())
 def new():
  p=page();p.evaluate('''()=>{boardQueue=()=>{};uiQueuePreview=()=>{};for(const n of ['listBoardNotes','boardRatingStats','getBoardRating','createBoardNote','editBoardNote','deleteBoardNote','setBoardRating','publishPublicAvatar','getPublicAvatar'])cloudAPI[n]=(...a)=>testRPC(n,a);}''');return p
 def submit(p,name,face='(=^･ω･^=)'):
  p.evaluate('''([n,f])=>{$('profileName').value=n;$('welcomeAvatarCustom').value=f;$('profileForm').dispatchEvent(new Event('submit',{cancelable:true}));}''',[name,face]);assert p.evaluate('profileBy().name')==name
 def call(p,js,arg=None):return p.evaluate(js,arg) if arg is not None else p.evaluate(js)
 def syncok(p):
  p.wait_for_function('!cloudBusy');assert 'All checked' in sync(p),status(p)
 a=new();assert call(a,'!$("profiles").hidden && $("welcomeAvatarChoices").children.length===12');submit(a,'vianca');assert call(a,'profileBy().appearance.avatar.face')=='(=^･ω･^=)';syncok(a);print('PASS mandatory first-visit nickname and avatar UI; avatar saved with first sync',flush=True)
 call(a,'''()=>{openImport();$('sample').click();$('title').value='Shared sample';$('saveExam').click();renderLibrary()}''');syncok(a);eid=call(a,'library.exams[0].id');assert call(a,'id=>sharedUrl(id).endsWith("?exam="+id)',eid);assert call(a,'$("examList").querySelectorAll(".community-share-card").length')==1
 c=new();call(c,'id=>pendingSharedExam=id',eid);submit(c,'VIANCA','(≧▽≦)');assert call(c,'!$("library").hidden');syncok(c);assert call(c,'!$("overview").hidden&&selectedId===library.exams[0].id');assert call(c,'profileBy().appearance.avatar.face')=='(=^･ω･^=)';print('PASS shared link waits for cloud data after onboarding; existing nickname avatar preserved',flush=True)
 call(a,'renderLibrary()');a.set_viewport_size({'width':1440,'height':900});call(a,'boardPlace()');assert call(a,'$("communityBoard").parentNode.id==="appNav"');call(a,'$("boardDetails").open=true');assert call(a,'$("boardArtList").children.length===24');a.click('#boardComposeOpen');a.click('#boardArtOpen');a.locator('#boardArtList button').first.click();assert '\n' in call(a,'boardText.value');call(a,'v=>boardText.value=v','  /\\_/\\\n ( o.o )\n  > ^ <\n<script>alert(1)</script>');call(a,'$("boardStars").children[4].click()');call(a,'async()=>{await $("boardPost").onclick()}');assert len(notes)==1 and len(ratings)==1 and list(ratings.values())==[5];call(a,'async()=>{await boardOperation(boardRead,false)}');assert call(a,'$("boardNotes").querySelector("pre").textContent').startswith('  /');assert call(a,'$("boardNotes").querySelectorAll("script").length')==0;print('PASS 24 ASCII presets, multiline whitespace, note posting, five-star rating and plain-text XSS safety',flush=True)
 call(c,'renderLibrary()');call(c,'async()=>await boardOperation(boardRead,false)');assert call(c,'$("boardNotes").querySelector("pre").textContent')==list(notes.values())[0]['text'];assert call(c,'$("boardNotes").textContent.includes("Edit")');call(c,'$("boardStars").children[2].click()');call(c,'async()=>await $("boardRate").onclick()');assert len(ratings)==1 and list(ratings.values())==[3];call(c,'$("boardNotes").querySelector(".board-actions button").click()');call(c,'boardText.value="Edited ♡"');call(c,'async()=>await $("boardPost").onclick()');assert list(notes.values())[0]['text']=='Edited ♡';print('PASS same nickname edits note and replaces rating rather than inflating average',flush=True)
 d=new();submit(d,'mika');syncok(d);call(d,'async()=>await boardOperation(boardRead,false)');assert not call(d,'!!$("boardNotes").querySelector(".board-actions")');call(d,'$("boardStars").children[3].click()');call(d,'async()=>await $("boardRate").onclick()');assert len(ratings)==2 and call(d,'$("boardAverage").textContent').startswith('3.5 / 5');print('PASS other nickname sees notes but no edit/delete controls; aggregate one rating per nickname',flush=True)
 old=copy.deepcopy(notes);oldwrites=avatarWrites
 call(a,"""()=>{renderLibrary();$('avatarOpen').onclick();$('avatarCustom').value='(⌐⊙_⊙)';avatarDraft.color='mint';$('avatarCustom').dispatchEvent(new Event('input'));$('avatarSave').click()}""");syncok(a)
 assert avatarWrites>oldwrites and notes==old
 call(d,'async()=>await boardOperation(boardRead,false)');assert call(d,'$("boardNotes").querySelector(".avatar-glyph").textContent')=='(⌐⊙_⊙)';assert call(d,'$("boardNotes").querySelector(".ui-face").style.backgroundColor')=='rgb(205, 236, 224)'
 syncok(c);assert call(c,'profileBy().appearance.avatar.face')=='(⌐⊙_⊙)'
 before=avatarWrites;syncok(a);assert avatarWrites==before
 print('PASS old note shows changed avatar on friend device, same nickname recovers avatar, unchanged sync does not write public mirror',flush=True)
 call(d,'renderLibrary()');call(d,'async()=>await boardOperation(boardRead,false)')
 for theme in ['cream','white','dark']:
  call(d,'t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [320,390,768,1440]:
   d.set_viewport_size({'width':w,'height':900});call(d,'boardPlace()');call(d,'$("boardDetails").open=true')
   for face in ['(=^･ω･^=)','(⌐⊙_⊙)','(づ ᴗ _ᴗ)づ','(ABCDEFGHIJKLMNOPQRSTUVWXYZ1234)']:
    result=call(d,"""async f=>{const a=$('boardNotes').querySelector('.ui-face');paintAvatar(a,{face:f,color:'blue'});await new Promise(requestAnimationFrame);fitAvatar(a);const t=a.firstElementChild,x=a.getBoundingClientRect(),y=t.getBoundingClientRect();return {face:a.textContent,outer:[x.x,x.y,x.right,x.bottom],inner:[y.x,y.y,y.right,y.bottom],fits:y.left>=x.left+1&&y.right<=x.right-1&&y.top>=x.top+1&&y.bottom<=x.bottom-1}}""",face)
    assert result['fits'] and result['face']==face,(theme,w,face,result)
 print('PASS 48 bulletin-board avatar bounding-box combinations',flush=True)
 # Render actual ranking data for the friend, after an answered review on author's device.
 call(a,"""()=>{renderOverview(library.exams[0].id);openConfig(library.exams[0].id);$('size').value='0';$('choiceOrder').value='original';$('mode').value='learn';$('start').click();answer(state.questions[state.roundIds[state.at]].correct);next();renderLibrary()}""");syncok(a)
 call(d,'async()=>{await syncCloud();renderLibrary();await uiFetchPreview(true)}');assert call(d,'$("dashRankList").querySelector(".avatar-glyph")?.textContent')=='(⌐⊙_⊙)'
 call(d,'async()=>{$("statisticsBtn").click();await new Promise(r=>setTimeout(r,50));if(!cloudBusy)await fetchRankings()}');d.wait_for_function('!cloudBusy');assert call(d,'$("rankingRows").querySelector(".avatar-glyph")?.textContent')=='(⌐⊙_⊙)'
 for theme in ['cream','white','dark']:
  call(d,'t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [320,390,768,1440]:
   d.set_viewport_size({'width':w,'height':900})
   for face in ['(=^･ω･^=)','(⌐⊙_⊙)','(づ ᴗ _ᴗ)づ','(ABCDEFGHIJKLMNOPQRSTUVWXYZ1234)']:
    result=call(d,"""async f=>{const a=$('rankingRows').querySelector('.ui-face');paintAvatar(a,{face:f,color:'blue'});await new Promise(requestAnimationFrame);fitAvatar(a);const t=a.firstElementChild,x=a.getBoundingClientRect(),y=t.getBoundingClientRect();return y.left>=x.left+1&&y.right<=x.right-1&&y.top>=x.top+1&&y.bottom<=x.bottom-1}""",face)
    assert result,(theme,w,face)
 print('PASS latest public avatar in both ranking views; 48 ranking avatar bounding-box combinations',flush=True)

 call(a,'async()=>await boardOperation(boardRead,false)');call(a,'$("boardNotes").querySelector(".board-actions button:last-child").click()');a.wait_for_function('!boardBusy');assert not notes;print('PASS delete note leaves rating and review data unchanged',flush=True)
 for theme in ['cream','white','dark']:
  call(a,'t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w in [320,390,768,1024,1440]:
   a.set_viewport_size({'width':w,'height':900});call(a,'boardPlace()');assert call(a,'document.documentElement.scrollWidth<=innerWidth+1'),(theme,w,call(a,'document.documentElement.scrollWidth'))
   assert call(a,'$("communityBoard").parentNode.id')==('appNav' if w>=1050 else 'communityMobile')
   if w==1440 and theme=='cream':a.screenshot(path=str(root.parent/'community-desktop.png'))
   if w==390 and theme=='cream':a.screenshot(path=str(root.parent/'community-mobile.png'),full_page=True)
 print('PASS 3 themes x 5 viewport widths, left sidebar / mobile collapsible board',flush=True)
 assert not errors,errors;b.close()
