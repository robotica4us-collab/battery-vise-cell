/* Offline comparison and acceptance model for the DX6 Phase 4 review.
   No I/O, physical timers, radio, control code or hardware authorizations. */
'use strict';
const banks={
  bench:{name:'Demo · 2 × 10 F',F:5,R:0,eff:.85,loss:0,why:'Optimistic board comparison. No ESR or leakage.'},
  fresh:{name:'New · 2 × 60 F',F:30,R:.036,eff:.85,loss:.0005,why:'Nominal Eaton pair. 85% assumed boost efficiency.'},
  aged:{name:'Aged · 2 × 60 F',F:18.9,R:.072,eff:.80,loss:.0005,why:'90% initial × 70% retained, double ESR, 80% efficiency.'}
};
const defaults={bank:'aged',ma:200,extra:500,at:2,from:4.5,floor:2.5,pack:28.8,path:120,peak:16};
function estimate(q,dt=.01){
  const a=banks[q.bank],V0=q.from,Vmin=q.floor,T=60,goal=72;
  if(!a||[q.ma,q.extra,q.at,V0,Vmin,q.pack,q.path,q.peak,dt].some(v=>!Number.isFinite(v))||q.ma<=0||q.at<0||q.extra<0||V0<=Vmin||Vmin<=0||q.path<0||q.peak<0||dt<=0)throw Error('Outside model domain');
  let v=V0,t=0,iMax=0,curve=[],cut='terminal floor',next=0;
  // Solve I*(Vcap-I*R)=Pout/efficiency. Track internal voltage separately.
  while(t<3600){
    const pulse=t<q.at-1e-8&&q.extra>0, watts=(q.ma+(pulse?q.extra:0))*.005;
    let p=watts/a.eff,disc=v*v-4*a.R*p;
    if(disc<0){cut='power limit';break}
    let i=2*p/(v+Math.sqrt(disc)),vt=v-i*a.R;
    if(vt<=Vmin)break;
    iMax=Math.max(iMax,i);
    if(t+1e-8>=next){curve.push([t,vt]);next+=.25}
    let step=pulse?Math.min(dt,q.at-t):dt;
    let endpoint=Vmin+a.R*p/Vmin;
    step=Math.min(step,(v-endpoint)*a.F/(i+a.loss));
    if(step<=1e-10)break;
    v-=step*(i+a.loss)/a.F;t+=step;
  }
  if(t>=3600)cut='simulation cap';
  curve.push([t,cut==='terminal floor'?Vmin:v]);
  const logicInput=5*2.5/(24*.87),amps=q.peak+logicInput;
  const loaded=q.pack-amps*q.path*.001;
  return {seconds:t,remaining:t-T,meeting:t>=goal,usable:t>=T,capCurrent:iMax,curve,cut,
          amps,loaded,bus:loaded>=24&&amps<20&&q.pack<=33.6,
          lowerInput:24+amps*q.path*.001,idealJ:.5*a.F*(V0*V0-Vmin*Vmin)*a.eff};
}
const fixtures={
    both:true,stopped:true,retained:true,hardware:true,stable:true,bank:true,service:true,
    motionIdle:true,off:true,noBackfeed:true,busEmpty:true,pilotOpen:true,outputDead:true,
    dry:true,noCurrent:true,guard:true,clear:true,seat:true,packOK:true,precharge:true,
    logicOK:true,position:true,ack:true,force:true,gateProof:true,recipe:true,newJob:true,
    permission:true,jobMatched:true,onBank:true,pilotHealthy:true,inputLimited:true,sourceReady:true,lockSense:true
};
const rules={
    idle:['request','Request a controlled stop',['service','motionIdle','both','hardware','stable']],
    stop:['inhibit','Confirm stop and retained clamp',['stopped','retained','hardware','both','bank','motionIdle']],
    blocked:['transfer','Prove motor and precharge off',['off','noBackfeed','busEmpty','both','stopped','retained','hardware','logicOK','bank']],
    backup:['unlock','Verify dead path and release',['pilotOpen','outputDead','noCurrent','busEmpty','off','noBackfeed','guard','retained','stopped','hardware','logicOK','both','dry']],
    free:['lift','Remove supported pack',['clear','guard','off','noCurrent','outputDead','pilotOpen','retained','stopped','hardware','logicOK']],
    empty:['insert','Seat a dry replacement',['seat','packOK','dry','pilotOpen','outputDead','guard','stopped','retained','hardware','logicOK']],
    seated:['secure','Lock both knobs and close guard',['seat','both','guard','dry','packOK','stopped','retained','hardware','off','logicOK']],
    locked:['restore','Restore logic through limited input',['both','guard','seat','dry','packOK','precharge','off','logicOK','hardware','stopped','retained']],
    verify:['inspect','Check position and reload reserve',['both','guard','seat','packOK','stable','bank','position','force','motionIdle','off','hardware','stopped','retained','logicOK']],
    verified:['arm','Deliberate local re-arm',['both','ack','guard','seat','stable','hardware','motionIdle','stopped','retained','position','force','bank','off','logicOK']],
    armed:['new','Issue a separate trial request',['newJob','permission','both','guard','seat','stable','bank','position','recipe','hardware','logicOK','off','packOK']],
    pending:['drive','Confirm fresh permit and motor precharge',['jobMatched','permission','both','guard','seat','precharge','gateProof','hardware','logicOK','stable','packOK','recipe']],
    motion:['settle','End simulated motion and inhibit',['jobMatched','both','guard','hardware','logicOK','stable','permission']],
    proving:['finish','Verify fresh result and record completion',['jobMatched','position','force','off','retained','motionIdle','both','guard','hardware','logicOK','stable','permission','gateProof','busEmpty','noBackfeed']]
};
// Criteria are sampled at transitions only. Real hardware needs continuous supervision.
for(const k of ['idle','stop','blocked','backup','seated','locked','verify','verified','armed','pending','motion','proving'])
  rules[k][2].push('lockSense');
