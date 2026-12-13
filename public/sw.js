/* Reviewer v3.0. Cache application files only; cloud data remains in existing app storage. */
const CACHE = 'vianca-reviewer-shell-3.0';
const PREFIX = 'vianca-reviewer-shell-';
const SHELL = '/index.html';
const FILES = [SHELL,'/manifest.webmanifest','/icons/icon-192.png','/icons/icon-512.png','/icons/icon-maskable-512.png','/icons/apple-touch-icon.png'];
const marker = '<meta name="reviewer-release" content="3.0">';
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const responses = await Promise.all(FILES.map(async path => {
      const response = await fetch(path,{cache:'reload'});
      if (!response.ok) throw new Error('Missing app asset: '+path);
      if(path===SHELL && !(await response.clone().text()).includes(marker)) throw new Error('Unexpected app shell version');
      if(path.startsWith('/icons/')&&!response.headers.get('Content-Type')?.startsWith('image/')) throw new Error('Invalid icon');
      if(path.endsWith('.webmanifest')) await response.clone().json();
      return [path,response];
    }));
    const cache = await caches.open(CACHE);
    await Promise.all(responses.map(([path,response])=>cache.put(path,response)));
    // Activate only after the complete shell is cached. Existing windows are never forcibly reloaded.
    await self.skipWaiting();
  })());
});
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  const keys=await caches.keys();
  await Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)));
  await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
  const request=event.request,url=new URL(request.url);
  if(request.method!=='GET'||url.origin!==self.location.origin)return;
  if(request.mode==='navigate'&&(url.pathname==='/'||url.pathname===SHELL)){
    // Version-pinned shell; registration checks for a new worker separately. Query strings
    // remain in the browser URL so shared Exam Set links work offline if already saved.
    event.respondWith((async()=>{
      const cached=await caches.match(SHELL,{cacheName:CACHE});
      if(cached)return cached;
      return fetch(request);
    })());return;
  }
  if(FILES.includes(url.pathname)&&url.pathname!==SHELL){
    event.respondWith((async()=>await caches.match(url.pathname,{cacheName:CACHE})||await fetch(request))());
  }
  // Never intercept authentication, Firestore, third-party SDKs, backups or other requests.
});
