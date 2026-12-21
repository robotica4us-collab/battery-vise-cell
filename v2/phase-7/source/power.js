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
let rows=[['Coils','Duration s','Extra diagnostic mA','Nominal F per cell','5 V steady mA','Peak 5 V A','Coil branch energy at 5 V J if pulse completes','Reserve s','72 s screen','Pulse completes in model']]
for(let n of [2,1])for(let add of [0,80])for(let cell of [100,60])for(let t of [0,.5,1,1.5,2,2.5,3,4,4.37,4.38,5,8,10,15]){
 let a=model(n,t,add,cell)
 rows.push([n,t,add,cell,(ma+add).toFixed(2),(t?a.peak:(ma+add)/1e3).toFixed(3),a.output.toFixed(3),a.seconds.toFixed(2),a.pass?'yes':'no',t<=a.seconds?'yes':'no'])
}
assert(Math.abs(model(2,2,80).seconds-81.10)<.02&&Math.abs(model(2,5,80).seconds-69.58)<.02)
save('reserve',rows)
let times=[['Delay s incl pull and sensing','Assumed travel mm per s','On s to 6.5','Aged reserve s incl 80 mA','Meets 72 s']]
for(let wait of [.5,1,2,3,4])for(let speed of [2,4,6.5,10,20,30]){
 let t=wait+6.5/speed,a=model(2,t,80)
 times.push([wait,speed,t.toFixed(3),a.seconds.toFixed(2),a.pass?'yes':'no'])
}
save('delay',times)
console.log(rows.filter(r=>r[3]===100&&[2,5,15].includes(r[1])))