for(const k of ['free','empty','seated']){
  for(const tag of ['off','noBackfeed','outputDead','noCurrent','pilotOpen','busEmpty','dry'])
    if(!rules[k][2].includes(tag))rules[k][2].push(tag);
}
for(const k of ['idle','stop','blocked','backup','free','empty','seated','locked','verify','verified','armed','pending','motion','proving'])
  rules[k][2].push('pilotHealthy');
for(const k of ['verify','verified','armed','pending','motion','proving'])rules[k][2].push('sourceReady');
rules.locked[2].splice(rules.locked[2].indexOf('precharge'),1,'inputLimited','sourceReady');
for(const k of ['backup','free','empty','seated'])rules[k][2].push('onBank');
rules.motion[2].push('packOK','seat','gateProof');
const route=['idle','stop','blocked','backup','free','empty','seated','locked','verify','verified','armed','pending','motion','proving','complete'];
const capStates=['backup','free','empty','seated','locked'];
function start(){return {step:'idle',elapsed:0,completion:false,note:'Assume an already secured, idle drive. A real cold boot starts inhibited.'}}
function trip(reason,elapsed=0){return {step:'fault',elapsed,completion:false,note:reason+' · Recovery requires independent inspection. No automatic retry.'}}
function advance(s,action,proof={},duration=0){
  // A teaching fixture. No omitted proof is treated as true.
  if(s.step==='fault')return s;
  if(!Number.isFinite(duration)||duration<0)return trip('Clock invalid',s.elapsed);
  if(action==='fault'||action==='reset')return trip(action==='reset'?'Reset or brownout':'Injected fault',s.elapsed);
  if(action==='stale')return trip('Unmatched or stale request',s.elapsed);
  const t=s.elapsed+(capStates.includes(s.step)?duration:0);
  if(capStates.includes(s.step)&&t>=60)return trip('60 s operating window expired',t);
  const r=rules[s.step];
  if(!r||action!==r[0])return trip('Out of sequence',t);
  const bad=r[2].find(key=>proof[key]!==true);
  if(bad)return trip('Missing evidence · '+bad,t);
  const step=route[route.indexOf(s.step)+1];
  return {step,elapsed:t,completion:step==='complete',note:r[1]+' · modeled evidence accepted'};
}
function status(s){
 return {simulatedMotion:s.step==='motion',finishEvent:s.completion&&s.step==='complete',
         release:s.step==='free',backup:capStates.includes(s.step),inhibit:s.step!=='motion'};
}
if(typeof module!=='undefined')module.exports={banks,defaults,estimate,fixtures,rules,route,capStates,start,trip,advance,status};
