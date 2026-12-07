/* Node VM/DOM/canvas stub check only. This is not a real browser render test. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const filename=process.argv[2];if(!filename)throw Error('Usage: node tools/check_curve8_preview.cjs FILE.html');
const html=fs.readFileSync(filename,'utf8'),match=html.match(/<script>([\s\S]*?)<\/script>/);
assert(match,'inline script missing');const draws=[];
const ctx=new Proxy({stroke(){draws.push(this.strokeStyle)}},{get(target,key){return key in target?target[key]:()=>{}},set(target,key,value){target[key]=value;return true}});
const elements=new Map();function element(id){if(!elements.has(id))elements.set(id,{value:'',textContent:'',className:'',clientWidth:900,clientHeight:470,children:[],add(o){this.children.push(o)},addEventListener(){},getContext(){return ctx},setPointerCapture(){}});return elements.get(id)}
const window={devicePixelRatio:1,addEventListener(){}};
const sandbox={window,document:{getElementById:element,createElement:()=>({})},setInterval(){},console};
vm.createContext(sandbox);vm.runInContext(match[1],sandbox,{timeout:10000});
const api=window.Curve8View;assert(api&&api.payload);let accepted=0,rejected=0;
for(let i=0;i<api.payload.scenes.length;i++){
 api.setScene(i);const scene=api.payload.scenes[i];
 assert(element('mode').textContent.startsWith(scene.mode));
 for(let j=0;j<scene.results.length;j++){
  draws.length=0;api.setIndex(j);const r=scene.results[j],teal=draws.filter(c=>c==='#087e8b').length;
  if(r.status==='OK'){assert.equal(teal,1,'valid curve must render');accepted++}
  else {assert.equal(teal,0,'rejected frame must not draw a previous reconstruction');assert.equal(r.points_m.length,0);rejected++}
 }
}
console.log(JSON.stringify({status:'PASS_NODE_VM_ONLY',mode:api.payload.mode,scenes:api.payload.scenes.length,accepted,rejected,limitation:'DOM/canvas stubs; real browser layout and interactivity not verified'}));
