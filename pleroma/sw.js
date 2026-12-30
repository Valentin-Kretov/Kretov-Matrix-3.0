const base=self.registration.scope,group='pl13-'+base,cacheID=group+'-13.1.0-r2';
const assets=['./','./manifest.webmanifest','./icon-192.png','./icon-512.png'].map(x=>new URL(x,base).href);
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheID).then(c=>c.addAll(assets)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const n of await caches.keys())if(n.startsWith(group)&&n!==cacheID)await caches.delete(n);await self.clients.claim()})()));
self.addEventListener('fetch',e=>{
 const key=e.request.url===base+'index.html'?base:e.request.url;
 if(e.request.method==='GET'&&assets.includes(key))e.respondWith(fetch(e.request).catch(()=>caches.open(cacheID).then(c=>c.match(key))));
});
