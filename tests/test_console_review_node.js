// PR 57 unit-level smoke checks using real data and a mocked DOM/Web Audio.
// Run from anywhere: node tests/test_console_review_node.js
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const source=(start,end)=>html.slice(html.indexOf(start),html.indexOf(end,html.indexOf(start)));
const data=JSON.parse(fs.readFileSync(path.join(root,'data/doctor_01.json'),'utf8')).beats.filter(b=>! /^(non-plot|nonphysical)/i.test(b.plotScope||'')).map(b=>({...b,beatId:b.id}));
const select={children:[],value:'',set innerHTML(v){this.children=[]},appendChild(o){this.children.push(o)}};
const led={className:''};
let filtered=data;
let timers=new Set(), nodes=[];
class FakeNode{constructor(){this.gain={value:0,setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}};this.frequency={setValueAtTime(){},exponentialRampToValueAtTime(){}};this.delayTime={value:0};this.links=[];nodes.push(this)}connect(n){this.links.push(n)}disconnect(){this.links=[];this.disconnected=true}start(){}stop(){}}
class AudioContext{constructor(){this.state='running';this.currentTime=0;this.destination=new FakeNode()}createGain(){return new FakeNode()}createDelay(){return new FakeNode()}createOscillator(){return new FakeNode()}createBiquadFilter(){return new FakeNode()}}
let c=vm.createContext({TIMELINE_BEATS:data, getFilteredBeats:()=>filtered, displayStoryTitle:s=>String(s||'').trim(),formatAnchorYear:y=>String(y),document:{getElementById:id=>id==='jumpSelect'?select:id==='statusLed'?led:null,createElement:()=>({}),body:{classList:{add(){},remove(){},toggle(){}}}},state:{selectedBeatId:data[0].beatId,theme:'2023-15th'},window:{AudioContext},setInterval:f=>{const id={f};timers.add(id);return id},clearInterval:id=>timers.delete(id),styleDrumForTheme(){},renderThemeDrum(){},resizeAndRender(){}});
vm.runInContext(source('        function compactYearLabel','        function updateInspector')+source('        function populateJumpDropdown','        function syncPlaybackUI')+source('        function setTheme(mode)','        let drumDragging')+source('        const jukeboxAudio = {','        // Cosmetic controls only:'),c);
vm.runInContext('populateJumpDropdown()',c);
const original=new Map(select.children.map(o=>[o.value,o.textContent]));
assert.equal(original.size,select.children.length);
assert.equal(new Set(original.values()).size,original.size);
assert.equal(select.value,data[0].beatId);
const duplicate_count=select.children.filter(o=>/ · \d+\/\d+$/.test(o.textContent)).length;
assert(duplicate_count>0);
filtered=data.filter((b,i)=>i%3===0);vm.runInContext('populateJumpDropdown()',c);
assert(select.children.every(o=>o.textContent===original.get(o.value)));
assert(html.includes('el.tabIndex=-1') && !html.includes('el.tabIndex=0;el.setAttribute("role","button")'));
assert.equal((html.match(/data-decor-counter class=/g)||[]).length,2);
assert(html.includes('strip.querySelectorAll("[data-decor-counter]")'));
assert(html.includes('strip.querySelectorAll("#needleHelmic, [title=\'Manifold Pressure Gauge\'] > span")'));
vm.runInContext('jukeboxAudio.start()',c);
assert(vm.runInContext('jukeboxAudio.playing && jukeboxAudio.echoDelay.delayTime.value===0.24',c));
assert.equal(timers.size,1);
let out=vm.runInContext('jukeboxAudio.output',c);
vm.runInContext('setTheme("1976-wood")',c);
assert(vm.runInContext('!jukeboxAudio.playing && jukeboxAudio.output===null && jukeboxAudio.timerId===null && jukeboxAudio.echoDelay===null',c));
assert(out.disconnected && timers.size===0);
console.log('PASS: '+original.size+' unique doctor_01 option labels ('+duplicate_count+' entries disambiguated); filter-stable labels; decorative tab and counter markers; one timer and immediate jukebox disconnection (mock Web Audio)');
