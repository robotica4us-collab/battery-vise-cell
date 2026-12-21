/* Test the offline document's budget and handlers with a minimal DOM stub. No network or controller. */
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict')
const html=fs.readFileSync(__dirname+'/../DX6-V2-Phase6-Purchasing.html','utf8')
function harness(saved){
 let nodes={},el=id=>nodes[id]??={value:'',textContent:'',innerHTML:'',dataset:{},validity:{valid:true}}
 for(let id of ['dataset','saved'])el(id).textContent=html.split('id="'+id+'">')[1].split('</script>')[0]
 if(saved)el('saved').textContent=saved
 const payload=html.split('<script>')[1].split('</script>')[0]
 let download
 let run=vm.createContext({console,Blob,setTimeout(fn){fn()},URL,confirm:()=>true,window:{print(){}},document:{getElementById:el,querySelector:()=>null,documentElement:{outerHTML:html},createElement:()=>({click(){download=this.download}})}})
 vm.runInContext(payload,run,{timeout:3000})
 const choose=k=>el('nav').onclick({target:{closest:()=>({dataset:{build:k}})}})
 const bill=(text,n)=>{assert.equal(el('cost').textContent,text);if(n)assert.equal(parseInt(el('missing').textContent),n)}
 const price=(id,p)=>el('parts').oninput({target:{validity:{valid:true},dataset:{id},value:p}})
 const lab=b=>el('lab').onchange({target:{checked:b}})
 return {el,choose,bill,price,lab,save(){el('save').onclick();assert(download==='DX6-RevF-Quoted.html');return el('saved').textContent}}
}
let {el,choose,bill,price,lab,save}=harness()
bill('$922.89–$939.39',16);lab(true);bill('$1,304.08–$1,320.58',16)
choose(3);bill('$1,961.84–$1,986.59',16)
lab(false);bill('$1,580.65–$1,605.40',16)
choose(0);bill('$39.35');assert.equal((el('parts').innerHTML.match(/<article /g)||[]).length,2)
choose(1);bill('$113.42',3);price('F21','40.00');bill('$193.42',2)
choose(2);bill('$1,002.89–$1,019.39',15)
price('F03','0');bill('$988.31–$1,004.81',15)
price('F15','170');bill('$988.41',15)
el('filter').value='stock';el('filter').onchange();assert.equal((el('parts').innerHTML.match(/<article /g)||[]).length,6)
el('filter').value='open';el('filter').onchange();assert.equal((el('parts').innerHTML.match(/<article /g)||[]).length,15)
el('term').value='H01E';el('term').oninput();assert.equal((el('parts').innerHTML.match(/<article /g)||[]).length,1)
harness(save()).bill('$988.41',15)
el('reset').onclick();bill('$922.89–$939.39',16)
console.log('Validated four scopes, shared lab, unit overrides, shared switch price, three filters, quote state and reset.')
