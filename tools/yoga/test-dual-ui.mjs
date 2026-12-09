import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync(new URL('./legacy-ui/index.html',import.meta.url),'utf8');
const script=/<script>([\s\S]*?)<\/script>/.exec(html)[1];
function setup(models=['General','Coding']){
 class Element{
  constructor(){this.children=[];this.value='';this.disabled=false;this.parentNode=null;}
  appendChild(x){x.parentNode=this;this.children.push(x);return x;}
  removeChild(x){this.children.splice(this.children.indexOf(x),1);x.parentNode=null;}
  set innerHTML(v){assert.equal(v,'');this.children=[];}
  focus(){}
 }
 const nodes={};for(const id of ['prompt','send','clear','chat','status','model'])nodes[id]=new Element();
 nodes.model.value='General';nodes.send.disabled=nodes.model.disabled=true;
 const calls=[];
 class XHR{
  open(method,url){this.method=method;this.url=url;}
  setRequestHeader(){}
  send(body){this.body=body;calls.push(this);if(this.url==='/v1/models')this.respond(200,{data:models.map(id=>({id}))});}
  respond(status,data){this.status=status;this.responseText=JSON.stringify(data);this.readyState=4;this.onreadystatechange();}
 }
 const document={getElementById:id=>nodes[id],createElement:()=>new Element(),createTextNode:text=>({text})};
 vm.runInNewContext(script,{document,XMLHttpRequest:XHR});
 return {nodes,calls};
}
function response(xhr,text){xhr.respond(200,{choices:[{message:{content:text}}]});}
test('switching models preserves shared conversation and selects the correct model',()=>{
 const {nodes:n,calls}=setup();assert.equal(n.send.disabled,false);
 n.prompt.value='Remember the number 7.';n.send.onclick();let req=calls.at(-1);let body=JSON.parse(req.body);
 assert.equal(body.model,'General');assert.equal(n.model.disabled,true);response(req,'I will remember 7.');
 n.model.value='Coding';n.model.onchange();n.prompt.value='Print that number in C++.';n.send.onclick();req=calls.at(-1);body=JSON.parse(req.body);
 assert.equal(body.model,'Coding');assert.match(body.messages[0].content,/C\+\+/);
 assert.deepEqual(body.messages.slice(1),[{role:'user',content:'Remember the number 7.'},{role:'assistant',content:'I will remember 7.'},{role:'user',content:'Print that number in C++.'}]);
 response(req,'std::cout << 7;');assert.equal(n.model.disabled,false);assert.equal(n.chat.children.length,4);
});
test('failed response restores text and avoids a duplicate user turn when retried',()=>{
 const {nodes:n,calls}=setup();n.prompt.value='A question';n.send.onclick();const req=calls.at(-1);req.respond(500,{error:'failed'});req.onerror();
 assert.equal(n.prompt.value,'A question');assert.equal(n.chat.children.length,0);assert.equal(n.send.disabled,false);
 n.send.onclick();const body=JSON.parse(calls.at(-1).body);assert.equal(body.messages.length,2);assert.equal(n.chat.children.length,1);
});
test('new chat clears both displayed turns and the next request history',()=>{
 const {nodes:n,calls}=setup();n.prompt.value='Old';n.send.onclick();response(calls.at(-1),'Old reply');n.clear.onclick();assert.equal(n.chat.children.length,0);
 n.prompt.value='New';n.send.onclick();assert.equal(JSON.parse(calls.at(-1).body).messages.length,2);
});
test('missing model disables generation instead of sending to the wrong model',()=>{
 const {nodes:n}=setup(['General']);assert.equal(n.send.disabled,true);assert.equal(n.model.disabled,true);
 assert.match(n.status.children[0].text,/Both model files/);
});
