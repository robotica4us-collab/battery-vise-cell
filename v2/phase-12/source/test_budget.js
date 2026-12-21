// Exercise actual budget functions in memory with a small DOM stub. No browser or network required.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(__dirname+'/../../review/DX6-V2-Budget.html','utf8');
const code=html.split('<script>')[1].split('</script>')[0];
function run(init){
 const map={},fields=[],events=[];
 function el(tag){const v={tag,children:[],value:'',textContent:'',validity:{valid:true},append(...x){this.children.push(...x)},replaceChildren(...x){this.children=x},setAttribute(k,s){this[k]=s},addEventListener(k,f){this[k]=f}};if(tag==='input')fields.push(v);return v}
 for(const x of html.matchAll(/ id="([a-z]+)"/g))map[x[1]]=el('stub');
 for(const key of ['data','state'])map[key].textContent=html.split('id="'+key+'">')[1].split('</script>')[0]
 if(init)map.state.textContent=init;
 map.filter.value='all';
 const doc={getElementById:k=>map[k],createElement:el,querySelector:()=>null,documentElement:{cloneNode(){const cp={};for(let k in map)cp[k]=el('stub');return {querySelector:id=>cp[id.substring(1)],get outerHTML(){return cp.state.textContent}}}}};
 const ctx=vm.createContext({document:doc,console});vm.runInContext(code,ctx);
 const ev=s=>vm.runInContext(s,ctx),sum=(lo,hi)=>assert.strictEqual(ev('JSON.stringify(sum(selected()))'),JSON.stringify([lo,hi]));
 const change=(k,n)=>{const f=fields.filter(v=>v.id==='cost-'+k).pop();assert(f);f.value=String(n);f.input()};
 const tick=k=>{map[k].checked=!map[k].checked;map[k].onchange()};
 return {map,ev,sum,change,tick}
}
const p=run();
p.sum(2004,2037.75);assert(p.map.missing.textContent.startsWith('53 of 86'));
p.tick('refs');p.sum(2138.75,2172.5);p.tick('bench');p.sum(2512.94,2546.69);
p.change('Q04',100);p.sum(2567.07,2600.82);p.change('F12',0);p.sum(2033.07,2066.82);
p.change('G1',15.19);p.sum(2048.26,2082.01);p.map.search.value='Q04';p.map.search.oninput();
assert(p.map.show.textContent.startsWith('Showing 1 of 88'));
p.map.search.value='';p.map.filter.value='open';p.map.filter.onchange();assert(p.map.show.textContent.startsWith('Showing 51 of 88'));
const copy=run(p.ev('snapshot()').split('\n')[1]);copy.sum(2048.26,2082.01);
copy.map.tabs.children[2].onclick();copy.sum(627.42,636.42);
assert(copy.ev('exportCSV()').split('\r\n').length===31);
copy.change('Q04','');copy.sum(573.29,582.29);copy.map.tabs.children[1].onclick();copy.sum(1046.65,1071.4);
copy.map.tabs.children[3].onclick();copy.sum(0,0);copy.change('L01',500);copy.sum(500,500)
console.log('Passed. Checked subtotal ranges, edits, zero, filters, comparison replacement, shared lab, saved-state round trip and CSV rows. In-memory DOM only.')
