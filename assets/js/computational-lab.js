(()=>{"use strict";
const tau=2*Math.PI,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const models={
 flow:{velocity:(y,t,a)=>Math.max(0,1-y*y)*(1+a*Math.sin(t)),profile:"u/U₀ = (1 − η²)(1 + a sin φ)"},
 waves:{velocity:(y,t,a)=>Math.sin(t)*(1-y*y)*a,profile:"u/U₀ = a sin φ (1 − η²)"},
 spectrum:{velocity:(y,t,a)=>Math.sin(2*t+y*3)+a*Math.sin(7*t+y*7),profile:"s = sin(2φ + 3η) + a sin(7φ + 7η)"},
 heat:{velocity:(y,t,a)=>a*(1-y)/2,profile:"T* = a(1 − η)/2"},
 market:{velocity:(y,t,a)=>Math.max(0,1-a*(y+1)/2),profile:"D* = 1 − a(η + 1)/2"}
};
function profile(model,phase,amplitude){return Array.from({length:81},(_,i)=>{const y=-1+i/40;return {y,v:models[model].velocity(y,phase,amplitude)}})}
const ar=document.documentElement.lang==="ar",L=(e,a)=>ar?a:e;
for(const host of document.querySelectorAll("[data-computational-lab]")){
 const key=host.dataset.computationalLab,m=models[key];if(!m)continue;
 const svg=host.querySelector("svg"),field=svg.querySelector("[data-field]"),plot=svg.querySelector("[data-profile]"),phase=host.querySelector("[data-phase]"),amp=host.querySelector("[data-amplitude]"),button=host.querySelector("[data-play]"),out=host.querySelector("[data-model-output]"),controls=host.querySelector("[data-model-controls]"),marker=svg.querySelector("[data-phase-marker]");
 let running=false,raf=0,last=0,visible=true;const reduced=matchMedia("(prefers-reduced-motion: reduce)");
 function render(){const t=Number(phase.value)*tau/360,a=Number(amp.value)/100;const samples=profile(key,t,a);const max=key==="spectrum"?2:2;
 plot.setAttribute("d",samples.map(({y,v},i)=>(i?"L":"M")+(470+v*65/max).toFixed(2)+" "+(150+y*105).toFixed(2)).join(" "));
 let html="";for(let row=0;row<15;row++){const y=-.94+row*1.88/14,v=m.velocity(y,t,a),py=150+y*105;for(let col=0;col<17;col++){const offset=key==="heat"||key==="market"?0:v*18*Math.sin(t);const x=25+((col*21+offset+360)%360);const r=key==="market"?1.5+2.5*v:1.6;const strength=clamp(Math.abs(v)/2,0,1);html+='<circle cx="'+x.toFixed(1)+'" cy="'+py.toFixed(1)+'" r="'+r.toFixed(1)+'" fill="'+(key==="heat"?"#b6ceff":v<0?"#93b9ff":"#dbe8ff")+'" opacity="'+(.22+.78*strength).toFixed(2)+'"/>';if(col%4===1&&Math.abs(v)>.04&&key!=="heat"&&key!=="market"){const len=clamp(v*15,-15,15);html+='<path d="M'+x.toFixed(1)+' '+py.toFixed(1)+'h'+len.toFixed(1)+'" stroke="#93b9ff" stroke-width="1.2"/>'}}}
 field.innerHTML=html;marker.setAttribute("cx",25+Number(phase.value)/360*360);host.querySelector("[data-phase-value]").textContent=phase.value+"°";host.querySelector("[data-amplitude-value]").textContent=a.toFixed(2);out.textContent=L("Centre value: ","قيمة المركز: ")+m.velocity(0,t,a).toFixed(3)+" · "+L("dimensionless","بلا أبعاد");}
 function stop(){running=false;cancelAnimationFrame(raf);button.textContent=L("Play","تشغيل");button.setAttribute("aria-pressed","false");}
 function tick(now){if(!running)return;if(now-last>=65){phase.value=(Number(phase.value)+3)%361;render();last=now;}raf=requestAnimationFrame(tick)}
 button.addEventListener("click",()=>{if(running){stop();return}if(!visible)return;running=true;button.textContent=L("Pause","إيقاف");button.setAttribute("aria-pressed","true");last=0;raf=requestAnimationFrame(tick)});
 for(const input of [phase,amp])input.addEventListener("input",()=>{stop();render()});
 host.querySelector("[data-reset]").addEventListener("click",()=>{stop();phase.value=90;amp.value=50;render()});
 if("IntersectionObserver" in window)new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(!visible)stop()},{threshold:.05}).observe(host);
 document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});reduced.addEventListener?.("change",()=>{if(reduced.matches)stop()});
 controls.hidden=false;render();
}
})();