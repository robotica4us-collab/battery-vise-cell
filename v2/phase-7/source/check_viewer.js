// Test interactions on the shipped document and its embedded mesh using an in-memory canvas.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(__dirname+'/../DX6-V2-Phase7-Viewer.html','utf-8');
let controller=html.split('<script>')[1].split('</script>')[0],canvasData,rq=null;
const newEl=()=>({style:{},setAttribute(k,v){this[k]=v},addEventListener(k,v){this[k]=v},getContext(){return{putImageData(d){canvasData=d}}},getBoundingClientRect(){return{width:380,height:334,top:0,left:0}},setPointerCapture(){}});
let els={};for(let r of html.matchAll(/\bid="([a-zA-Z]+)"/g))els[r[1]]=newEl();
els.data.textContent=html.split('type="application/json">')[1].split('</script>')[0];
const nav=[...Array(6)].map(newEl);
let sandbox={console,document:{getElementById:id=>els[id],querySelectorAll:()=>nav},window:newEl(),requestAnimationFrame:fn=>{rq=fn;return 2},devicePixelRatio:1,clearTimeout(){},setTimeout(){},ImageData:class {constructor(a,w,h){this.w=w;this.h=h;this.rgba=a}}};
function flush(){if(rq){let f=rq;rq=null;f()}assert(canvasData.rgba.length===380*334*4);assert(canvasData.rgba.some(x=>x===255))}
vm.runInNewContext(controller,sandbox,{timeout:10000});flush()
for(let i=0;i<6;i++){nav[i].onclick();flush();assert.strictEqual(nav[i]['aria-pressed'],'true');els.view.onkeydown({key:'ArrowLeft',preventDefault(){}});flush();els.plus.onclick();flush();els.minus.onclick();flush()}
for(let i=0;i<6;i++){
 nav[i].onclick();flush()
 if(process.argv.includes('--preview'))fs.writeFileSync('view'+i+'.raw',Buffer.from(canvasData.rgba))
 if(i>2)continue
 for(let k of ['home','clear','stop','contact','aligned','lift']){
  els[k].onclick();flush()
  assert.equal(els[k]['aria-pressed'],'true')
  if(i===2&&k==='contact')assert.equal(els.value.textContent,'2.80 mm')
  if(i===2&&k==='stop')assert.equal(els.value.textContent,'3.20 mm')
 }
 for(let v of [0,3,12,14,24,38,41,42,44,46,50,54,61,68,75,83,100]){els.exp.value=v;els.exp.oninput();flush()}
 assert.equal(els.pct.textContent,'Lift 15.0 mm')
}
nav[0].onclick();flush();els.fast.checked=false;els.fast.onchange();flush();els.pack.checked=false;els.pack.onchange();flush()
assert.equal(els.energy.textContent,'81.10 s')
for(let [s,value] of [[5,'69.58 s'],[15,'30.25 s'],[2,'81.10 s']]){els.time.value=s;els.time.oninput();assert.equal(els.energy.textContent,value)}
els.add.checked=false;els.add.onchange();assert.equal(els.energy.textContent,'103.54 s')
console.log('Passed 6 views, 51 intermediate poses, 18 presets, visibility, navigation and energy checks.')
