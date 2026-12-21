<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DX6 V2 • Captive slide review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f8f9;color:#173549;font:15px/1.45 system-ui,-apple-system,sans-serif}main{max-width:1180px;margin:auto;padding:22px 28px}
header,.line,.dock,nav,.detail{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header{justify-content:space-between;margin-bottom:14px}
.kicker,aside,.micro{font-size:11px;font-weight:750;letter-spacing:.1em;color:#00675c;text-transform:uppercase}
h1{font-size:clamp(22px,3.8vw,32px);margin:2px 0;line-height:1.15;letter-spacing:-.035em}
aside{color:#8b3a0d;background:#fff0e0;border:1px solid #e6c9ae;padding:7px 10px;border-radius:7px}
button{color:#204052;font-size:14px;min-height:38px;font-weight:620;cursor:pointer;background:white;border:1px solid #b6c9d0;border-radius:8px;padding:7px 14px;font-family:inherit;touch-action:manipulation}
button:hover{border-color:#00675c}button[aria-pressed=true]{background:#144258;border-color:#144258;color:white}
button:focus-visible,input:focus-visible{outline:3px solid #e79226}nav{gap:7px}
.stage{position:relative;height:clamp(310px,52vh,680px);border-radius:12px;margin:14px 0 10px;background:radial-gradient(ellipse at 44% 32%,#fff 10%,#e4edf0 100%);border:1px solid #c9dade;overflow:hidden}
canvas{display:block;width:100%;height:100%;touch-action:none;cursor:grab}canvas:active{cursor:grabbing}
#readout,.instr{position:absolute;left:16px;pointer-events:none;color:#3e5c68;font-size:12px;background:#fafdfeea;border-radius:6px;padding:4px 9px}
#readout{top:10px;font-weight:650}.instr{bottom:10px}.zoom{position:absolute;right:10px;bottom:10px;display:flex;gap:4px}.zoom button{padding:6px 10px;line-height:1.1}
.dock{justify-content:space-between;padding:6px 2px 13px;border-bottom:1px solid #c4d6db}.dock label{display:flex;align-items:center;gap:6px;cursor:pointer}
input{accent-color:#007669}input[type=checkbox]{height:18px;width:18px}input[type=range]{width:clamp(128px,24vw,340px)}
output{min-width:48px;text-align:right;font-variant-numeric:tabular-nums}.line{gap:14px}
.detail{align-items:flex-start;flex-wrap:nowrap;gap:22px;padding:12px 0}.info{flex:1}.info h2{font-size:19px;margin:0 0 4px;letter-spacing:-.02em}.info p{margin:0;max-width:68ch;color:#45606f}
.fact{padding-left:16px;min-width:215px;border-left:3px solid #17847a}.fact strong{display:block;font-size:20px;letter-spacing:-.02em}
footer{font-size:12px;color:#566e79;padding:9px 0;border-top:1px solid #d5dfe3}.sw{display:inline-block;background:#0b9087;height:10px;width:10px;border-radius:3px;margin-right:4px}noscript{color:#913a11}
@media(max-width:670px){main{padding:12px}header{gap:8px}aside{font-size:9px}nav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}button{font-size:13px;padding:6px 4px}
.stage{margin-top:9px;height:clamp(290px,44svh,460px)}.line{gap:7px;font-size:13px}.dock{gap:6px}.detail{display:grid;gap:12px}.fact{padding-left:10px}.instr{bottom:10px;left:6px;font-size:10px;padding:3px}.zoom{bottom:5px;right:5px}.zoom button{min-height:33px;padding:5px 8px}#readout{font-size:11px;top:7px;left:7px}.info p{font-size:14px}.kicker{font-size:10px}.dock label input[type=range]{width:43vw}}
@media(max-width:365px){.instr{display:none}}
@media(max-width:570px){#steps{display:grid;grid-template-columns:1fr 1fr;gap:5px}.dock label input[type=range]{width:29vw}.line{width:100%}.stage{height:clamp(280px,37svh,400px)}nav button{font-size:12px}}
</style>
<main>
<header><div><div class="kicker">Battery vise cell &nbsp; / &nbsp; Phase 05 &nbsp; · &nbsp; Rev E</div><h1>One slide, two capture points</h1></div><aside>Design review only &nbsp; · &nbsp; 21 Dec 2026</aside></header>
<nav aria-label="Model views"><button>Assembly</button><button>Latch only</button><button>Dock</button><button>Underside</button><button>Missing stud</button><button>Stuck down</button></nav>
<noscript>Download this file and open in a browser with JavaScript enabled, or use the Phase 5 PDF for still views.</noscript>
<div class="stage">
<canvas aria-label="3D model. Drag to rotate or use the arrow keys. Use plus or minus to zoom. Tap a part to identify it." tabindex="0" id="view"></canvas>
<span id="readout" aria-live="polite">Preparing the assembly…</span>
<div class="instr">Drag to rotate &nbsp; · &nbsp; Tap a part to identify</div>
<div class="zoom"><button id="minus" aria-label="Zoom out">−</button><button id="plus" aria-label="Zoom in">+</button><button id="reset">Reset</button></div>
</div>
<div class="dock">
<label style="flex:1">Motion <input type="range" id="exp" min="0" max="100" value="0" style="min-width:75px;flex:1" aria-label="Simulated release sequence"><output id="pct">Captured</output></label>
<div class="line"><label><input type="checkbox" id="pack" checked>Lid</label><label><input type="checkbox" id="fast" checked>Hardware</label></div></div>
<div class="dock" id="steps"><button id="atLock">Captured</button><button id="atPins">Pins clear</button><button id="atSlide">Aligned</button><button id="atLift">Lifted</button></div>
<section class="detail"><div class="info"><h2 id="title"></h2><p id="desc"></p></div><div class="fact"><div id="label" class="micro"></div><strong id="value"></strong><div id="note"></div></div></section>
<footer><span class="sw"></span>Teal shows the tray and followers. Gold is the translating plate. Red pins represent independent mechanical blocks. This is a dry geometry study. No live release, electrical proof or cutting authorization.</footer>
</main>
<script id="data" type="application/json">__MESH__</script>
<script>
'use strict';
// Orthographic software rasterizer. All geometry is embedded for use offline.
const poses=[
[.93,1.56,1.16,'Controlled vertical exchange','The example assumes a stopped machine, confirmed retention and proven energy isolation. Move the slider to withdraw two blocking pins, translate the plate, then lift the pack.','Added height','9 mm','Front projection stays 114.25 mm. Verify the swept envelope at both stations.'],
[.14,-1.04,1.69,'Both studs move through one plate','Look below the gold slide to see the two retaining heads. For this geometric example the red pins stay retracted during lift. Actual return springs and end sensing still need development.','Plate travel','11 mm','The heads can already pass near 9.51 mm in the ideal centered model.'],
[.36,-.89,1.95,'Stationary dock, empty','Raised teal followers fill the release holes. Four pilot contact locations sit beside the main connector. Real contact sequencing, seals and cable exits are unresolved.','Reset check','Two followers','Both sides must return after removal. A jam prevents acceptance.'],
[-.36,-.97,-1.60,'Cartridge underside','Two headed studs replace the knobs. Low lands catch the guide pins on a backwards approach. Inspect clearance for the slide and the two fixed guide screw heads.','Stud centers','162 mm','The battery stays inside the removable shell.'],
[.12,-.76,1.70,'Challenge A   /   One stud missing','The left stud is absent. Its raised teal follower stops the slide before capture. The view is near the geometric limit for a free follower. The opposite stud can still be seated.','Can the plate close?','Blocked','Check independent detection of each side and do not force a jammed slide.'],
[.12,-.76,1.70,'Challenge B   /   False lock','The same stud is missing, but now the follower is stuck down. The slide and both pins can appear locked. This is a hazardous failure. Reject the pack on independent stud evidence.','Can the plate close?','Yes, falsely','Position alone cannot authorize the power path.']
];
const moving=['case','lid','lidseal','lidscrew','battery','safety','plug','stud','pilottop'];
const latch=['slide','bolt','stud','rail','well','follower','housingbolt'];
const offsets={};
function motion(s){
 const n=s.stage;
 if(s.mode===4)return {x:9.15,z:0,b:3.2};
 if(s.mode===5)return {x:0,z:0,b:0};
 return {x:Math.min(11,Math.max(0,(n-10)*.275)),z:Math.max(0,(n-50)*1.6),b:Math.min(3.2,n*.32)};
}
function shift(o,s,m){
 if(o.g==='slide')return [m.x,0,0];
 if(o.g==='bolt')return [0,0,-m.b];
 if(o.g==='follower')return [0,0,s.mode===4&&o.name.endsWith('_1')?7.7:Math.min(7.7,m.z)];
 if(moving.includes(o.g))return [0,0,m.z];return zero;
}
const colors={housing:'8DAEC0',motor:'405464',cover:'365C73',hub:'DC9F4B',vise:'9EAAAF',pack:'0B9B8B'};
const zero=[0,0,0],rad=Math.PI/180,clip=(v,a,b)=>Math.max(a,Math.min(b,v));
function prepare(raw){
 return raw.map((q,k)=>{
  let xyz=Float32Array.from(q.xyz.flat()),view=new Float32Array(xyz.length),tri=Int32Array.from(q.tri.flat(),n=>3*n),nrm=new Float32Array(tri.length);
  for(let i=0;i<tri.length;i+=3){
   let a=tri[i],b=tri[i+1],c=tri[i+2],u=xyz[b]-xyz[a],v=xyz[b+1]-xyz[a+1],w=xyz[b+2]-xyz[a+2],d=xyz[c]-xyz[a],e=xyz[c+1]-xyz[a+1],f=xyz[c+2]-xyz[a+2];
   let x=v*f-w*e,y=w*d-u*f,z=u*e-v*d,r=1/(Math.sqrt(x*x+y*y+z*z)||1);
   nrm[i]=x*r;nrm[i+1]=y*r;nrm[i+2]=z*r;
  }
  let hex=parseInt(colors[q.group]||q.col,16);
  return {k,name:q.name,g:q.group,xyz,view,tri,nrm,r:hex>>16,b:hex&255,h:hex>>8&255,shift:offsets[q.group]||zero};
 });
}
function initial(mode){
 let [x,y,z]=poses[mode];return {mode,az:Math.atan2(y,x),el:Math.atan2(z,Math.hypot(x,y)),zoom:1,opening:9,stage:mode===2?100:0,pack:true,fast:true,px:0,py:0}
}
function shown(o,s){
 const g=o.g;
 if(s.mode>=4&&o.name==='L02_stud_1')return false;
 if([1,4,5].includes(s.mode))return latch.includes(g);
 if(!s.fast&&['lidscrew','lid_bolts','motor_mount','hub_mount','adjust'].includes(g))return false;
 if(!s.pack&&['lid','lidseal','lidscrew'].includes(g))return false;
 if(s.mode===2)return !moving.includes(g);
 if(s.mode===3)return moving.includes(g);
 return g!=='vise';
}
function buffer(w,h){return {w,h,depth:new Float32Array(w*h),ids:new Uint8Array(w*h),rgba:new Uint8ClampedArray(w*h*4)}}
function draw(objs,s,out){
 const {w,h,rgba,depth,ids}=out;
 rgba.fill(0);depth.fill(-1e9);ids.fill(0);
 const ca=Math.cos(s.az),sa=Math.sin(s.az),ce=Math.cos(s.el),se=Math.sin(s.el),act=objs.filter(o=>shown(o,s));
 let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
 for(let o of act){
  let a=o.xyz,v=o.view,t=shift(o,s,motion(s)),f=1;
  for(let i=0;i<a.length;i+=3){
   let x=a[i]+f*t[0],y=a[i+1]+f*t[1],z=a[i+2]+f*t[2],u=ca*x+sa*y;
   if(o.name==="CHECK_Moving_jaw_limit"&&y>-99){y-=(9-s.opening)*25.4;u=ca*x+sa*y}
   let X=v[i]=ca*y-sa*x,Y=v[i+1]=se*u-ce*z;
   v[i+2]=ce*u+se*z;if(X<x0)x0=X;if(X>x1)x1=X;if(Y<y0)y0=Y;if(Y>y1)y1=Y;
  }
 }
 let scale=Math.min(w*.91/(x1-x0),h*.76/(y1-y0))*s.zoom,mx=w*(.5+s.px)-scale*(x1+x0)/2,my=h*(.50+s.py)-scale*(y1+y0)/2;
 for(let o of act){
  let v=o.view,ix=o.tri,ns=o.nrm,id=o.k+1;
  for(let j=0;j<v.length;j+=3){v[j]=v[j]*scale+mx;v[j+1]=v[j+1]*scale+my}
  for(let j=0;j<ix.length;j+=3){
   let nx=ns[j],ny=ns[j+1],nz=ns[j+2],u=ca*nx+sa*ny,nf=ce*u+se*nz;
   if(nf<=0)continue;
   let a=ix[j],b=ix[j+1],c=ix[j+2],ax=v[a],ay=v[a+1],az=v[a+2],bx=v[b],by=v[b+1],cx=v[c],cy=v[c+1];
   let lo=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),hi=Math.min(w-1,Math.floor(Math.max(ax,bx,cx))),top=Math.max(0,Math.ceil(Math.min(ay,by,cy))),bot=Math.min(h-1,Math.floor(Math.max(ay,by,cy)));
   if(lo>hi||top>bot)continue;
   let bx1=bx-ax,by1=by-ay,cx1=cx-ax,cy1=cy-ay,det=bx1*cy1-by1*cx1;
   if(Math.abs(det)<1e-8)continue;
   let i00=cy1/det,i01=-cx1/det,i10=-by1/det,i11=bx1/det,bz=v[b+2]-az,cz=v[c+2]-az;
   let nr=ca*ny-sa*nx,nt=ce*nz-se*u,shine=Math.pow(Math.max(0,nf*.894+nt*.39-nr*.223),28)*68;
   let light=.54+.17*nz+.14*nf+.42*Math.max(0,-.49*nr+.69*nt+.53*nf)+.18*Math.max(0,.83*nr+.3*nt+.21*nf);
   let r=o.r*light+shine,g=o.h*light+shine,bcol=o.b*light+shine;
   for(let y=top;y<=bot;y++){
    let f=i00*(lo-ax)+i01*(y-ay),g1=i10*(lo-ax)+i11*(y-ay),idx=y*w+lo;
    for(let x=lo;x<=hi;x++,idx++,f+=i00,g1+=i10){
     if(f<-.000001||g1<-.000001||f+g1>1.000001)continue;
     let z=az+f*bz+g1*cz;
     if(z>depth[idx]){depth[idx]=z;ids[idx]=id;let t=idx*4;rgba[t]=r;rgba[t+1]=g;rgba[t+2]=bcol;rgba[t+3]=255}
    }
   }
  }
 }
 // Emphasize depth breaks and part boundaries.
 for(let y=1;y<h-1;y++)for(let i=y*w+1;i<(y+1)*w-1;i++){
  let id=ids[i];if(!id)continue;
  if(ids[i-1]!==id||ids[i-w]!==id||Math.abs(depth[i]-depth[i-1])*scale>4||Math.abs(depth[i]-depth[i-w])*scale>4){let k=i*4;rgba[k]*=.66;rgba[k+1]*=.70;rgba[k+2]*=.75}
 }
 return out;
}
// UI
const $=id=>document.getElementById(id),can=$('view'),ctx=can.getContext('2d'),nav=Array.from(document.querySelectorAll('nav button'));
const objs=prepare(JSON.parse($('data').textContent));
let s=initial(0),out,req=0,drag=null,pause=null,fast=false;
function paint(){
 let r=can.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,(fast?600:1600)/Math.max(r.width,r.height));
 let w=Math.max(1,Math.round(r.width*d)),h=Math.max(1,Math.round(r.height*d));
 if(!out||w!==out.w||h!==out.h){out=buffer(w,h);can.width=w;can.height=h}
 draw(objs,s,out);ctx.putImageData(new ImageData(out.rgba,w,h),0,0);
}
function refresh(quick=false){
 fast=quick;
 if(!req)req=requestAnimationFrame(()=>{req=0;paint()});
 clearTimeout(pause);
 if(quick)pause=setTimeout(()=>refresh(),170)
}
function hint(){ $('readout').textContent=objs.filter(o=>shown(o,s)).length+(objs.filter(o=>shown(o,s)).length===1?' visible solid   ·   ':' visible solids   ·   ')+Math.round(s.zoom*100)+'% view' }
function sync(){
 nav.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===s.mode)));
 for(let id of ['fast','pack']){$(id).disabled=[1,4,5].includes(s.mode)||(s.mode===2&&id==='pack');$(id).checked=s[id]}
 let m=motion(s);
 $('exp').disabled=s.mode>=2;$('exp').value=s.stage;
 $('pct').textContent=s.mode>=2?'Fixed view':s.stage===0?'Captured':s.stage<=10?'Pin drop '+m.b.toFixed(1)+' mm':s.stage<=50?'Slide '+m.x.toFixed(1)+' mm':'Lift '+m.z.toFixed(1)+' mm';
 for(const id of ['atLock','atPins','atSlide','atLift'])$(id).disabled=s.mode>=2;
 ['title','desc','label','value','note'].forEach((key,i)=>$(key).textContent=poses[s.mode][3+i]);
 hint();
}
function choose(i){s=initial(i);sync();refresh()}
nav.forEach((b,i)=>b.onclick=()=>choose(i));
for(let id of ['pack','fast'])$(id).onchange=()=>{s[id]=$(id).checked;sync();refresh()};
for(let [id,n] of Object.entries({atLock:0,atPins:10,atSlide:50,atLift:100}))$(id).onclick=()=>{s.stage=n;sync();refresh()};
$('exp').oninput=()=>{s.stage=Number($('exp').value);sync();refresh(true)};
$('exp').onchange=()=>refresh();
function zoom(n){s.zoom=clip(s.zoom*n,.6,5);if(s.zoom<=1){s.px=0;s.py=0}hint();refresh()}
function turn(x,y){s.az+=x;s.el=clip(s.el+y,-89.95*rad,89.95*rad)}
$('reset').onclick=()=>choose(s.mode);$('plus').onclick=()=>zoom(1.24);$('minus').onclick=()=>zoom(1/1.24);
can.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0012))},{passive:false});
can.onkeydown=e=>{let moves={ArrowLeft:[.12,0],ArrowRight:[-.12,0],ArrowUp:[0,.12],ArrowDown:[0,-.12]};
 if(moves[e.key]){e.preventDefault();turn(...moves[e.key]);refresh()}else if(e.key==='+'||e.key==='=')zoom(1.2);else if(e.key==='-')zoom(1/1.2);else if(e.key==='Home')choose(s.mode)};
can.onpointerdown=e=>{if(drag)return;can.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX,y:e.clientY,m:0}};
can.onpointermove=e=>{
 if(!drag||e.pointerId!==drag.id)return;
 let dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;drag.m+=Math.abs(dx)+Math.abs(dy);
 if(e.shiftKey){s.px=clip(s.px+dx/can.clientWidth,-1.4,1.4);s.py=clip(s.py+dy/can.clientHeight,-1.4,1.4)}
 else turn(-dx*.009,dy*.009);refresh(true)
};
can.onpointerup=e=>{
 if(!drag||e.pointerId!==drag.id)return;
 if(drag.m<6&&out){let r=can.getBoundingClientRect(),x=Math.floor((e.clientX-r.left)*out.w/r.width),y=Math.floor((e.clientY-r.top)*out.h/r.height),hit=objs[out.ids[y*out.w+x]-1];
 if(hit)$('readout').textContent=hit.name.replaceAll('_',' ')+'   ·   '+((/^(?:[HP]0|L01)/.test(hit.name))?'machined study':'reference');else hint()}
 drag=null;refresh()
};
can.onpointercancel=()=>{drag=null;refresh()};window.addEventListener('resize',()=>refresh());choose(0);
</script>
</html>
