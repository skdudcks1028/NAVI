// 카카오내비 동선 앱 — 항상 최신(네트워크 우선), 끊기면 마지막 화면
var C='navi-v1';
self.addEventListener('install',function(e){self.skipWaiting();});
self.addEventListener('activate',function(e){e.waitUntil(self.clients.claim());});
self.addEventListener('fetch',function(e){
  var r=e.request;if(r.method!=='GET')return;
  var u=new URL(r.url);if(u.origin!==location.origin)return;
  if(/\/d\/.*\.txt$/.test(u.pathname))return; // 동선 데이터는 캐시 안 함
  e.respondWith(fetch(r).then(function(res){
    if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);});}
    return res;
  }).catch(function(){return caches.match(r,{ignoreSearch:true});}));
});
