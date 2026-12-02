(()=>{"use strict";if(!document.getElementById("inquiry"))return;
const $=id=>document.getElementById(id),ar=document.documentElement.lang==="ar",L=(en,a)=>ar?a:en,choices=$("inquiry-choices"),actions=$("inquiry-actions"),out=$("inquiry-output");
const node=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e;};
const link=(text,url)=>{const a=node("a",text);a.href=url;return a;};
const safe=u=>{try{const x=new URL(u,location.href);return x.protocol==="https:"||x.origin===location.origin;}catch{return false;}};
fetch("/khalid-saqr/data/inquiry.json").then(r=>{if(!r.ok)throw Error("Research unavailable");return r.json();}).then(data=>{
const entries=data.entries.filter(e=>!ar||e.ar),byKey=new Map(entries.map(e=>[e.key,e]));let current=byKey.get("blood")||entries[0],mode="observe",trail=[current.key];
const title=e=>ar?e.ar.title:e.title,desc=e=>ar?e.ar.description:e.description,limit=e=>ar?e.ar.limit:e.limit,page=e=>ar?e.ar.page:e.page;
function related(e){return entries.filter(x=>x.key!==e.key).map(x=>({e:x,topics:e.topics.filter(t=>x.topics.includes(t))})).filter(x=>x.topics.length).sort((a,b)=>b.topics.length-a.topics.length||a.e.key.localeCompare(b.e.key)).slice(0,5);}
function setCurrent(e){if(!e)return;current=e;if(trail[trail.length-1]!==e.key){trail.push(e.key);if(trail.length>12)trail.shift();}render();}
function list(items,ordered=false){const el=node(ordered?"ol":"ul");for(const i of items){const li=node("li");li.append(i);el.append(li);}return el;}
function heading(s){out.append(node("h3",s));}
function note(s){const p=node("p",s);p.className="inquiry-note";out.append(p);}
function sourceList(e){return list(e.evidence.filter(s=>safe(s.url)).map(s=>{const row=node("div");row.append(link(s.title,s.url),node("small",s.type));return row;}));}
function render(){const e=current;$("inquiry-title").textContent=title(e);$("inquiry-description").textContent=desc(e);$("inquiry-guide").href=page(e);$("inquiry-index").textContent=L("PHENOMENON / ","ظاهرة / ")+String(entries.indexOf(e)+1).padStart(2,"0");
choices.querySelectorAll("[data-inquiry]").forEach(a=>{if(a.dataset.inquiry===e.key)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});
actions.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.mode===mode)));
const index=entries.indexOf(e);$("inquiry-field").querySelectorAll("path").forEach((p,i)=>{const y=i*15,bend=20+index*3;p.setAttribute("d","M0 "+y+" C200 "+(y-bend*Math.sin(i*.45+index))+" 410 "+(y+bend*Math.cos(i*.3+index))+" 800 "+y);});
out.replaceChildren();
if(mode==="observe"){heading(L("The phenomenon","الظاهرة"));out.append(node("p",desc(e)),link(L("Read the scientific explanation ↗","اقرأ التفسير العلمي ↗"),page(e)));}
if(mode==="decompose"){heading(L("What to examine","ما ينبغي دراسته"));out.append(node("p",desc(e)));if(!ar)out.append(list(e.domains.map(d=>node("span",d))));out.append(link(L("Examine mechanisms and research methods ↗","تعرّف على الآليات ومناهج البحث ↗"),page(e)));note(L("The explanation distinguishes physical mechanisms from conceptual comparisons.","يميز الدليل بين الآليات الفيزيائية والمقارنات المفاهيمية."));}
if(mode==="connect"){heading(L("Where the question leads","إلى أين يقود السؤال"));const r=related(e);if(!r.length)out.append(node("p",L("Explore the research catalogue for more directions.","استكشف فهرس الأبحاث لمزيد من الأسئلة.")));else out.append(list(r.map(x=>{const row=node("div"),b=node("button",title(x.e));b.type="button";b.addEventListener("click",()=>{setCurrent(x.e);const a=choices.querySelector('[data-inquiry="'+x.e.key+'"]');if(a)a.focus();});row.append(b);if(!ar)row.append(node("small","Shared research topics: "+x.topics.map(t=>data.topics[t]||t).join(" · ")));return row;})));note(L("Shared topics suggest a direction for exploration, not scientific equivalence.","تشير الموضوعات المشتركة إلى مسارات للاستكشاف، ولا تعني التكافؤ العلمي."));}
if(mode==="challenge"){heading(L("What the evidence does not establish","ما لا تثبته الأدلة"));out.append(node("p",limit(e)),link(L("Read the scope and limitations ↗","اقرأ نطاق البحث وحدوده ↗"),page(e)));heading(L("Sources to inspect","مصادر للاطلاع"));out.append(sourceList(e));}
if(mode==="reconstruct"){heading(L("Your line of inquiry","مسار استقصائك"));out.append(list(trail.map(k=>{const x=byKey.get(k),row=node("div");row.append(link(title(x),page(x)),node("small",desc(x)));return row;}),true));note(L("This records questions explored, not a new scientific conclusion.","هذا سجل للأسئلة المستكشفة، وليس استنتاجاً علمياً جديداً."));const b=node("button",L("Start a fresh inquiry","ابدأ استقصاءً جديداً"));b.type="button";b.addEventListener("click",()=>{trail=[current.key];mode="observe";render();actions.querySelector("button").focus();});out.append(b);}
}
choices.replaceChildren();for(const e of entries){const a=link(ar?title(e):e.short,page(e));a.dataset.inquiry=e.key;a.addEventListener("click",ev=>{if(ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;ev.preventDefault();setCurrent(e);});choices.append(a);}
actions.hidden=false;actions.addEventListener("click",ev=>{const b=ev.target.closest("button[data-mode]");if(b){mode=b.dataset.mode;render();}});render();
}).catch(()=>{/* The static guide links remain available. */});
})();