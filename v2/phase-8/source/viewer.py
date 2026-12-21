"""Rebuild the offline viewer after running export.py and scenes.py."""
from pathlib import Path
import json,math
dir=Path(__file__).resolve().parent;root=dir.parent;gen=root.parent
p=(dir/'viewer.tpl').read_text()
def sub(a,b,text):
 global p
 p=p[:p.index(a)]+text+p[p.index(b,p.index(a)+1):]
p=p.replace('Phase 05','Phase 08').replace('Rev E','Rev H').replace('Phase 5 PDF','Phase 8 PDF').replace('One slide, two capture points','One cartridge for either side').replace('Captive slide review','Lock cartridge study').replace('Design review only','Dry study only')
sub('<nav aria','<noscript>',"""<nav aria-label="Model views"><button>Section</button><button>Exploded</button><button>Pin return</button><button>Installed</button><button>Service L</button><button>Service R</button></nav>
""")
sub('<div class="dock">','<section class="detail">',"""<div class="dock"><label style="flex:1"><span id="axis">Pin drop</span><input type="range" id="exp" min="0" max="320" step="1" value="0" style="min-width:68px;flex:1" aria-label="Simulate withdrawal or lift"><output id="pct">0.00 mm</output></label>
<div class="line" id="steps"><button id="up">High</button><button id="touch">At plane</button><button id="down">Clear</button></div></div>
""")
sub('<footer>','</main>',"""<section class="budget"><div><div class="micro">Spring margin at relock</div><h3 id="net"></h3><div id="warn"></div></div>
<div><label>Free length <input type="range" min="17.6" max="20" step="0.1" value="17.6" id="length"><output id="len"></output></label>
<label>Guide drag <input type="range" min="0" max="0.16" step="0.005" value="0.03" id="drag"><output id="resist"></output></label></div>
<div><label><input type="checkbox" checked id="seat"> Raised seat (+1.80 mm)</label><b id="pull"></b><div>Illustrative 1.5× pull at full withdrawal</div></div></section>
<footer>Gold marks the locking pin or the common slide. A pin touching the slide cannot positively lock it. Force estimates use the nominal spring rate and 6.295 g moving vertically. The raised-seat option changes the calculation only. No signals, release settings or machine functions are implemented.</footer>
""")
p=p.replace('</style>',""".budget{display:flex;gap:22px;align-items:center;background:#e4f1f0;padding:16px 18px;margin:10px 0 14px;border-radius:12px;font-size:13px}.budget>div{flex:1}.budget b,h3{font-size:21px;margin:4px 0}.budget label{display:flex;align-items:center;gap:7px;white-space:nowrap;margin:5px 0}.budget input[type=range]{width:clamp(76px,13vw,175px)}#axis,#pct{min-width:68px}.budget output{min-width:60px;text-align:right}.fact{max-width:340px}
@media(max-width:790px){.budget{display:grid;gap:6px}.budget input[type=range]{width:41vw}.fact{max-width:none}.stage{height:clamp(265px,39svh,412px)}.instr{font-size:0}.instr:after{content:'Drag to rotate';font-size:11px}#steps{flex:1;display:flex;justify-content:flex-end}#steps button{min-width:60px;flex:1}.budget{padding:11px}.dock{gap:6px}.dock>label{min-width:242px}}
</style>""")
sub('const poses=','const colors=',"""const poses=[
[.37,-1,.18,'The stop and its spring move together','The gold pin carries the target collar. A pilot guides the spring on the way down. The section removes the front half of the guide and cup. Select At plane to see where a pin can touch a shifted slide.','Pin above deck','2.65 mm','Reference plane Z = 44.00 mm.'],
[.38,-1,.21,'Four custom parts, one pattern','The blue guide and cup sit on the left. The stop, link, cross pin, spring and actuator are in the center. The green flex with two reflective sensors is on the right. The ring and static seal are shown in section.','Nominal spring length','','The active coils are illustrative.'],
[.26,-1,.16,'Measure the collar directly','An optical pair watches the gold collar. The tip can touch the plate just 0.55 mm above its fully retracted position. No reliable distinction has been demonstrated.','Remaining travel','','A bright reflection alone cannot prove clearance.'],
[.55,1.15,1.23,'The two stations use the same cartridge','Both pins withdraw here with the plate at home. The shared slide, two guides and both cartridges are shown. Pack, motor, cover and surrounding hardware are omitted in these views.','Pin above deck','','Lock centers are 92.44 mm apart.'],
[-.33,.97,.84,'Left cartridge service study','Only the negative-X cartridge moves. The pack, common slide, both guides and selected ring have already been removed. The other cartridge stays seated. Allow additional space for tooling and the free cable.','Bottom relative to deck','','Nominal lower flex edge. No wire or tool model.'],
[.33,.97,.84,'Right cartridge service study','Only the positive-X cartridge moves. The pack, common slide, both guides and selected ring have already been removed. The other cartridge stays seated. Confirm isolation and support before service.','Bottom relative to deck','','Nominal lower flex edge. No wire or tool model.']
];
const offsets={},moving=['pinH','linkH','axleH','tipH'];
function motion(s){return {drop:s.mode>=4?0:s.stage/100,rise:s.mode>=4?s.stage/100:0}}
function selected(o,s){return o.name.startsWith(s.mode===4?'L_':'R_')}
function shift(o,s,m){
 let g=o.g,dx=0,z=moving.includes(g)?-m.drop:0;
 if(s.mode===1){if(['guideH','cupH','sealH','ringH'].includes(g))dx=-21;if(g==='ringH')z+=6;if(['flexH','optoH'].includes(g))dx=17}
 if(s.mode>=4&&selected(o,s))z=m.rise;
 return [dx,0,z];
}
""")
p=p.replace("stage:mode===2?100:0","stage:mode>3?6600:0")
sub('function shown(o,s)','function buffer',"""function shown(o,s){
 const g=o.g,ins=o.name.startsWith('L_')||o.name.startsWith('R_')||['rail','slide','housing'].includes(g);
 if(s.mode<3)return !ins&&(s.mode!==2||!['guideH','cupH','ringH','sealH'].includes(g));
 if(s.mode===3)return ins;
 return ins&&!['rail','slide'].includes(g)&&!(g==='ringH'&&selected(o,s));
}
""")
p=p.replace('if(o.name==="CHECK_Moving_jaw_limit"&&y>-99){y-=(9-s.opening)*25.4;u=ca*x+sa*y}',"if(o.g==='springH'&&s.mode<4)z-=(z-20.1)*(s.stage/100)/15.2;")
sub('function sync(){','function zoom(n)',"""function sync(){
 nav.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===s.mode)));
 let m=motion(s),sv=s.mode>=4,ids=['up','touch','down'];
 $('exp').max=sv?6600:320;$('exp').value=s.stage;
 $('axis').textContent=sv?'Lift':'Pin drop';$('pct').textContent=(s.stage/100).toFixed(2)+' mm';
 let vals=sv?[0,3200,6600]:[0,265,320],labels=sv?['Seated','32 mm','66 mm']:['High','At plane','Clear'];
 ids.forEach((id,i)=>{let a=$(id);a.textContent=labels[i];a.setAttribute('aria-pressed',String(s.stage===vals[i]));a.onclick=()=>{s.stage=vals[i];sync();refresh()}});
 ['title','desc','label','value','note'].forEach((key,i)=>$(key).textContent=poses[s.mode][3+i]);
 let v=sv?m.rise-64:s.mode===1?15.2-m.drop:s.mode===2?3.2-m.drop:2.65-m.drop;
 $('value').textContent=v.toFixed(2)+' mm';hint();
}
function forces(){
 let L=+$('length').value,F=+$('drag').value,h=$('seat').checked?15.2:17,ret=.072*(L-h)-.061732-F;
 $('len').textContent=L.toFixed(1)+' mm';$('resist').textContent=F.toFixed(3)+' N';
 $('net').textContent=(ret>=0?'+':'')+ret.toFixed(3)+' N';
 $('warn').textContent=ret<=0?'Return stalls in this model.':'Positive estimate. Measure actual drag.';
 $('net').style.color=ret<=0?'#ac4815':'#00675c';
 $('pull').textContent=(1.5*(.072*(L-h+3.2)+F)).toFixed(3)+' N';
}
for(let id of ['length','drag','seat'])$(id).oninput=forces;
forces();
function choose(i){s=initial(i);sync();refresh()}
nav.forEach((b,i)=>b.onclick=()=>choose(i));
$('exp').oninput=()=>{s.stage=Number($('exp').value);sync();refresh(true)};
$('exp').onchange=()=>refresh();
""")
p=p.replace('/^(?:[HP]0|L01)/','/^(?:[LR]_)?(?:K0|H01|L01)/')
def helix():
 a=[];b=[]
 for n in range(451):
  t=n*math.pi/18.
  for k in range(10):
   f=k*math.pi/5
   r=1.25+.10*math.cos(f)
   a.append([round(r*math.cos(t),4),round(r*math.sin(t),4),round(20.2+n/30+.1*math.sin(f),4)])
   if n:
    j=(n-1)*10+k;q=(n-1)*10+(k+1)%10
    b.extend([(j,j+10,q),(q,j+10,q+10)])
 return dict(xyz=a,tri=b)
q=json.loads((gen/'section.json').read_text())
for o in q:
 if o['group']=='springH':o.update(helix())
q+=json.loads((gen/'installed.json').read_text())
o=json.dumps(q,separators=(',',':'))
(gen/'review.json').write_text(o)
(root/'DX6-V2-Phase8-Viewer.html').write_text(p.replace('__MESH__',o))
