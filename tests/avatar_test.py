from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent.parent; src=(R/'public/index.html').read_text(); OUT=R.parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('about:blank');p.evaluate('''()=>{const m=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});window.confirm=()=>true}''');p.set_content(src)
 def ev(s,a=None):return p.evaluate(s,a) if a is not None else p.evaluate(s)
 def report(s):print('PASS',s,flush=True)
 ev('()=>{$("profileName").value="vianca";createProfile()}');pid=ev('activeProfileId');assert ev('!Object.hasOwn(profilePayload(profileBy()).appearance,"avatar")');p.click('#profileBtn');p.click('#avatarOpen');assert p.locator('#avatarChoices button').count()==12 and p.locator('#avatarColors button').count()==18
 p.locator('#avatarChoices button').nth(2).click();p.locator('#avatarColors button').nth(2).click();p.click('#avatarSave');assert ev('profileBy().appearance.avatar.face===avatarFaces[2]&&profileBy().appearance.avatar.color==="lavender"');assert ev('document.querySelector("#navFace .ui-face").textContent===avatarFaces[2]');report('preset avatar, background, header and stored profile appearance')
 p.click('#avatarOpen');p.fill('#avatarCustom','<script>');p.click('#avatarSave');assert ev('$("avatarDialog").open&&profileBy().appearance.avatar.face===avatarFaces[2]');p.fill('#avatarCustom','(o^▽^o)');p.click('#avatarCancel');assert ev('profileBy().appearance.avatar.face===avatarFaces[2]');p.click('#avatarOpen');p.fill('#avatarCustom','(o^▽^o)');p.click('#avatarSave');assert ev('profileBy().appearance.avatar.face==="(o^▽^o)"');report('invalid face rejected, cancel unchanged, custom face saved')
 p.click('#settingsBtn');p.select_option('#appearanceTheme','dark');p.click('#resetAppearance');p.click('#closeSettings');assert ev('profileBy().appearance.avatar.face==="(o^▽^o)"&&appearance.avatar.color==="lavender"');report('appearance change and reset preserve avatar')
 ev('()=>{$("profileName").value="Friend";createProfile()}');fid=ev('activeProfileId');assert ev('!profileBy().appearance.avatar');ev('id=>setActive(id)',pid);assert ev('appearance.avatar.face==="(o^▽^o)"');raw=ev('localStorage.getItem(libraryKey)');ev('id=>setActive(id)',fid);ev('id=>setActive(id)',pid);assert ev('localStorage.getItem(libraryKey)')==raw;report('separate profile avatars; switching leaves library unchanged')
 ev('renderProfiles()');p.click('#avatarOpen');
 for theme in ['cream','white','dark']:
  ev('t=>{appearance={...appearance,theme:t};applyAppearance()}',theme)
  for w,h in [(320,568),(390,844),(768,1024),(1440,900)]:
   p.set_viewport_size({'width':w,'height':h});assert ev('document.documentElement.scrollWidth<=innerWidth+1');assert ev('$("avatarDialog").getBoundingClientRect().right<=innerWidth+1');assert ev('[...$("avatarChoices").children].every(b=>b.getBoundingClientRect().height>=44)')
   if w==390:p.screenshot(path=str(OUT/f'avatar-{theme}-mobile.png'))
 p.click('#avatarCancel');p.set_viewport_size({'width':1440,'height':900});p.screenshot(path=str(OUT/'profile-desktop.png'));report('three themes and four viewports, accessible 44px preset controls')
 assert not errors,errors;report('no uncaught JavaScript errors');b.close()
