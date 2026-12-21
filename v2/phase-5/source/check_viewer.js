// Test interactions on the shipped document and its embedded mesh using an in-memory canvas.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('DX6-V2-Phase5-Viewer.html','utf-8');
let controller=html.split('<script>')[1].split('</script>')[0],canvasData,rq=null;
const newEl=()=>({style:{},setAttribute(k,v){this[k]=v},addEventListener(k,v){this[k]=v},getContext(){return{putImageData(d){canvasData=d}}},getBoundingClientRect(){return{width:380,height:334,top:0,left:0}},setPointerCapture(){}});
let els={};for(let r of html.matchAll(/\bid="([a-zA-Z]+)"/g))els[r[1]]=newEl();
els.data.textContent=html.split('type="application/json">')[1].split('</script>')[0];
const nav=[...Array(6)].map(newEl);
let sandbox={console,document:{getElementById:id=>els[id],querySelectorAll:()=>nav},window:newEl(),requestAnimationFrame:fn=>{rq=fn;return 2},devicePixelRatio:1,clearTimeout(){},setTimeout(){},ImageData:class {constructor(a,w,h){this.w=w;this.h=h;this.rgba=a}}};
function flush(){if(rq){let f=rq;rq=null;f()}assert(canvasData.rgba.length===380*334*4);assert(canvasData.rgba.some(x=>x===255))}
vm.runInNewContext(controller,sandbox,{timeout:10000});flush()
for(let i=0;i<6;i++){nav[i].onclick();flush();assert.strictEqual(nav[i]['aria-pressed'],'true');els.view.onkeydown({key:'ArrowLeft',preventDefault(){}});flush();els.plus.onclick();flush();els.minus.onclick();flush()}

for(let i of [0,1]){
 nav[i].onclick();flush();
 for(let v of [0,5,10,25,50,60,80,100]){els.exp.value=v;els.exp.oninput();flush()}
 assert.equal(els.pct.textContent,'Lift 80.0 mm');
 for(let id of ['atLock','atPins','atSlide','atLift']){els[id].onclick();flush()}
}
nav[0].onclick();flush();els.fast.checked=false;els.fast.onchange();flush();els.pack.checked=false;els.pack.onchange();flush();
nav[3].onclick();flush();els.view.onpointerdown({clientX:145,clientY:179,pointerId:2});els.view.onpointerup({clientX:145,clientY:179,pointerId:2});flush();
console.log('Passed • Six views, rotation, zoom, release stages, visibility and picking.',els.readout.textContent);
