// 보험집합소 전산 바로가기 앱 — 항상 최신(네트워크 우선)
var C='jeonsan-v1';
self.addEventListener('install',function(e){self.skipWaiting();});
self.addEventListener('activate',function(e){e.waitUntil(self.clients.claim());});
self.addEventListener('fetch',function(e){
  var r=e.request;if(r.method!=='GET')return;
  if(new URL(r.url).origin!==location.origin)return;
  e.respondWith(fetch(r).then(function(res){
    if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);});}
    return res;
  }).catch(function(){return caches.match(r,{ignoreSearch:true});}));
});
