/* Offline shell v125. Keep one previous app shell and all user media. */
const CACHE="misha-preview-v1",VCACHE="mishaling-voices-v2",ICACHE="mishaling-img-v1";
const path=s=>new URL(s,self.registration.scope).href;
const shell=path("./index.html"),root=path("./");
async function checkedPage(response){
  if(!response.ok)throw Error("Page unavailable");
  const html=await response.clone().text();
  if(!html.includes('const APP_VERSION = "')||!html.includes("</html>")||!html.includes("function startLesson("))
    throw Error("Incomplete update");
  return response;
}
self.addEventListener("install",e=>e.waitUntil((async()=>{
  const candidate=await checkedPage(await fetch(shell,{cache:"no-store"}));
  const store=await caches.open(CACHE);
  await store.put(shell,candidate);
  await Promise.allSettled(["manifest.json","mishaling-192.png","mishaling-512.png","mishaling-maskable-512.png","mishaling-apple-touch.png"]
    .map(s=>store.add(new Request(path(s),{cache:"no-store"}))));
  await self.skipWaiting();
})()));
self.addEventListener("activate",e=>e.waitUntil((async()=>{
  const previous=(await caches.keys()).filter(k=>/^misha-preview-v\d+$/.test(k)&&k!==CACHE)
    .sort((a,b)=>Number(b.split("-v")[1])-Number(a.split("-v")[1]));
  if(await (await caches.open(CACHE)).match(shell))await Promise.all(previous.slice(1).map(k=>caches.delete(k)));
  await self.clients.claim();
})()));
async function serve(req,url){
  const page=url.href.split("?")[0].split("#")[0];
  const isShell=page===root||page===shell;
  const media=/\/voices\/[a-z]+\/[0-9a-f]+\.mp3$/.test(url.pathname);
  const picture=/\/img\/[a-z0-9_]+\.webp$/i.test(url.pathname);
  const index=/\/voices\/[a-z]+\/index\.json$/.test(url.pathname);
  const store=await caches.open(media||index?VCACHE:picture?ICACHE:CACHE);
  const key=isShell?shell:media||picture||index?page:req;
  const hit=await store.match(key);
  if(hit&&!index&&!(isShell&&url.searchParams.has("fresh")))return hit;
  try{
    const res=await fetch(req,{cache:"no-store"});
    if(isShell)await checkedPage(res);
    if(!res.ok&&res.type!=="opaque")throw Error("Fetch failed");
    if(res.status===200||res.type==="opaque"){
      try{await store.put(key,res.clone())}catch(err){if(isShell&&hit)return hit}
    }
    return res;
  }catch(err){
    if(hit)return hit;
    if(isShell){
      const prior=await caches.match(shell)||await caches.match(root);
      if(prior)return prior;
    }
    return Response.error();
  }
}
self.addEventListener("fetch",e=>{
  const req=e.request,url=new URL(req.url);
  if(req.method!=="GET")return;
  if(!url.href.startsWith(self.registration.scope)&&!/^fonts\.(googleapis|gstatic)\.com$/.test(url.host))return;
  e.respondWith(serve(req,url));
});
