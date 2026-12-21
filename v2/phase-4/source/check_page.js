/* Exercise the shipped offline HTML logic with a small in-memory document fixture.
   Use only for the bundled file. This verifies the actions, not browser layout. */
'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert/strict'),vm=require('vm');
const html=fs.readFileSync(path.resolve(__dirname,'..','DX6-V2-Phase4-Bench.html'),'utf8');
const elements={};
for(const m of html.matchAll(/<[^>]* id="([^"]+)"[^>]*>/g)){
 const id=m[1]; assert(!elements[id]);
 elements[id]={id,hidden:m[0].includes(' hidden'),checked:m[0].includes(' checked'),value:id==='bank'?'aged':m[0].match(/value="([^"]+)"/)?.[1],parentElement:{},textContent:'',setAttribute(k,v){this[k]=v},scrollIntoView(){}};
}
const $=id=>{assert(elements[id],id);return elements[id]};
const context=vm.createContext({document:{getElementById:$}});
for(const body of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(body[1],context,{timeout:2000});
const read=id=>$(id).textContent;
const click=id=>{assert(!$(id).disabled&&!$(id).hidden,id);$(id).onclick()};
const change=(id,val)=>{$(id).value=val;$(id).oninput()};
assert.equal(read('seconds'),'98.5 s');assert(read('sagText').startsWith('26.81 V'));
click('bDemo');for(let j=0;j<3;j++)click('next');
click('late');assert.equal(read('stepName'),'Fault latched');click('restart');
for(let i=0;i<14;i++){
 click('next');
 if(i===9){assert.equal(read('motor'),'Inhibited');assert.equal(read('howLong'),'15 s')}
}
assert(read('stepName').includes('Completion'));
for(const mode of ['lost','pilot','bad','stale','reset']){
 click('restart');click(mode);assert.equal(read('stepName'),'Fault latched');
}
click('restart');click('bPower');change('bank','bench');assert.equal(read('seconds'),'24.8 s');
click('bDemo');click('next');click('next');assert.equal(read('stepName'),'Fault latched');
click('restart');click('bPower');click('defaults');change('ma','300');assert(read('result').includes('less'));
change('pack','25.5');assert(read('sagText').startsWith('23.51 V'));
click('bDemo');click('next');assert.equal(read('stepName'),'Fault latched');
click('bPower');click('defaults');click('bDemo');click('restart');click('next');click('bPower');change('peak','17');click('bDemo');
assert.equal(read('stepName'),'Fault latched');assert(!$('plot').innerHTML.includes('NaN'));
console.log('Offline document fixture passed. Nominal path, changed inputs, undersized bank, sag and six fault buttons.');
