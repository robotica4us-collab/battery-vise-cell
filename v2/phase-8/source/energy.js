/* Screen actuator load. No wiring, machine or timer functions. The two-second case is an assumption. */
'use strict'
const fs=require('fs'),path=require('path'),assert=require('assert/strict')
const {banks,defaults,estimate}=require('./reference/study')
const out=path.join(__dirname,'..','analysis')
const save=(id,a)=>fs.writeFileSync(path.join(out,id+'.csv'),a.map(row=>row.join(',')).join('\n')+'\n')
const w=12.48**2/(62.6*.95)
const ma=200+2+2*12.48*15/(5*.75)
function model(n,t,add,cell=100) {
  banks.test={...banks.aged,F:cell*.9*.7/2}
  const q={...defaults,ma:ma+add,bank:'test',extra:n*w*1000/(5*.75),at:t}
  const cap=estimate(q,.005),peak=(q.ma+q.extra)/1000
  return {seconds:cap.seconds,pass:cap.meeting&&peak<2.5,peak,output:n*w*t/.75}
}
let rows=[['Indicator and diagnostic load mA above Rev G base','Coil time s','Peak 5 V A','Steady mA','Reserve s','Meets 72 s and peak current screen']]
for(let add of [0,40,80,90,100,110,120,130]) {
 let ok=0
 for(let t of [0,1,2,3,4,4.37,4.38,5,15]){
  let r=model(2,t,add)
  rows.push([add,t,(t?r.peak:(ma+add)/1000).toFixed(3),(ma+add).toFixed(2),r.seconds.toFixed(2),r.pass?'yes':'no'])
  if(t===2)console.log(rows.at(-1))
 }
}
assert(Math.abs(model(2,2,80).seconds-81.10)<.02)
save('diagnostics',rows)
