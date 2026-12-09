const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 try {
  const page=await browser.newPage();
  const errors=[],external=[],sent=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/*',route=>{
   const u=new URL(route.request().url());
   if(u.hostname!=='127.0.0.1'){external.push(u.href);return route.abort();}
   if(u.pathname==='/v1/chat/completions')sent.push(route.request().postDataJSON());
   return route.continue();
  });
  await page.goto(process.argv[2],{waitUntil:'networkidle'});
  await page.waitForFunction(()=>!document.getElementById('send').disabled);
  for(const [model,prompt] of [['General','Reply only READY.'],['Coding','Reply only CODE.'],['General','Reply only BACK.']]){
   await page.locator('#model').selectOption(model);
   await page.locator('#prompt').fill(prompt);
   await page.locator('#send').click();
   await page.waitForFunction(()=>!document.getElementById('send').disabled,{},{timeout:180000});
   assert.equal(sent.at(-1).model,model);
  }
  assert.deepEqual(sent.map(r=>r.messages.length),[2,4,6]);
  assert.equal(await page.locator('.message').count(),6);
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  await page.locator('#clear').click();
  assert.equal(await page.locator('.message').count(),0);
  console.log('PASS: real browser, both models, shared history, clear, no external requests');
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
