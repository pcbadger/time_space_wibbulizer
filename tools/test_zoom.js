"use strict";
// Dependency-free model and simulated Canvas/RAF test; not a browser visual test.

function runZoomChecks(html, raw) {
    const source=html.slice(html.indexOf("        window.GraphLordZoom ="),html.indexOf('        if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bootApp);'));
    if(!source.includes("return {close,refresh,previewAudio,routeOf"))throw Error("Zoom module missing");
    let clock=0,nextId=1,calls=0,pending=new Map(),nodes=new Map(),docEvents={},reduced=false;
    const ctx=new Proxy({},{get:(o,k)=>o[k]??((...args)=>{calls++;}),set:(o,k,v)=>(o[k]=v,true)});
    function make(id=""){
        const n={id,style:{cssText:""},hidden:false,events:{},children:[],width:0,height:0,title:"",textContent:"",disabled:false,
            setAttribute(k,v){this[k]=v},appendChild(c){this.children.push(c);if(c.id)nodes.set(c.id,c)},getContext(){return ctx},
            getBoundingClientRect(){return {width:900,height:520}},addEventListener(k,fn){(this.events[k]??=[]).push(fn)},
            querySelectorAll(){return this.children},click(){for(const fn of this.events.click||[])fn({preventDefault(){},stopImmediatePropagation(){}})}};
        Object.defineProperty(n,"innerHTML",{set(value){for(const m of value.matchAll(/id="([^"]+)"/g)){const ch=make(m[1]);nodes.set(m[1],ch);this.children.push(ch);}}});
        if(id)nodes.set(id,n);return n;
    }
    const wrapper=make("canvasWrapper");
    for(const id of ["btnZoomJourney","btnZoomJourneyCompact","btnPrevStep","btnNextStep","btnPrevStepCompact","btnNextStepCompact","btnPlayTour","btnPlayTourStatic","btnPlayTourCompact","btnPlayTourStaticCompact","btnPulseTrace","btnPulseTraceCompact","btn3D","stepCounter","btnSplineCurve","btnZoomPortraits","btnZoomPortraitsCompact"])make(id);
    const doc={createElement:()=>make(),getElementById:id=>nodes.get(id),addEventListener:(k,fn)=>(docEvents[k]??=[]).push(fn)};
    const win={devicePixelRatio:1,matchMedia:()=>({matches:reduced}),addEventListener(){}};
    const all=raw.beats.map(b=>({...b,beatId:b.id,isVariant:b.plotScope==="variant"||(b.flags||[]).includes("variant"),isEcho:(b.flags||[]).includes("echo"),isRegen:(b.flags||[]).includes("regen"),castUnknown:!b.friends&&!b.foes&&!b.companions,zoomCastKnown:Boolean(b.friends||b.foes||b.companions)}));
    const tv=all.filter(b=>b.category==="tv");let filtered=tv;
    const transform=y=>{const delta=y-1963.896;return Math.sign(delta)*Math.log10(1+Math.abs(delta)/50)};
    const req=fn=>{const id=nextId++;pending.set(id,fn);return id},cancel=id=>pending.delete(id);
    const advance=n=>{for(let i=0;i<n;i++){clock+=80;const callbacks=[...pending.values()];pending.clear();callbacks.forEach(f=>f(clock));}};
    const st={pulseSpeed:1,pulseAnimId:null,threeDAutoSpin:false,selectedBeatId:"4",baseTimeFocusT:0,baseSpaceFocus:1,curveMode:false,fadeEnabled:false,soniPitch:false,soniTimbre:false,soniHarmony:false,lineWidthScale:1};
    const audio={notes:0,glides:0,stops:0,last:null,updateContinuousGlide(b){this.glides++;this.last=b;},stopContinuousGlide(){this.stops++;}};
    new Function("window","document","canvasWrapper","state","SPATIAL_BANDS","COMPANION_WORLDLINES","symlogTransform","getFilteredBeats","stopTour","togglePulse","stop3DAutoSpin","resizeAndRender","updateInspector","syncPlaybackUI","telemetrySynth","sonifyBeat","updateEffectiveFocus","requestAnimationFrame","cancelAnimationFrame","performance",source)(win,doc,wrapper,st,Array.from({length:17},(_,i)=>({band:i-3,label:"Band "+(i-3)})),[],transform,()=>filtered,()=>{},()=>{},()=>{},()=>{},b=>{st.selectedBeatId=b.beatId;},()=>{nodes.get("stepCounter").textContent="NORMAL";},audio,b=>{audio.notes++;audio.last=b;},()=>{},req,cancel,{now:()=>clock});
    const z=win.GraphLordZoom,r=z.routeOf(filtered),frames=z.buildFrames(r,[]),tests=[];
    const check=(label,pass)=>{tests.push([label,!!pass]);if(!pass)throw Error(label);};
    const at=id=>frames.find(f=>f.beat.id===id);
    check("TV-only route starts at 1a, preserves 1b then Daleks",r.slice(0,3).map(x=>x.id).join(",")==="1a,1b,2");
    check("non-plot variants and echoes filtered",r.every(x=>!x.isVariant&&!x.isEcho&&!x.branchId));
    check("Marco Polo local transit path",at("4b").paths.some(x=>x.to.name==="Ian Chesterton"&&x.style==="local")&&JSON.stringify(z.dash.local)!==JSON.stringify(z.dash.vortex));
    const susan=at("10b").actors.get("susan foreman");
    check("Susan placed at explicit farewell",susan.status==="farewell"&&!susan.present&&susan.pos.y===at("10b").pos.y);
    check("Susan remains parked without independent branch",at("11").actors.get("susan foreman").pos.y===susan.pos.y&&!at("11").actors.get("susan foreman").present);
    check("Vicki joins at Rescue",at("11").actors.get("vicki pallister").present&&!at("10b").actors.has("vicki pallister"));
    check("unknown cast does not infer travel",z.buildFrames([{...r[0],beatId:"A"},{...r[1],beatId:"B",friends:"",foes:"",companions:"Solo",castUnknown:true,zoomCastKnown:false}],[])[1].actors.get("ian chesterton").status==="cast unknown");
    const branches=[{id:"Susan Foreman",points:[{year:2174.01,y:2.34},{year:2200,y:1.5}]}],br=z.buildFrames(r,branches);
    check("anchored independent branch progresses",br[br.findIndex(f=>f.beat.id==="10b")+1].actors.get("susan foreman").pos.year===2200);
    const t=at("4b").actors.get("@tardis");check("TARDIS local movement follows by display default",t.present&&t.status==="inferred position");
    check("vortex and unknown transit solid, local distinct",z.dash.vortex.length===0&&z.dash.unknown.length===0&&z.dash.local.length>0);
    const blank=z.buildFrames([r[0],{...r[1],transit:"",note:"",event:"",location:"unknown"}],[])[1];
    check("blank transit retains TARDIS without claiming source evidence",blank.actors.get("@tardis").present&&blank.actors.get("@tardis").status==="inferred position"&&blank.paths.some(p=>p.to.kind==="tardis"&&p.style==="vortex"));
    const sep=z.buildFrames([r[0],{...r[1],transit:"local",note:"The Doctor leaves the TARDIS behind.",event:"",location:"unknown"}],[])[1];
    check("explicit separation still parks TARDIS",!sep.actors.get("@tardis").present&&sep.actors.get("@tardis").pos.year===r[0].year);
    const linear=z.buildFrames([{...r[0],year:1000},{...r[1],year:2000},{...r[2],year:3000}],[]);
    check("linear time preserves equal year distances",linear[1].pos.x-linear[0].pos.x===linear[2].pos.x-linear[1].pos.x&&linear[0].pos.x===1000);
    const sc=z.linearScale(linear[0].pos,linear[1].pos,900,520);
    check("fixed linear scale across all legs and viewport sizes",sc.sx===1&&sc.sy===60&&JSON.stringify(sc)===JSON.stringify(z.linearScale(linear[1].pos,linear[2].pos,400,300)));
    const origin={x:0,y:0},near={x:1,y:0},far={x:1000000,y:0},huge={x:100000000000000,y:0};
    const short=z.travelDuration(origin,near),long=z.travelDuration(origin,far),extreme=z.travelDuration(origin,huge);
    check("longer journeys take longer with bounded duration",short<long&&long<extreme&&extreme<=12000&&Number.isFinite(extreme));
    check("spatial distance contributes to travel duration",z.travelDuration(origin,{x:0,y:12})>z.travelDuration(origin,near));
    check("speed slider and reverse preserve magnification",z.travelDuration(origin,far,2)<long&&z.travelDuration(far,origin)===long&&JSON.stringify(z.linearScale())===JSON.stringify(sc));
    check("smooth acceleration and deceleration",z.easeTravel(0)===0&&z.easeTravel(1)===1&&z.easeTravel(.1)<.1&&z.easeTravel(.9)>.9&&Math.abs(z.easeTravel(.5)-.5)<1e-9);
    const realA=frames[26],realB=frames[27];
    check("TV beats 27–28 retain the identical camera scale",JSON.stringify(z.linearScale(realA.pos,realB.pos))===JSON.stringify(sc)&&JSON.stringify(z.linearScale(frames[25].pos,realA.pos))===JSON.stringify(sc));
    check("mileage special bands and origin",z.mileage(-.1)==="¯\\_(ツ)_/¯"&&z.mileage(11)==="🚀"&&z.mileage(12)==="😵‍💫"&&z.mileage(13)==="⏰"&&z.mileage(0)==="0"&&z.mileage(8.5).startsWith("≈ "));
    check("year formatting BCE and CE",z.yearText(-1234.9)==="1,234 BCE"&&z.yearText(1963.8)==="1,963 CE");
    check("manual focus independently increases linear scale",z.focusScale(.5,2).sx===10&&z.focusScale(.5,2).sy===120);
    check("focus enlarges node and label scale in either axis with cap",z.nodeScale(0,1)===1&&z.nodeScale(.5,1)>1&&z.nodeScale(0,10)>1&&z.nodeScale(1,60)===3);
    check("Line slider scales widths",z.trailWidth(3)===3&&(st.lineWidthScale=2.5)&&z.trailWidth(3)===7.5);st.lineWidthScale=1;
    check("portrait filenames match node names",z.portraitFileKey("1st Doctor.jpg")===z.portraitKey("1st Doctor")&&z.portraitFileKey("Susan_Foreman.PNG")===z.portraitKey("Susan Foreman")&&z.portraitFileKey("TARDIS.webp")==="tardis"&&z.portraitFileKey("Cindy-Wu.jpg")===z.portraitKey("Cindy Wu"));
    check("optional portrait picker exists",nodes.has("zoomPortraitPicker")&&nodes.get("zoomPortraitPicker").multiple===true);
    check("fade applies only to friends and foes",z.actorTrailAlpha("friend",20)===1&&(st.fadeEnabled=true)&&z.actorTrailAlpha("friend",20)<1&&z.actorTrailAlpha("foe",20)<1&&z.actorTrailAlpha("tardis",20)===1);st.fadeEnabled=false;
    const cf=[{pos:{x:0,y:0},continuous:false},{pos:{x:5,y:1},continuous:true},{pos:{x:20,y:9},continuous:true},{pos:{x:23,y:9},continuous:true}];
    const curved=z.curvePoint(cf,2,.25,true),straight=z.curvePoint(cf,2,.25,false);
    check("curve changes shape without overshoot and retains endpoints",JSON.stringify(curved)!==JSON.stringify(straight)&&curved.x>=5&&curved.x<=20&&curved.y>=1&&curved.y<=9&&z.curvePoint(cf,2,0,true)===cf[1].pos&&z.curvePoint(cf,2,1,true)===cf[2].pos);
    check("no duplicate playback controls in overlay",!nodes.has("zoomJourneyPrev")&&!nodes.has("zoomJourneyNext")&&!nodes.has("zoomJourneyPlay"));
    check("17 band keys including negative floor handling",Array.from({length:17},(_,i)=>z.bandOf(i-3+.1)).join(",")===Array.from({length:17},(_,i)=>i-3).join(",")&&z.bandOf(-3.7)===-3);
    check("no synthetic jump across skipped Doctors",!z.buildFrames([{...r[0],isRegen:true},{...r[1],doctor:"4th Doctor",series:"4th Doctor"}],[])[1].continuous);
    check("regeneration link for next incarnation",z.buildFrames([{...r[0],isRegen:true},{...r[1],doctor:"2nd Doctor",series:"2nd Doctor"}],[])[1].continuous);
    nodes.get("btnZoomJourney").click();check("open starts at first beat and playing",z.inspect().index===0&&z.inspect().playing);
    check("Zoom starts curved independent of Plot preference",st.curveMode===true&&nodes.get("btnSplineCurve").className==="phys-btn state-highlight");
    check("emoji button and live counters",nodes.get("btnZoomJourney").textContent==="🧐"&&nodes.get("zoomJourneyYear").textContent===z.yearText(r[0].year)&&nodes.get("zoomJourneyMiles").textContent===z.mileage(r[0].y));
    st.baseTimeFocusT=.5;st.baseSpaceFocus=2;z.refresh();check("focus changes without resetting route",z.linearScale().sx===10&&z.linearScale().sy===120&&z.inspect().index===0&&parseFloat(nodes.get("zoomJourneyArrival").style.fontSize)>12);st.baseTimeFocusT=0;st.baseSpaceFocus=1;
    check("arrival bubble contains only location and date",nodes.get("zoomJourneyArrival").textContent===r[0].location+"\n"+r[0].yearLabel&&nodes.get("zoomJourneyArrival").style.opacity==="1");
    check("telemetry selection tracks arrival",st.selectedBeatId===r[0].beatId&&nodes.get("stepCounter").textContent.startsWith("ZOOM"));
    st.soniPitch=true;st.soniTimbre=true;st.soniHarmony=true;z.previewAudio();check("shared sonification receives conformed crew",audio.notes===1&&audio.last.companions===r[0].friends);st.curveMode=true;advance(20);check("curve pitch uses continuous glide",audio.glides>0);st.curveMode=false;st.soniPitch=false;st.soniTimbre=false;st.soniHarmony=false;
    advance(35);check("auto advances",z.inspect().index>=1);
    nodes.get("btnPlayTour").click();const a=z.inspect();advance(30);const b=z.inspect();check("pause freezes progress",a.index===b.index&&a.leg?.p===b.leg?.p);
    nodes.get("btnNextStep").click();advance(155);check("manual next finishes paused",!z.inspect().playing&&!z.inspect().leg&&z.inspect().index>a.index);
    advance(25);check("arrival bubble fades even when paused",nodes.get("zoomJourneyArrival").style.opacity==="0");
    const idx=z.inspect().index;nodes.get("btnPrevStepCompact").click();advance(155);check("shared previous steps back paused",z.inspect().index===idx-1&&!z.inspect().playing);
    nodes.get("btnZoomJourney").click();check("exit cancels animation and hides panel",z.inspect()===null&&pending.size===0&&nodes.get("zoomJourneyPanel").hidden);
    check("exit restores previous telemetry selection",st.selectedBeatId==="4"&&nodes.get("stepCounter").textContent==="NORMAL");
    check("exit restores Plot curve preference",st.curveMode===false);
    nodes.get("btnZoomJourneyCompact").click();filtered=tv.slice(0,2);for(const fn of docEvents.change)fn({});check("filter change exits stale session",z.inspect()===null);
    filtered=tv;reduced=true;st.curveMode=true;nodes.get("btnZoomJourney").click();check("reduced motion opens paused",!z.inspect().playing);
    nodes.get("btnNextStep").click();advance(1);check("reduced motion manual advance",z.inspect().index===1);st.curveMode=false;z.refresh();z.close();check("Plot curved preference restored after straight Zoom",st.curveMode===true);
    return {tests,routeCount:r.length,canvasCalls:calls};
}

const fs = require("node:fs"), path = require("node:path");
const root=path.join(__dirname,"..");
const result=runZoomChecks(fs.readFileSync(path.join(root,"index.html"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"data","doctor_01.json"),"utf8")));
console.log(JSON.stringify(result,null,2));
