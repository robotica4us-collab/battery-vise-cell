'use strict';
const {banks,defaults,estimate,fixtures,rules,route,capStates,start,advance,status}=require('./study');
const fs=require('fs'),p=require('path'),assert=require('assert/strict');
const out=p.join(__dirname,'..','analysis');
const stamp=(name,rows)=>fs.writeFileSync(p.join(out,name),rows.map(r=>r.join(',')).join('\n')+'\n');
let estimateRows=[['pair','5V_average_mA','extra_first_2s_mA','Ceffective_F','ESR_ohms','efficiency','t_seconds','modeled_peak_cap_A','above_60s','above_72s']];
for(const bank of Object.keys(banks))for(const ma of [100,150,200,250,300,400,500])for(const extra of [0,500]){
  let q={...defaults,bank,ma,extra},r=estimate(q),c=banks[bank];
  assert(Math.abs(estimate(q,.002).seconds-r.seconds)<.02);
  if(!extra&&bank==='bench')assert(Math.abs(r.seconds-r.idealJ/(.005*ma))<.011);
  estimateRows.push([bank,ma,extra,c.F,c.R,c.eff,r.seconds.toFixed(2),r.capCurrent.toFixed(3),r.usable,r.meeting]);
}
stamp('backup_sweep.csv',estimateRows);
let tests=[['Case','From','Stimulus','Expected','Actual','Result']];
function exercise(before,act,proof,dt,expected,label){
 let after=advance(before,act,proof,dt);
 assert.equal(after.step,expected,label);
 let v=status(after);
 if(expected!=='motion')assert(!v.simulatedMotion);
 if(expected!=='complete')assert(!v.finishEvent);
 if(expected!=='free')assert(!v.release);
 if(expected==='fault'){
    assert.equal(advance(after,'arm',fixtures).step,'fault');
    assert.equal(advance(after,'restore',fixtures).step,'fault')
 }
 tests.push([label,before.step,act,expected,after.step,'matched']);
 return after
}
let s=start(),transition=0;
for(const [i,where] of route.slice(0,-1).entries()){
  const r=rules[where];assert.equal(where,s.step);
  for(const tag of r[2]){
    const args={...fixtures,[tag]:false};exercise(s,r[0],args,0,'fault','false '+tag);
    delete args[tag];exercise(s,r[0],args,0,'fault','absent '+tag)
  }
  for(let e of ['reset','stale','fault'])exercise(s,e,fixtures,0,'fault',e+' at '+where);
  for(let e of Object.values(rules).map(f=>f[0]).filter(x=>x!==r[0]))exercise(s,e,fixtures,0,'fault','wrong action');
  if(capStates.includes(where)){
    exercise(s,r[0],fixtures,60-s.elapsed,'fault','60 seconds');
    exercise(s,r[0],fixtures,61-s.elapsed,'fault','over 60 seconds');
    exercise(s,r[0],fixtures,59.9-s.elapsed,route[i+1],'59.9 seconds')
  }
  s=exercise(s,r[0],fixtures,3,route[i+1],'nominal');transition++;
  if(s.step==='armed'){assert(!s.completion&&s.elapsed===15);assert(status(s).inhibit)}
}
assert.equal(s.step,'complete');assert(status(s).finishEvent);
exercise(s,'finish',fixtures,0,'fault','duplicate completion');
stamp('sequence_tests.csv',tests);
let scan=[['Pack_open_V','Path_mOhm','Peak_total_A','Loaded_V','At_least_24V_below_20A']];
for(let pack of [33.6,28.8,26,25.5,24])for(let path of [50,120,200]){
  const v=estimate({...defaults,pack,path});scan.push([pack,path,v.amps.toFixed(4),v.loaded.toFixed(3),v.bus]);
}
stamp('sag_sweep.csv',scan);
console.log('Sequence comparisons',tests.length-1,'Nominal',transition,'Backup sweep',estimateRows.length-1);
console.log('Aged case');
console.log(estimateRows.filter(r=>r[0]==='aged'&&r[2]===500).map(r=>[r[1],r[6]]));
for(const bank of Object.keys(banks)){
 let out=estimate({...defaults,bank});console.log(bank, out.seconds.toFixed(2),out.amps.toFixed(2),out.loaded.toFixed(2),out.capCurrent.toFixed(2))
}
