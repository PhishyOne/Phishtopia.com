import test from 'node:test';
import assert from 'node:assert/strict';
import worker,{selectRange} from './download-worker-v07.mjs';
const data=new TextEncoder().encode('0123456789');
const release={kind:'dual',path:'/yoga/friend.zip',key:'test/friend.zip',bytes:10,name:'friend.zip',sha256:'f'.repeat(64)};
const env={RELEASES:JSON.stringify([release]),FILES:{
 head:async key=>({size:key===release.key?10:1194054742,httpEtag:'"version-1"',uploaded:new Date('2026-12-02T12:00:00Z')}),
 get:async(key,opt)=>({body:opt?.range?data.slice(opt.range.offset,opt.range.offset+opt.range.length):data})
}};
const req=(headers={},method='GET',path=release.path)=>new Request('https://example.com'+path,{method,headers});
test('range parser checks suffix, clamp and invalid offsets',()=>{
 assert.deepEqual(selectRange('bytes=3-',10),{offset:3,length:7});
 assert.deepEqual(selectRange('bytes=-3',10),{offset:7,length:3});
 assert.deepEqual(selectRange('bytes=2-99',10),{offset:2,length:8});
 assert.equal(selectRange('bytes=10-',10),false);assert.equal(selectRange('bytes=-0',10),false);
 assert.equal(selectRange('bytes=4-2',10),false);
});
test('friend download resumption returns exact bytes',async()=>{
 const r=await worker.fetch(req({Range:'bytes=3-6'}),env);
 assert.equal(r.status,206);assert.equal(await r.text(),'3456');
 assert.equal(r.headers.get('Content-Range'),'bytes 3-6/10');
 assert.equal(r.headers.get('X-Checksum-SHA256'),release.sha256);
});
test('stale and matching If-Range',async()=>{
 let r=await worker.fetch(req({Range:'bytes=3-','If-Range':'"old"'}),env);
 assert.equal(r.status,200);assert.equal(await r.text(),'0123456789');
 r=await worker.fetch(req({Range:'bytes=3-','If-Range':'"version-1"'}),env);
 assert.equal(r.status,206);assert.equal(await r.text(),'3456789');
});
test('conditional and HEAD downloads preserve validators',async()=>{
 assert.equal((await worker.fetch(req({'If-None-Match':'W/"version-1"'}),env)).status,304);
 const r=await worker.fetch(req({Range:'bytes=1-2'},'HEAD'),env);
 assert.equal(r.status,200);assert.equal(r.headers.get('Content-Length'),'10');assert.equal(await r.text(),'');
});
test('invalid range and unknown paths fail correctly',async()=>{
 const r=await worker.fetch(req({Range:'bytes=100-'}),env);assert.equal(r.status,416);assert.equal(r.headers.get('Content-Range'),'bytes */10');
 assert.equal((await worker.fetch(req({},'GET','/yoga/nope'),env)).status,404);
 assert.equal((await worker.fetch(req({},'PUT'),env)).status,405);
});
test('landing exposes both models download without login',async()=>{
 const r=await worker.fetch(req({},'GET','/yoga'),env);
 assert.equal(r.status,200);const html=await r.text();assert.ok(html.includes('href="/yoga/friend.zip"'));assert.ok(html.includes('Windows 7'));
});
test('old download retains immutable checksum and size',async()=>{
 const r=await worker.fetch(req({},'HEAD','/yoga/Yoga-v0.5.zip'),env);
 assert.equal(r.status,200);assert.equal(r.headers.get('Content-Length'),'1194054742');assert.equal(r.headers.get('X-Checksum-SHA256'),'cac582399cc9d20e3acb068adea910c842008832e769e6797dc7047a8bd5b1d1');
});
test('new checksum route and manifest match exact release',async()=>{
 assert.equal(await (await worker.fetch(req({},'GET',release.path+'.sha256'),env)).text(),release.sha256+'  friend.zip\n');
 const r=await worker.fetch(req({},'GET','/yoga/release.json'),env);assert.equal((await r.json()).releases[1].bytes,10);
});
test('missing or wrong object size cannot publish broken download',async()=>{
 assert.equal((await worker.fetch(req(),{...env,FILES:{head:async()=>null}})).status,503);
 assert.equal((await worker.fetch(req(),{...env,FILES:{head:async()=>({size:11})}})).status,503);
});

test('release version and verification receipt are published accurately',async()=>{
 const receipt={native_windows_7:{environment:'WinPE 6.1.7601',pass:true},full_windows_7_desktop:false};
 const e={...env,VERIFICATION:JSON.stringify(receipt)};
 const r=await worker.fetch(req({},'GET','/yoga/verification.json'),e);
 assert.deepEqual(await r.json(),receipt);
 const manifest=await (await worker.fetch(req({},'GET','/yoga/release.json'),e)).json();
 assert.equal(manifest.version,'0.7');
});
