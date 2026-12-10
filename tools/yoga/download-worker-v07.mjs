const OLD = {path:'/yoga/Yoga-v0.5.zip', key:'yoga-v0.5/Yoga.zip', name:'Yoga.zip', bytes:1194054742, sha256:'cac582399cc9d20e3acb068adea910c842008832e769e6797dc7047a8bd5b1d1'};
export function selectRange(header, size) {
 const m=/^bytes=(\d*)-(\d*)$/.exec(header||'');
 if(!m||(!m[1]&&!m[2]))return null;
 let start,end;
 if(!m[1]){const n=Number(m[2]);if(!Number.isSafeInteger(n)||n<1)return false;start=Math.max(0,size-n);end=size-1;}
 else{start=Number(m[1]);end=m[2]?Math.min(Number(m[2]),size-1):size-1;}
 if(!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||start>=size||end<start)return false;
 return {offset:start,length:end-start+1};
}
function landing(releases){
 const dual=releases.find(x=>x.kind==='dual'),friend=releases.find(x=>x.kind==='friend'),patch=releases.find(x=>x.kind==='runtime');
 const card=(r,title,body)=>r?'<section><h2>'+title+'</h2><p>'+body+'</p><a class="download"'+(r.kind==='dual'?' id="complete-download" download':'')+' href="'+r.path+'">Download '+r.name+'</a><p class="small">'+(r.bytes/1e9).toFixed(2)+' GB · Windows x64 · <a href="'+r.path+'.sha256">SHA-256</a></p></section>':'';
 return '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Yoga Offline AI</title><style>body{font:18px Arial,sans-serif;line-height:1.5;background:#12202a;color:#eef7ff;max-width:760px;margin:auto;padding:22px}a{color:#9ee5ff}.download{display:inline-block;background:#24697a;color:white;padding:12px 18px;border-radius:6px;text-decoration:none}section{background:#203542;padding:18px;margin:18px 0;border-radius:8px}h1{font-size:30px}h2{font-size:23px}.small{font-size:15px;color:#cedce4}</style></head><body><h1>Yoga Offline AI</h1><p>General chat and coding in one prompt. Download once and run locally, without an account, Internet connection or GPU.</p>'+(dual?'<p class="small">Your browser will try to download the complete package automatically. If prompted, allow the download. If it does not start, use the download button below.</p>':'')+card(dual,'Complete Yoga 0.7','Includes both models, the Windows 7 runtime, shared chat interface and offline C++ reference. Choose General chat or Coding in the same conversation. One model loads at a time. Requires Windows 7 SP1 64-bit or later; about 8 GB RAM recommended.')+'<p>Extract the entire ZIP. Open <b>Start Yoga.cmd</b>, keep its window open, then open <b>Open Yoga.url</b>. Switch models using <b>Reply using</b>. Close the server with Ctrl+C.</p><p class="small">See the <a href="/yoga/verification.json">test results and limits</a>. The destination PC still needs its first launch; managed policies, its browser and specific hardware can differ. These small models make mistakes; verify important answers.</p><details><summary>Previous downloads and runtime repair</summary>'+card(friend,'General chat only, version 0.6','Previous smaller download containing only the general model. Launch with Start General AI.cmd.')+card(patch,'Version 0.6 runtime repair','For the original coding package: extract into the existing Yoga folder.')+'<p><a href="/yoga/Yoga-v0.5.zip">Original coding package and reference (1.19 GB)</a>; apply the runtime repair on Windows 7.</p></details>'+(dual?'<script>(function(){var link=document.getElementById(\'complete-download\');if(link)link.click();})();</script>':'')+'</body></html>';
}
export default {async fetch(request,env){
 const url=new URL(request.url);
 if(!['GET','HEAD'].includes(request.method))return new Response('Method not allowed',{status:405,headers:{Allow:'GET, HEAD'}});
 const releases=[OLD,...JSON.parse(env.RELEASES||'[]')];
 if(url.pathname==='/yoga'||url.pathname==='/yoga/'){
  return new Response(request.method==='HEAD'?null:landing(releases),{headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'none'; script-src 'sha256-PGP18kNriZGPxp7JjgJSTxhME0Rj4r+QP6/8QA3FaDM='; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'"}});
 }
 if(url.pathname==='/yoga/release.json')return Response.json({name:'Yoga',version:'0.7',platform:'Windows 7 SP1 x64 and later',releases:releases.map(({key,...rest})=>rest)});
 if(url.pathname==='/yoga/verification.json')return Response.json(JSON.parse(env.VERIFICATION||'null'));
 let pathname=url.pathname;
 if(pathname==='/yoga/Yoga.zip.sha256')return new Response(request.method==='HEAD'?null:OLD.sha256+'  Yoga.zip\n',{headers:{'Content-Type':'text/plain; charset=utf-8'}});
 const checksum=pathname.endsWith('.sha256');if(checksum)pathname=pathname.slice(0,-7);
 const release=releases.find(x=>x.path===pathname);
 if(!release)return new Response('Not found',{status:404});
 if(checksum)return new Response(request.method==='HEAD'?null:release.sha256+'  '+release.name+'\n',{headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'public, max-age=300'}});
 const meta=await env.FILES.head(release.key);
 if(!meta||meta.size!==release.bytes)return new Response('Release not ready',{status:503,headers:{'Cache-Control':'no-store'}});
 const headers=new Headers({'Content-Type':'application/zip','Content-Disposition':'attachment; filename="'+release.name+'"','Accept-Ranges':'bytes',ETag:meta.httpEtag,'Last-Modified':meta.uploaded.toUTCString(),'Cache-Control':'public, max-age=31536000, immutable','X-Content-Type-Options':'nosniff','X-Checksum-SHA256':release.sha256});
 const none=request.headers.get('If-None-Match'),modified=request.headers.get('If-Modified-Since'),timestamp=Math.floor(meta.uploaded.getTime()/1000)*1000;
 if(none?none.split(',').some(x=>x.trim()==='*'||x.trim().replace(/^W\//,'')===meta.httpEtag):modified&&Date.parse(modified)>=timestamp)return new Response(null,{status:304,headers});
 let range=null;
 if(request.method==='GET'){const ir=request.headers.get('If-Range');if(!ir||ir===meta.httpEtag||Date.parse(ir)>=timestamp)range=selectRange(request.headers.get('Range'),meta.size);}
 if(range===false){headers.set('Content-Range','bytes */'+meta.size);return new Response(null,{status:416,headers});}
 headers.set('Content-Length',String(range?range.length:meta.size));
 if(range)headers.set('Content-Range','bytes '+range.offset+'-'+(range.offset+range.length-1)+'/'+meta.size);
 if(request.method==='HEAD')return new Response(null,{headers});
 const object=await env.FILES.get(release.key,range?{range}:undefined);
 if(!object)return new Response('Not found',{status:404});
 return new Response(object.body,{status:range?206:200,headers});
}};