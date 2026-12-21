/* Offline comparison with Phase 4 only. Does not simulate solenoid force, regulator dynamics or control hardware. */
const {defaults,estimate}=require('./reference/study')
const fs=require('fs'),path=require('path'),assert=require('assert/strict')
const out=path.resolve(__dirname,'..','analysis','release_energy.csv')
const rows=[['Scenario','Coil watts each','Supply stage efficiency','Base 5V mA','Extra 5V equivalent mA','Pulse s','Peak combined 5V A','Estimated logic s when under 2.5A','Screen']]
for(let ma of [200,250,300]){
  for(let [id,load,eff,at] of [['D assumption',1.25,1,2],['Pair 100 pct column',2.3,.85,2],['Pair 50 pct column',4.6,.85,2],['Pair 25 pct column',9.2,.85,2]]){
    const extra=2*load/(5*eff)*1000
    const peak=(ma+extra)/1000
    const calc=peak<2.5?estimate({...defaults,ma,extra,at}):null
    rows.push([id,load,eff,ma,extra.toFixed(1),at,peak.toFixed(3),calc?calc.seconds.toFixed(2):'N/A',!calc?'Exceeds current screen':calc.meeting?'Energy screen only':'Below 72 s'])
  }
}
assert(rows[1][7]==='98.46'&&rows[4][7]==='N/A')
fs.writeFileSync(out,rows.map(r=>r.join(',')).join('\n')+'\n')
console.log(rows.slice(1,5))
