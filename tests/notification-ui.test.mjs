import test from "node:test";
import assert from "node:assert/strict";

// Adapter-only DOM harness; real keyboard/disabled-control behavior is tested in Chrome.
function documentHarness(){
 const doc={activeElement:null};
 doc.createElement=()=>({
  children:[],textContent:"",disabled:false,listeners:new Map(),
  append(...children){this.children.push(...children);},
  replaceChildren(){this.children=[];},
  addEventListener(type,listener){this.listeners.set(type,listener);},
  focus(){doc.activeElement=this;}
 });
 const fields=Object.fromEntries(["notices","status","reset"].map(id=>[id,doc.createElement()]));
 doc.getElementById=id=>{assert(id in fields);return fields[id];};
 const buttons=()=>fields.notices.children.flatMap(li=>li.children[2].children);
 const button=label=>{const found=buttons().find(b=>b.textContent===label);assert(found);return found;};
 return {doc,fields,buttons,button};
}

test("notification UI explains the action limit, retains counts and recovers by reset",async()=>{
 const previous=globalThis.document;
 const ui=documentHarness();globalThis.document=ui.doc;
 try{
  await import("../src/notification-ui.mjs?limit-recovery");
  assert.match(ui.fields.status.textContent,/3 visible/);
  for(let n=0;n<99;n++){
   const action=ui.button((n%2?"Restore":"Snooze visually")+" · sample-info");
   assert.equal(action.disabled,false);
   action.listeners.get("click")();
  }
  const last=ui.button("Restore · sample-info");
  assert.equal(last.disabled,false);
  assert.doesNotMatch(ui.fields.status.textContent,/limit reached/i);
  last.listeners.get("click")();
  assert.match(ui.fields.status.textContent,/3 visible · 0 snoozed · 0 dismissed/);
  assert.match(ui.fields.status.textContent,/100-action limit reached/);
  assert.match(ui.fields.status.textContent,/Reset fictional inbox/);
  assert(ui.buttons().every(b=>b.disabled));
  assert.equal(ui.fields.reset.disabled,false);
  assert.equal(ui.doc.activeElement,ui.fields.status);
  const summary=ui.fields.status.textContent;
  // Even a retained listener cannot update or throw past the model's bound.
  assert.doesNotThrow(()=>last.listeners.get("click")());
  assert.equal(ui.fields.status.textContent,summary);
  ui.fields.reset.listeners.get("click")();
  assert.match(ui.fields.status.textContent,/3 visible/);
  assert.doesNotMatch(ui.fields.status.textContent,/limit reached/i);
  assert.equal(ui.doc.activeElement,ui.fields.reset);
  const next=ui.button("Dismiss · sample-alert");
  assert.equal(next.disabled,false);
  next.listeners.get("click")();
  assert.match(ui.fields.status.textContent,/2 visible · 0 snoozed · 1 dismissed/);
 }finally{globalThis.document=previous;}
});
