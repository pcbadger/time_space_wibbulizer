"use strict";
// Dependency-free model and simulated Canvas/RAF test; not a browser visual test.

function runZoomChecks(html, raw) {
    const scale=html.match(/const MAX_JOURNEY_FOCUS_NODE_SCALE\s*=\s*[\d.]+;/)[0];
    const label=html.slice(html.indexOf("function updateZFocusLabel()"),html.indexOf("function updateEffectiveFocus()"));
    const years=html.slice(html.indexOf("function formatAnchorYear("),html.indexOf("function updateTimeFocusLabel("))+html.slice(html.indexOf("function compactYearLabel("),html.indexOf("function updateInspector("));
    const anchor=html.match(/const ANCHOR_YEAR\s*=\s*[\d.]+;/)[0];
    const source=anchor+years+scale+"\n"+label+"\n"+html.slice(html.indexOf("        window.GraphLordZoom ="),html.indexOf('        if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bootApp);'));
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
    for(const id of ["pulseSpeedVal","lineWidthToggle","pulseSpeedSlider","btnZoomJourney","btnZoomJourneyCompact","btnPrevStep","btnNextStep","btnPrevStepCompact","btnNextStepCompact","btnPlayTourStatic","btnPlayTourStatic","btnPlayTourCompact","btnPlayTourStaticCompact","btnPulseTrace","btnPulseTraceCompact","btn3D","stepCounter","btnSplineCurve","btnZoomPortraits","btnZoomPortraitsCompact","threeDPopupPanel","timeFocusVal","zFocusSlider","zFocusTrack","zFocusVal","magnifySlider"])make(id);
    for(const id of ["lineWidthToggle","pulseSpeedSlider"]){const n=nodes.get(id);if(n&&!n.parentElement)n.parentElement={style:{display:""}};}
    const doc={createElement:()=>make(),getElementById:id=>nodes.get(id),addEventListener:(k,fn)=>(docEvents[k]??=[]).push(fn)};
    const win={devicePixelRatio:1,matchMedia:()=>({matches:reduced}),addEventListener(){}};
    const all=raw.beats.map(b=>({...b,beatId:b.id,isVariant:b.plotScope==="variant"||(b.flags||[]).includes("variant"),isEcho:(b.flags||[]).includes("echo"),isRegen:(b.flags||[]).includes("regen"),castUnknown:!b.friends&&!b.foes&&!b.companions,zoomCastKnown:Boolean(b.friends||b.foes||b.companions)}));
    const tv=all.filter(b=>b.category==="tv");let filtered=tv;
    const transform=y=>{const delta=y-1963.896;return Math.sign(delta)*Math.log10(1+Math.abs(delta)/50)};
    const req=fn=>{const id=nextId++;pending.set(id,fn);return id},cancel=id=>pending.delete(id);
    const advance=n=>{for(let i=0;i<n;i++){clock+=80;const callbacks=[...pending.values()];pending.clear();callbacks.forEach(f=>f(clock));}};
    const st={pulseSpeed:1,pulseAnimId:null,threeDAutoSpin:false,selectedBeatId:"4",baseTimeFocusT:0,baseSpaceFocus:1,curveMode:false,fadeEnabled:false,soniPitch:false,soniTimbre:false,soniHarmony:false,lineWidthScale:1,threeDMode:false,threeDRotationX:0,threeDRotationY:0,threeDRotationZ:0,baseZFocusT:0};
    const audio={notes:0,glides:0,stops:0,last:null,updateContinuousGlide(b){this.glides++;this.last=b;},stopContinuousGlide(){this.stops++;}};
    new Function("window","document","canvasWrapper","state","SPATIAL_BANDS","COMPANION_WORLDLINES","symlogTransform","getFilteredBeats","stopTour","togglePulse","stop3DAutoSpin","resizeAndRender","updateInspector","syncPlaybackUI","telemetrySynth","sonifyBeat","updateEffectiveFocus","requestAnimationFrame","cancelAnimationFrame","performance","maxFocusDial","setMaxFocusBoost","magnifySlider","syncGraphFadeControl","updateSpeedLever","syncLever",source)(win,doc,wrapper,st,Array.from({length:17},(_,i)=>({band:i-3,label:"Band "+(i-3)})),[],transform,()=>filtered,()=>{},()=>{},()=>{},()=>{},b=>{st.selectedBeatId=b.beatId;},()=>{nodes.get("stepCounter").textContent="NORMAL";},audio,b=>{audio.notes++;audio.last=b;},()=>{},req,cancel,{now:()=>clock},{previousElementSibling:{textContent:"MAX FOCUS"}},v=>{st.lastDialValue=v;},nodes.get("magnifySlider"),()=>{},()=>{},()=>{});   // stand-ins for the page's Embiggen dial (Zoom relabels it and sets its value)
    const z=win.GraphLordZoom,r=z.routeOf(filtered),frames=z.buildFrames(r,[]),tests=[];
    const R=[r.find(x=>x.id==="1a"),r.find(x=>x.id==="1b"),r.find(x=>x.id==="2")];   // fixtures by ID: the route no longer starts at 1a (it now starts with The Five Doctors Special Edition)
    const check=(label,pass)=>{tests.push([label,!!pass]);if(!pass)throw Error(label);};
    check("Zoom accepts Sixteen and future numbered Doctors without including spin-offs",
        z.routeOf(["16th Doctor","17th Doctor","Spin-Offs"].map(doctor=>({...R[0],doctor}))).length===2);
    const at=id=>frames.find(f=>f.beat.id===id);
    nodes.get("btn3D").addEventListener("click",()=>{st.threeDMode=!st.threeDMode;if(!st.threeDMode)st.threeDRotationX=st.threeDRotationY=st.threeDRotationZ=0;z.refresh();});
    check("personal depth follows beat sequence, not calendar order",frames[0].pos.z===0&&frames.slice(1).every((f,i)=>f.pos.z-frames[i].pos.z===z.personalGap(frames[i].beat,f.beat)));
    const iUC=frames.findIndex(f=>f.beat.id==="1a"),iUD=frames.findIndex(f=>f.beat.id==="2");
    // Timeline revision 1 puts the second catalogue occurrence of part 1
    // beside it. Keep testing each leg and reject any unrelated interloper.
    const endUC=frames.findIndex(f=>f.beat.id==="1b");
    const opening=frames.slice(iUC,endUC+1);
    const expectedOpening=raw.timelineRevision===1 ? "1a,1a/r78Firs,1b" : "1a,1b";
    check("TV-only route preserves both parts and the expected catalogue occurrences",
        iUC>=0 && endUC>iUC && opening.map(f=>f.beat.id).join(",")===expectedOpening);
    check("same-story TV legs have half spacing and different stories full spacing",
        opening.slice(1).every((f,i)=>f.pos.z-opening[i].pos.z===.5) &&
        iUD>endUC && frames[iUD].pos.z-frames[iUD-1].pos.z===1);
    const storySample={series:"1st Doctor",category:"tv",storyId:"ABC",title:"Story (part 1)"};
    check("explicit story ID takes precedence over titles",z.sameStory(storySample,{...storySample,title:"Different title"})&&!z.sameStory(storySample,{...storySample,storyId:"XYZ"}));
    check("legacy title grouping is scoped by incarnation and medium",z.sameStory({...storySample,storyId:""},{...storySample,storyId:"",title:"Story (part 2)"})&&!z.sameStory(storySample,{...storySample,category:"audio"})&&!z.sameStory(storySample,{...storySample,series:"2nd Doctor"}));
    check("missing story titles do not create short gaps",z.personalGap({series:"1st Doctor",category:"tv"},{series:"1st Doctor",category:"tv"})===1);
    const importSource=html.slice(html.indexOf("function normalizeImportedBeat("),html.indexOf("// A file with",html.indexOf("function normalizeImportedBeat(")));
    const normalize=new Function("inferCategoryFromLegacy","normalizeTransit","remapLegacySpaceY",importSource+";return normalizeImportedBeat;")((b)=>b.category,x=>x,x=>x);
    check("runtime importer preserves story IDs",normalize({...storySample,year:1,y:0},0).storyId==="ABC"&&normalize({title:"Legacy"},1).storyId==="");
    check("non-plot variants and echoes filtered",r.every(x=>!x.isVariant&&!x.isEcho&&!x.branchId));
    check("Marco Polo local transit path",at("4b").paths.some(x=>x.to.name==="Ian Chesterton"&&x.style==="local")&&JSON.stringify(z.dash.local)!==JSON.stringify(z.dash.vortex));
    const susan=at("10b").actors.get("susan foreman");
    check("Susan placed at explicit farewell",susan.status==="farewell"&&!susan.present&&susan.pos.y===at("10b").pos.y);
    check("Susan remains parked without independent branch",at("11").actors.get("susan foreman").pos.y===susan.pos.y&&at("11").actors.get("susan foreman").pos.z===susan.pos.z&&!at("11").actors.get("susan foreman").present);
    check("Vicki joins at Rescue",at("11").actors.get("vicki pallister").present&&!at("10b").actors.has("vicki pallister"));
    check("unknown cast does not infer travel",z.buildFrames([{...R[0],beatId:"A"},{...R[1],beatId:"B",friends:"",foes:"",companions:"Solo",castUnknown:true,zoomCastKnown:false}],[])[1].actors.get("ian chesterton").status==="cast unknown");
    // Use the source farewell coordinates so date corrections do not invalidate the fixture.
    const farewell=r.find(b=>b.id==="10b");
    const branchAt=(year,y)=>z.buildFrames(r,[{id:"Susan Foreman",points:[{year,y},{year:2200,y:1.5}]}]);
    const br=branchAt(farewell.year,farewell.y);
    const wrongPlace=branchAt(farewell.year,Number(farewell.y)+1);
    const wrongYear=branchAt(Number(farewell.year)+1,farewell.y);
    const next=br.findIndex(f=>f.beat.id==="10b")+1;
    check("same year alone cannot start an independent branch",wrongPlace[next].actors.get("susan foreman").pos.y===susan.pos.y);
    check("same place alone cannot start an independent branch",wrongYear[next].actors.get("susan foreman").pos.year===susan.pos.year);
    check("anchored independent branch progresses",br[next].actors.get("susan foreman").pos.year===2200);
    const t=at("4b").actors.get("@tardis");check("TARDIS local movement follows by display default",t.present&&t.status==="inferred position");
    check("vortex and unknown transit solid, local distinct",z.dash.vortex.length===0&&z.dash.unknown.length===0&&z.dash.local.length>0);
    const blank=z.buildFrames([R[0],{...R[1],transit:"",note:"",event:"",location:"unknown"}],[])[1];
    check("blank transit retains TARDIS without claiming source evidence",blank.actors.get("@tardis").present&&blank.actors.get("@tardis").status==="inferred position"&&blank.paths.some(p=>p.to.kind==="tardis"&&p.style==="vortex"));
    const sep=z.buildFrames([R[0],{...R[1],transit:"local",note:"The Doctor leaves the TARDIS behind.",event:"",location:"unknown"}],[])[1];
    check("explicit separation still parks TARDIS",!sep.actors.get("@tardis").present&&sep.actors.get("@tardis").pos.year===R[0].year);
    const linear=z.buildFrames([{...R[0],year:1000},{...R[1],year:2000},{...R[2],year:3000}],[]);
    check("linear time preserves equal year distances",linear[1].pos.x-linear[0].pos.x===linear[2].pos.x-linear[1].pos.x&&linear[0].pos.x===1000);
    const sc=z.linearScale(linear[0].pos,linear[1].pos,900,520);
    const camera={x:1963,y:1,z:27},rot={x:.26,y:.38,z:.12};
    const cp=z.projectJourney(camera,camera,900,520,sc,rot);check("3D rotation keeps camera at exact centre",cp.x===450&&cp.y===249.6&&cp.depth===0);
    const depthNear=z.projectJourney({...camera,z:28},camera,900,520,sc,{x:0,y:Math.PI/2,z:0},32),depthFar=z.projectJourney({...camera,z:29},camera,900,520,sc,{x:0,y:Math.PI/2,z:0},32);
    const chaseFrames=[{pos:{x:0,y:0,z:0},continuous:false},{pos:{x:100,y:10,z:1},continuous:true},{pos:{x:0,y:20,z:2},continuous:true}];
    const heading=z.headingFor(chaseFrames,1,.5,1,sc,32,false),reverse=z.headingFor(chaseFrames,1,.5,-1,sc,32,false);
    check("chase follows forward and reverse tangent",Math.abs(Math.abs(z.angleDelta(reverse.yaw,heading.yaw))-Math.PI)<1e-9&&heading.pitch!==reverse.pitch);
    const startPose={yaw:0,pitch:0,bank:0},target={yaw:1.4,pitch:.7},swing=z.chaseStep(startPose,target,80);
    check("chase turns smoothly with bounded banking",swing.yaw>0&&swing.yaw<target.yaw&&swing.pitch>0&&swing.pitch<target.pitch&&Math.abs(swing.bank)>0&&Math.abs(swing.bank)<.16);
    let settled=swing;for(let i=0;i<100;i++)settled=z.chaseStep(settled,target,80);
    check("chase settles behind travel with bank returning to zero",Math.abs(z.angleDelta(target.yaw,settled.yaw))<1e-6&&Math.abs(settled.pitch-target.pitch)<1e-6&&Math.abs(settled.bank)<1e-6);
    const wrap=z.chaseStep({yaw:Math.PI-.02,pitch:0,bank:0},{yaw:-Math.PI+.02,pitch:0},80);check("chase crosses angle wrap by shortest turn",wrap.yaw>Math.PI-.02&&wrap.yaw<Math.PI+.02);
    const snap=z.chaseStep(startPose,target,0,true);check("reduced motion snaps chase orientation",snap.yaw===target.yaw&&snap.pitch===target.pitch&&snap.bank===0);
    const chaseRotation={x:0,y:0,z:0,chase:heading};const chaseCenter=z.projectJourney(camera,camera,900,520,sc,{...chaseRotation,chase:{...heading,bank:0}},32);check("chase rotation retains exact camera centre",chaseCenter.x===450&&chaseCenter.y===249.6&&chaseCenter.depth===0);
    const forward=z.projectJourney(chaseFrames[1].pos,chaseFrames[0].pos,900,520,sc,{...chaseRotation,chase:{...heading,bank:0}},32);check("chase faces along travel direction from behind",forward.depth>0&&forward.y<249.6);
    const cam={x:0,y:0,z:0},view={x:0,y:0,z:0};
    const p0=z.makeJourneyProject(cam,900,520,sc,view,32),p1=z.makeJourneyProject({...cam,z:4},900,520,sc,view,32);
    const landmark={x:100,y:1,z:12},before=p0(landmark),after=p1(landmark);
    check("forward travel produces optical flow of world-fixed landmarks",after.x>before.x&&after.y<before.y&&after.depth<before.depth);
    const pc=p1({...cam,z:4});check("fixed lens retains Doctor centre and magnification",pc.x===450&&pc.y===249.6&&Math.abs(p1({x:100,y:0,z:4}).x-550)<1e-9);
    check("behind-eye geometry is excluded",!Number.isFinite(p0({x:100,y:0,z:-100}).x)&&p0.segment({x:0,y:0,z:-100},{x:1,y:1,z:-80})===null);
    const cross=p0.segment({x:20,y:0,z:-100},{x:20,y:0,z:10});
    check("near-plane crossing clipped before perspective division",cross&&cross.every(p=>Number.isFinite(p.x)&&Number.isFinite(p.y)&&p.depth>=-550.00001));
    check("far grid segments clipped without clipping story trails",p0.segment({x:0,y:0,z:100},{x:1,y:0,z:101},2000)===null&&p0.segment({x:0,y:0,z:100},{x:1,y:0,z:101})!==null);
    const hugeClip=p0.segment({x:-1e12,y:0,z:0},{x:1e12,y:0,z:0});
    check("cosmic-length segment clips to bounded screen coordinates",hugeClip&&hugeClip.every(p=>Math.abs(p.x)<1000&&Number.isFinite(p.y)));
    const gridSet=(center,radius=350)=>{const m=new Map();z.gridGeometry(center,sc,32,radius,(a,b,strong)=>{
        const axis=a.x!==b.x?"x":a.y!==b.y?"y":"z";
        const key=axis+":"+(axis==="x"?a.y+":"+a.z:axis==="y"?a.x+":"+a.z:a.x+":"+a.y);
        m.set(key,strong);
    });return m;};
    const denseGrid=(center,radius)=>{
        const bounds=(v,step,scale)=>[Math.floor((v-radius/scale)/step),Math.ceil((v+radius/scale)/step)];
        const [xl,xh]=bounds(center.x,100,sc.sx),[yl,yh]=bounds(center.y,1,sc.sy),[zl,zh]=bounds(center.z,4,32);
        const m=new Map();
        for(let z=zl;z<=zh;z++)for(let y=yl;y<=yh;y++)m.set("x:"+y+":"+(z*4),y%5===0&&z%5===0);
        for(let z=zl;z<=zh;z++)for(let x=xl;x<=xh;x++)m.set("y:"+(x*100)+":"+(z*4),x%5===0&&z%5===0);
        for(let x=xl;x<=xh;x++)for(let y=yl;y<=yh;y++)m.set("z:"+(x*100)+":"+y,x%5===0&&y%5===0);
        return m;
    };
    const gridA=gridSet({x:99.9,y:.99,z:3.99}),gridB=gridSet({x:100.1,y:1.01,z:4.01});
    const common=[...gridA.keys()].filter(k=>gridB.has(k));
    check("grid identities and major-line phase remain fixed across cell boundaries",common.length>10&&common.every(k=>gridA.get(k)===gridB.get(k)));
    const samples=[{x:1963.896,y:0,z:0},{x:-100000.2,y:-2.7,z:19.9},{x:1e9+99.9,y:12.5,z:49.9}];
    const densities=samples.map(center=>{
        const old=denseGrid(center,1500),now=gridSet(center,1500);
        const oldMajor=[...old].filter(([,major])=>major),newMajor=[...now].filter(([,major])=>major);
        const minorBefore=old.size-oldMajor.length,minorAfter=now.size-newMajor.length;
        return {allMajor:oldMajor.length===newMajor.length&&oldMajor.every(([key])=>now.get(key)===true),minorRatio:minorAfter/minorBefore,subset:[...now].every(([k,v])=>old.get(k)===v)};
    });
    check("all dated major lattice lines preserved",densities.every(d=>d.allMajor&&d.subset));
    check("roughly one quarter of original minor lines retained at positive and negative coordinates",densities.every(d=>d.minorRatio>.23&&d.minorRatio<.27));
    const da=denseGrid({x:99.9,y:.99,z:3.99},350),db=denseGrid({x:100.1,y:1.01,z:4.01},350);
    check("minor line visibility phase does not change across grid cells",[...da.keys()].filter(k=>db.has(k)).every(k=>gridA.has(k)===gridB.has(k)));
    const gridFlat=z.makeJourneyProject(cam,900,520,sc,null,32);
    check("2D remains linear and unwarped",gridFlat(landmark).x===550&&gridFlat(landmark).y===189.6);
    check("orthographic personal depth remains linear",Math.abs(depthNear.x-482)<1e-9&&Math.abs(depthFar.x-514)<1e-9);
    const flat=z.projectJourney({x:1964,y:2,z:29},camera,900,520,sc,null);check("2D projection unchanged by depth",flat.x===451&&flat.y===189.6);
    const curveMid=z.curvePoint(frames,iUC+1,.5,true);check("personal depth interpolates with weighted route",Math.abs(curveMid.z-(frames[iUC].pos.z+.25))<1e-9);
    st.baseZFocusT=1;check("Z focus adjusts depth independently",z.depthScale()===384&&z.linearScale().sx===1&&z.linearScale().sy===60);st.baseZFocusT=0;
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
    check("no synthetic jump across skipped Doctors",!z.buildFrames([{...R[0],isRegen:true},{...R[1],doctor:"4th Doctor",series:"4th Doctor"}],[])[1].continuous);
    check("regeneration link for next incarnation",z.buildFrames([{...R[0],isRegen:true},{...R[1],doctor:"2nd Doctor",series:"2nd Doctor"}],[])[1].continuous);
    nodes.get("btnZoomJourney").click();const selIdx=r.findIndex(x=>x.id==="4");check("open starts at the selected beat (here 4) and playing",selIdx>0&&z.inspect().index===selIdx&&z.inspect().playing);
    nodes.get("btn3D").click();check("3D toggles during active Zoom without restarting",st.threeDMode&&z.inspect().index===selIdx&&z.inspect().playing&&nodes.get("threeDPopupPanel").style.zIndex==="50"&&z.inspect().chase?.target!==null);
    const chaseBefore=z.inspect().chase.pose;advance(5);check("live camera swings toward heading without changing magnification",z.inspect().chase.pose.yaw!==chaseBefore.yaw&&z.linearScale().sx===1&&z.linearScale().sy===60);
    check("Zoom opens with an independent Z readout",nodes.get("zFocusVal").textContent==="1.0×");
    st.baseZFocusT=.5;z.refresh();
    check("Z focus changes depth without changing time focus",st.baseTimeFocusT===0&&z.depthScale()>32&&!nodes.get("timeFocusVal").textContent.includes("ZOOM Z"));
    st.baseZFocusT=0;
    nodes.get("btn3D").click();check("return to 2D during Zoom without restarting",!st.threeDMode&&z.inspect().index===selIdx&&nodes.get("threeDPopupPanel").style.zIndex==="");
    check("Zoom starts curved independent of Plot preference",st.curveMode===true&&nodes.get("btnSplineCurve").className==="phys-btn state-highlight");
    check("emoji button and live counters",nodes.get("btnZoomJourney").textContent==="🧐"&&nodes.get("zoomJourneyYear").textContent===z.yearText(r[selIdx].year)&&nodes.get("zoomJourneyMiles").textContent===z.mileage(r[selIdx].y));
    st.baseTimeFocusT=.5;st.baseSpaceFocus=2;z.refresh();check("focus changes without resetting route",z.linearScale().sx===10&&z.linearScale().sy===120&&z.inspect().index===selIdx&&parseFloat(nodes.get("zoomJourneyArrival").style.fontSize)>12);st.baseTimeFocusT=0;st.baseSpaceFocus=1;
    check("arrival bubble contains only location and date at half opacity",nodes.get("zoomJourneyArrival").textContent===r[selIdx].location+"\n"+r[selIdx].yearLabel.split("(")[0].trim()&&nodes.get("zoomJourneyArrival").style.opacity==="0.5");
    check("telemetry selection tracks arrival",st.selectedBeatId===r[selIdx].beatId&&nodes.get("stepCounter").textContent.startsWith("ZOOM"));
    st.soniPitch=true;st.soniTimbre=true;st.soniHarmony=true;z.previewAudio();check("shared sonification receives conformed crew",audio.notes===1&&audio.last.companions===R[0].friends);st.curveMode=true;advance(20);check("curve pitch uses continuous glide",audio.glides>0);st.curveMode=false;st.soniPitch=false;st.soniTimbre=false;st.soniHarmony=false;
    advance(35);check("auto advances",z.inspect().index>=1);
    nodes.get("btnPlayTourStatic").click();const a=z.inspect();advance(30);const b=z.inspect();check("pause freezes progress",a.index===b.index&&a.leg?.p===b.leg?.p);
    nodes.get("btnNextStep").click();advance(155);check("manual next finishes paused",!z.inspect().playing&&!z.inspect().leg&&z.inspect().index>a.index);
    advance(25);check("arrival bubble fades even when paused",nodes.get("zoomJourneyArrival").style.opacity==="0");
    const idx=z.inspect().index;nodes.get("btnPrevStepCompact").click();advance(155);check("shared previous steps back paused",z.inspect().index===idx-1&&!z.inspect().playing);
    nodes.get("btn3D").click();check("3D can enable while paused",st.threeDMode&&!z.inspect().playing&&z.inspect().index===idx-1);
    const paused=z.inspect().index;advance(30);check("chase settles during pause without advancing",z.inspect().index===paused&&!z.inspect().playing&&Math.abs(z.angleDelta(z.inspect().chase.target.yaw,z.inspect().chase.pose.yaw))<.01);
    nodes.get("btnZoomJourney").click();check("exit cancels animation and hides panel",z.inspect()===null&&pending.size===0&&nodes.get("zoomJourneyPanel").hidden);
    check("exit restores previous telemetry selection",st.selectedBeatId==="4"&&nodes.get("stepCounter").textContent==="NORMAL");
    check("exit restores Plot curve preference",st.curveMode===false);
    check("exit preserves existing 3D mode and restores D-pad layer",st.threeDMode&&nodes.get("threeDPopupPanel").style.zIndex==="");
    nodes.get("btnZoomJourney").click();check("Zoom also opens when 3D was already active",st.threeDMode&&z.inspect().index===selIdx&&nodes.get("threeDPopupPanel").style.zIndex==="50");z.close();st.threeDMode=false;
    nodes.get("btnZoomJourneyCompact").click();filtered=tv.slice(0,2);for(const fn of docEvents.change)fn({});check("filter change exits stale session",z.inspect()===null);
    filtered=tv;reduced=true;st.curveMode=true;nodes.get("btnZoomJourney").click();check("reduced motion opens paused",!z.inspect().playing);
    nodes.get("btnNextStep").click();advance(1);check("reduced motion manual advance",z.inspect().index===selIdx+1);st.curveMode=false;z.refresh();z.close();check("Plot curved preference restored after straight Zoom",st.curveMode===true);
    return {tests,routeCount:r.length,canvasCalls:calls};
}

const fs = require("node:fs"), path = require("node:path");
const root=path.join(__dirname,"..");
const result=runZoomChecks(fs.readFileSync(path.join(root,"index.html"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"data","doctor_01.json"),"utf8")));
console.log(JSON.stringify(result,null,2));
