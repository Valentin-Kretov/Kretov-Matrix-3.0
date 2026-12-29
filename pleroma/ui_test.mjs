import vm from 'node:vm';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const url='http://127.0.0.1:8080';
for (const demo of [false,true]){
 const html=demo?readFileSync('docs/index.html','utf8'):await (await fetch(url)).text();
 const elements=new Map();
 function el(){return {textContent:'',style:{},children:[],classList:{toggle(){}},append(...a){this.children.push(...a);for(const n of a)if(n.id)elements.set(n.id,n)},click(){return this.onclick()},removeAttribute(){},replaceChildren(){this.children=[]},scrollIntoView(){}}}
 const get=id=>{if(!elements.has(id))elements.set(id,el());return elements.get(id)};
 get('mode').options=[];
 let arcs=0,lines=0;
 const ctx=new Proxy({arc(){arcs++},lineTo(){lines++},createLinearGradient(){return {addColorStop(){}}}},{get:(o,k)=>o[k]||(()=>{})});
 const canvas={clientWidth:420,clientHeight:410,getContext:()=>ctx};
 let frame;
 const sandbox={setTimeout,location:{protocol:'http:'},matchMedia:()=>({matches:false}),navigator:{userAgent:'Android'},window:{scrollTo(){}},document:{querySelector:()=>canvas,getElementById:get,createElement:el},requestAnimationFrame:f=>{frame=f},devicePixelRatio:1,TextDecoder,fetch:(u,init)=>{assert(!demo);return fetch(url+u,init)}};
 get('mode').value='jit';
 vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],sandbox);
 for(const [mode,expected] of Object.entries(demo?{jit:'9 Дж',sat:'UNSAT',generate:'112'}:{generate:'',jit:'energy',sat:'UNSAT',analyze:'Матрица',solve:'assert',numeric:'347',python:'return'})){
 get('mode').value=mode;get('mode').onchange();await get('go').onclick();frame(500);
 console.log(demo?'demo':'local',mode,get('phase').textContent,get('out').textContent.slice(0,40));
 assert.equal(get('phase').textContent,demo?'Демо · результат JS':'Готово');
 assert.ok(get('out').textContent.includes(expected));
 if(!demo&&mode==='generate'){assert.ok(get('burst').textContent.includes('ток/с'));assert.equal(get('turn').textContent,'720° / 720°')}
 }
 get('info').click();assert(get('main').hidden);get('talk').click();assert(!get('main').hidden);
 console.log('Canvas drawing calls',arcs,lines);assert(arcs>=720&&lines>0);
}
