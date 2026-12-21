// Test interactions on the shipped document and its embedded mesh using an in-memory canvas.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(__dirname+'/../DX6-V2-Phase8-Viewer.html','utf-8');
let controller=html.split('<script>')[1].split('</script>')[0],canvasData,rq=null;
const newEl=()=>({style:{},setAttribute(k,v){this[k]=v},addEventListener(k,v){this[k]=v},getContext(){return{putImageData(d){canvasData=d}}},getBoundingClientRect(){return{width:380,height:334,top:0,left:0}},setPointerCapture(){}});
let els={};for(let r of html.matchAll(/\bid="([a-zA-Z]+)"/g))els[r[1]]=newEl();
els.data.textContent=html.split('type="application/json">')[1].split('</script>')[0];
const nav=[...Array(6)].map(newEl);
let sandbox={console,document:{getElementById:id=>els[id],querySelectorAll:()=>nav},window:newEl(),requestAnimationFrame:fn=>{rq=fn;return 2},devicePixelRatio:1,clearTimeout(){},setTimeout(){},ImageData:class {constructor(a,w,h){this.w=w;this.h=h;this.rgba=a}}};
function flush(){if(rq){let f=rq;rq=null;f()}assert(canvasData.rgba.length===380*334*4);assert(canvasData.rgba.some(x=>x===255))}
els.length.value="17.6";els.drag.value="0.03";els.seat.checked=true
vm.runInNewContext(controller,sandbox,{timeout:10000});flush()
for(let i=0;i<6;i++){nav[i].onclick();flush();assert.strictEqual(nav[i]['aria-pressed'],'true');els.view.onkeydown({key:'ArrowLeft',preventDefault(){}});flush();els.plus.onclick();flush();els.minus.onclick();flush()}
for(let i=0;i<6;i++){
 nav[i].onclick();flush()
 if(process.argv.includes('--preview'))fs.writeFileSync('view'+i+'.raw',Buffer.from(canvasData.rgba))
 for(let k of ['up','touch','down']){
  els[k].onclick();flush();assert.equal(els[k]['aria-pressed'],'true')
  if(i===0&&k==='touch')assert.equal(els.value.textContent,'0.00 mm')
  if(i>=4&&k==='down')assert.equal(els.value.textContent,'2.00 mm')
 }
 for(let a of [0,.02,.1,.18,.5,.7,.9,.99,1]){els.exp.value=Math.round(els.exp.max*a);els.exp.oninput();flush()}
}
assert.equal(els.net.textContent,'+0.081 N')
els.seat.checked=false;els.seat.oninput();assert.equal(els.net.textContent,'-0.049 N')
els.seat.checked=true;els.length.value=20;els.length.oninput();assert.equal(els.pull.textContent,'0.909 N')
els.drag.value=.12;els.drag.oninput();assert.equal(els.pull.textContent,'1.044 N')
console.log('Verified 6 views, 18 presets, 54 intermediate poses, navigation and force model.')
