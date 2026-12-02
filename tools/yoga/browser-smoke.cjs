const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const {pathToFileURL} = require('url');
const root = path.resolve(process.argv[2]);
const server = spawn(path.join(root, 'runtime', 'yoga-server.exe'), [
 '--model', path.join(root, 'models', 'qwen2.5-coder-1.5b-instruct-q4_k_m.gguf'),
 '--host','127.0.0.1','--port','18082','--ctx-size','4096','--parallel','1','--n-gpu-layers','0',
 '--offline','--ui-config-file',path.join(root, 'ui-defaults.json'),'--alias','Yoga','--threads','4'
],{stdio:'ignore'});
(async () => {
 let browser;
 try {
  for(let i=0;i<60;i++) {
   try {const r=await fetch('http://127.0.0.1:18082/health');if(r.ok)break;}catch{}
   await new Promise(r=>setTimeout(r,500));
  }
  browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true});
  const context=await browser.newContext({serviceWorkers:'block'});
  const page=await context.newPage();
  const blocked=[];const errors=[];
  await context.route('**/*',route=>{
   const url=route.request().url();
   if(url.startsWith('http://127.0.0.1:18082/')||url.startsWith(pathToFileURL(root).href)||url.startsWith('data:')||url.startsWith('blob:'))return route.continue();
   blocked.push(url);return route.abort();
  });
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:18082/',{waitUntil:'networkidle'});
  await page.screenshot({path:'yoga-browser-initial.png',fullPage:true});
  fs.writeFileSync('browser-initial.json',JSON.stringify({body:await page.locator('body').innerText(),errors,blocked},null,2));
  const input = page.locator('[contenteditable="true"][role="textbox"]').first();
  await input.fill('Reply with ONLY the word READY.');
  await input.press('Enter');
  await page.getByText(/^READY[.!]?$/).last().waitFor({timeout:60000});
  await page.screenshot({path:'yoga-browser-smoke.png',fullPage:true});
  const text=await page.locator('body').innerText();
  const reference = await context.newPage();
  reference.on('pageerror',e=>errors.push(e.message));
  await reference.goto(pathToFileURL(path.join(root,'reference','reference','en','index.html')).href);
  const referenceText = await reference.locator('body').innerText();
  if(!referenceText.includes('C++'))throw new Error('Offline reference did not render');
  await reference.screenshot({path:'yoga-reference-smoke.png',fullPage:true});
  if(blocked.length)throw new Error('Package attempted external requests: '+blocked.join(', '));
  const report={status:'passed',title:await page.title(),blockedExternalRequests:blocked,pageErrors:errors,body:text.slice(-4000)};
  fs.writeFileSync('browser-smoke.json',JSON.stringify(report,null,2));
  console.log(JSON.stringify(report));
  if(errors.length)throw new Error('Browser JavaScript errors');
 } finally {if(browser)await browser.close();if(process.platform==='win32')spawnSync('taskkill',['/PID',String(server.pid),'/T','/F']);else server.kill();}
})().catch(e=>{console.error(e);process.exitCode=1});
