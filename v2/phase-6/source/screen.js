/* Offline load comparison only. No hardware I/O or motion controls. */
'use strict'
const {defaults,estimate}=require('./reference/study'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path')
const dir=path.join(__dirname,'..','analysis')
const save=(file,rows)=>fs.writeFileSync(path.join(dir,file+'.csv'),rows.map(r=>r.join(',')).join('\n')+'\n')
let power=[['Design case','Base current mA','Rail V','Loop load mA each','Coil resistance ohm','Boost efficiency','Coil W each','Pulse s','Idle total mA incl 2 mA allowance','Peak A','Duration s','Limit for 72 s base mA','Energy screen']]
for(let [label,V,R,loop,eff] of [['Nominal',12,62.6,5,.85],['High supply low R',12.48,62.6*.95,5,.85],['Conservative conversion',12.48,62.6*.95,5,.75],['Low burden input trial',12,62.6,1,.85],['Low supply high R',11.52,62.6*1.05,5,.85]]){
 for(let at of [2,5,15]){
    const extra=2*(V**2/R)*1000/(5*eff)
    const f=base=>({...defaults,ma:base+2*V*(10+loop)/(5*eff)+2,extra,at})
    const good=q=>q.ma+q.extra<=2500&&estimate(q).meeting
    let lo=0,hi=300
    while(hi-lo>1){let m=(hi+lo)>>1; if(good(f(m)))lo=m;else hi=m}
    for(let base of [200,150,130,110]){
       const q=f(base),pk=(q.ma+extra)/1000
       const r=pk>2.5?null:estimate(q)
       power.push([label,base,V,loop,R.toFixed(2),eff,(V**2/R).toFixed(3),at,q.ma.toFixed(2),pk.toFixed(3),r?r.seconds.toFixed(2):'over current',good(f(lo))?lo:'none',r&&r.meeting?'meets energy only':'fails'])
    }
 }
}
assert(power[1][12]=='fails'&&power[2][12]=='meets energy only')
save('reserve',power)
console.table(power.filter((r,i)=>[1,2,5,9,13,25,26,27,28,37].includes(i)))
let gaps=[['Configuration','Set mm','Position error mm','Setting error mm','Head radius error mm','Near gap mm','Far gap mm','Flat stainless estimate mm','Excess at far edge mm','Meets proposed 0.20 mm physical clearance and estimate']]
const adjusted=1.21*.66*.9
for(let [name,set,pos,setting,r] of [['Rev E fit trial',.70,.325,.10,.05],['Rev E with close sensor',.45,.325,.10,.05],['Tight fit target only',.45,.06,.04,.05]]){
  const err=pos+setting+r,low=set-err,high=set+err
  gaps.push([name,set,pos,setting,r,low.toFixed(3),high.toFixed(3),adjusted.toFixed(4),(adjusted-high).toFixed(4),low>=.2&&high<=adjusted?'arithmetic only':'no'])
}
save('gaps',gaps)
let h=[['Seated target mm','Error magnitude mm','Lift mm','Min height mm','Max height mm','To 3.6 mm floor','To 5.0 mm free end','Within range only']]
for (let set of [4.3,4.0])for(let lift of [.20,.35,.60]) {
 const min=set-.15,max=set+.15+lift
 h.push([set,.15,lift,min.toFixed(2),max.toFixed(2),(min-3.6).toFixed(2),(5-max).toFixed(2),min>=3.6&&max<=5?'yes':'no'])
}
save('pilot',h)
assert(h[3][7]=='no'&&h[6][7]=='yes')
// Additional sizing sweep. Independent test-instrument current is kept separate.
// Reduced ESR or commercial alternate capacitor fit is not assumed.
const {banks}=require('./reference/study')
const alt=[['Case','5 V base incl other supervision mA','Instrument add mA','Pair pulse s','60 F each s','100 F each s','Min whole F per cell at 72 s']]
const sec=(F,ma,at)=>{
 banks.size={...banks.aged,F:F*.9*.7/2}
 return estimate({...defaults,bank:'size',ma:ma+2+2*12.48*15/(5*.75),extra:2*12.48**2*1000/(62.6*.95*5*.75),at}).seconds
}
for(let base of [130,200])for(let opt of [0,80])for(let at of [2,5,15]){
 let n=1
 while(sec(n,base+opt,at)<72)n++
 alt.push(['High rail low R 75 percent',base,opt,at,sec(60,base+opt,at).toFixed(2),sec(100,base+opt,at).toFixed(2),n])
}
save('sizing',alt)
let bounds=[['5 V base mA','External load reflected mA','Max coil s for 72 s rounded down','Selected bank nominal J at 4.5V','Combined peak 5V A']]
for(let base of [130,200])for(let opt of [0,80]) {
 let lo=0,hi=2000
 while(hi-lo>1){let m=(lo+hi)>>1; if(sec(100,base+opt,m/100)>=72)lo=m; else hi=m}
 bounds.push([base,opt,(lo/100).toFixed(2),.5*50*4.5**2,((base+opt+2+2*12.48*15/(5*.75)+2*12.48**2*1000/(62.6*.95*5*.75))/1000).toFixed(3)])
}
save('duration_bound',bounds)
