// 인터넷이 있으면 항상 최신판을 받고, 없으면 마지막으로 받은 것을 보여 준다
const C='bokgwon-v1',FILES=['./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('bokgwon-')&&n!==C).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
  if(/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){
    e.respondWith(caches.match(q).then(m=>m||fetch(q).then(r=>{const k=r.clone();caches.open(C).then(c=>c.put(q,k));return r})));return}
  if(u.origin!==location.origin)return;
  const key=q.mode==='navigate'?new URL('./index.html',self.registration.scope).href:u.origin+u.pathname;
  e.respondWith((async()=>{
    const c=await caches.open(C),old=await c.match(key);
    const net=fetch(key,{cache:'no-cache'}).then(r=>{if(r.ok)c.put(key,r.clone());return r});
    if(!old)return net;
    e.waitUntil(net.catch(()=>{}));
    return Promise.race([net.then(r=>r.ok?r:old).catch(()=>old),new Promise(f=>setTimeout(()=>f(old),5000))]);
  })());
});
