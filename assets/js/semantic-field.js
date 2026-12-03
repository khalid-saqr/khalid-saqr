(()=>{"use strict";
const hosts=[...document.querySelectorAll("[data-semantic-field]")];if(!hosts.length)return;
const base="/khalid-saqr/",ns="http://www.w3.org/2000/svg",ar=document.documentElement.lang==="ar",L=(en,a)=>ar?a:en;
const el=(tag,text)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;return x;};
const svg=(tag,attrs)=>{const x=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>x.setAttribute(k,String(v)));return x;};
const link=(label,url)=>{const a=el("a",label);a.href=url;return a;};
const get=p=>fetch(base+p).then(r=>{if(!r.ok)throw Error(p);return r.json()});
Promise.all([get("data/atlas-view.json"),get("data/semantic-bridges.json"),get("graph/citations.json")]).then(([data,bridges,citations])=>{
const ts=data.topics,qs=data.questions,ps=data.papers,bs=new Map(bridges.bridges.map(b=>[b.explorerUrl.split("#connection-").pop(),b])),byTopic=new Map(ts.map(t=>[t.slug,t])),byPaper=new Map(ps.map(p=>[p.id,p])),label=t=>ar?t.ar:t.en;
const membership=new Map(ts.map(t=>[t.slug,new Set([...qs.filter(q=>q.topics.includes(t.slug)).map(q=>"q:"+q.key),...ps.filter(p=>p.topics.includes(t.slug)).map(p=>"p:"+p.id)])]));
function similarity(a,b){const x=membership.get(a),y=membership.get(b);let n=0;x.forEach(v=>{if(y.has(v))n++});return n/Math.max(1,new Set([...x,...y]).size)}

// A deterministic stress layout of the Jaccard distance matrix.
function terrainLayout(keys,similarity){
 const n=keys.length,points=keys.map((key,i)=>({key,x:Math.cos(i*2.399963)*Math.sqrt(i+1)*15,y:Math.sin(i*2.399963)*Math.sqrt(i+1)*15}));
 const pairs=[];for(let i=0;i<n;i++)for(let k=i+1;k<n;k++)pairs.push([i,k,1-similarity(keys[i],keys[k])]);
 for(let step=0;step<320;step++){const dx=Array(n).fill(0),dy=Array(n).fill(0);for(const [i,k,d] of pairs){const a=points[i],b=points[k],x=b.x-a.x,y=b.y-a.y,r=Math.max(.001,Math.hypot(x,y)),target=18+130*d,f=(r-target)/r*(.15+.85*(1-d));dx[i]+=x*f;dy[i]+=y*f;dx[k]-=x*f;dy[k]-=y*f}const rate=.16*(1-step/400);points.forEach((p,i)=>{p.x+=rate*dx[i]/n;p.y+=rate*dy[i]/n})}
 const minX=Math.min(...points.map(p=>p.x)),maxX=Math.max(...points.map(p=>p.x)),minY=Math.min(...points.map(p=>p.y)),maxY=Math.max(...points.map(p=>p.y)),factor=Math.min(500/Math.max(1,maxX-minX),300/Math.max(1,maxY-minY));
 return new Map(points.map(p=>[p.key,{x:320+(p.x-(minX+maxX)/2)*factor,y:205+(p.y-(minY+maxY)/2)*factor}]));
}
function densityContours(points){
 const step=10,nx=65,ny=42,sigma=33,values=Array.from({length:ny},(_,y)=>Array.from({length:nx},(_,x)=>points.reduce((sum,p)=>sum+p.weight*Math.exp(-((x*step-p.x)**2+(y*step-p.y)**2)/(2*sigma*sigma)),0)));
 const max=Math.max(...values.flat()),paths=[];if(!max)return paths;
 for(const fraction of [.12,.22,.34,.48,.64,.8]){const level=max*fraction;let d="";for(let y=0;y<ny-1;y++)for(let x=0;x<nx-1;x++){const corners=[[x*step,y*step,values[y][x]],[(x+1)*step,y*step,values[y][x+1]],[(x+1)*step,(y+1)*step,values[y+1][x+1]],[x*step,(y+1)*step,values[y+1][x]]],cross=[];for(let i=0;i<4;i++){const a=corners[i],b=corners[(i+1)%4];if((a[2]>=level)!==(b[2]>=level)){const f=(level-a[2])/(b[2]-a[2]);cross.push([a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])])}}for(let i=0;i+1<cross.length;i+=2)d+="M"+cross[i].map(v=>v.toFixed(1)).join(" ")+"L"+cross[i+1].map(v=>v.toFixed(1)).join(" ")+" ";}paths.push(d)}return paths;
}

const coordinates=terrainLayout(ts.map(t=>t.slug),similarity);
const contours=densityContours(ts.map(t=>({...coordinates.get(t.slug),weight:membership.get(t.slug).size})));
for(const host of hosts){const controls=host.querySelector(".semantic-interactive"),topic=host.querySelector("[data-field-topic]"),scale=host.querySelector("[data-field-scale]"),map=host.querySelector("[data-field-map]"),inspector=host.querySelector("[data-field-inspector]"),list=host.querySelector("[data-field-list]");let selected=null;for(const t of ts){const o=el("option",label(t));o.value=t.slug;topic.append(o)}
const initial=qs.find(q=>q.key===host.dataset.initial);const query=new URLSearchParams(location.search).get("topic");topic.value=byTopic.has(query)?query:(byTopic.has(host.dataset.topic)?host.dataset.topic:initial?.topics[0]||ts[0].slug);
function show(record,kind){selected={record,kind};inspector.replaceChildren();const title=kind==="topic"?label(record):kind==="question"?label(record):record.title;inspector.append(el("h3",title));if(kind==="topic"){const related=ts.filter(t=>t.slug!==record.slug&&similarity(record.slug,t.slug)>0).sort((a,b)=>similarity(record.slug,b.slug)-similarity(record.slug,a.slug));inspector.append(el("p",L("Related subjects share publications or research guides.","تربط الموضوعات ذات الصلة منشورات أو أدلة بحثية مشتركة.")));inspector.append(link(L("Search this subject","ابحث في هذا الموضوع"),base+"explore/?topic="+encodeURIComponent(record.slug)));inspector.append(el("h4",L("Related subjects","موضوعات مرتبطة")));const ul=el("ul");related.slice(0,6).forEach(t=>{const li=el("li");const b=el("button",label(t));b.type="button";b.onclick=()=>{topic.value=t.slug;render()};li.append(b);ul.append(li)});inspector.append(ul)}
if(kind==="question"){const b=bs.get(record.key);inspector.append(el("p",ar?record.arDescription:record.description));if(b){const p=el("p",b.relationship);p.lang="en";inspector.append(p,el("h4",L("Scope and limitations","النطاق والحدود")));const lim=el("p",b.limitations);lim.lang="en";inspector.append(lim)}inspector.append(link(L("Read the guide","اقرأ الدليل")+(ar&&!record.arPage?" (بالإنجليزية)":""),ar&&record.arPage?record.arPage:record.page));inspector.append(el("h4",L("Supporting sources","المصادر الداعمة")));const ul=el("ul");record.evidence.forEach(e=>{const li=el("li");li.append(link(e.title,e.url));ul.append(li)});inspector.append(ul)}
if(kind==="paper"){inspector.append(el("p",String(record.year)),link(L("View publication","عرض البحث"),record.url));if(record.doi){inspector.append(el("p"));inspector.append(link("DOI "+record.doi,"https://doi.org/"+record.doi))}const edges=citations.edges.filter(e=>e.sourcePublicationId===record.id||e.targetPublicationId===record.id);inspector.append(el("h4",L("Citation and reference relationships","العلاقات الببليوغرافية الموثقة")));const ul=el("ul");for(const e of edges.slice(0,12)){const other=byPaper.get(e.sourcePublicationId===record.id?e.targetPublicationId:e.sourcePublicationId);const li=el("li"),relation=e.relation==="bibliographicCoupling"?L("Shared reference","مرجع مشترك"):e.relation==="citationTitleYearMatch"?L("Citation matched by title and year","استشهاد مطابق بالعنوان والسنة"):L("Resolved DOI reference","مرجع بمعرف DOI");const direction=e.relation==="bibliographicCoupling"?"":e.sourcePublicationId===record.id?L(" — outgoing"," — صادر"):L(" — incoming"," — وارد");li.append(el("span",relation+direction+": "),link(other?.title||(e.sourcePublicationId===record.id?e.target:e.source),other?.url||(e.sourcePublicationId===record.id?e.target:e.source)));ul.append(li)}if(!edges.length)ul.append(el("li",L("No relationship recorded in this index.","لا توجد علاقة مسجلة في هذا الفهرس.")));inspector.append(ul)}}
let zoom=1,focusKey=null,compact=host.getBoundingClientRect().width<760;
const params=new URLSearchParams(location.search);
if(["topics","questions","papers"].includes(params.get("view")))scale.value=params.get("view");
function render(){const t=byTopic.get(topic.value),mode=scale.value,kind=mode==="topics"?"topic":mode==="questions"?"question":"paper";
 const items=mode==="topics"?[...ts].sort((a,b)=>(b.slug===t.slug?2:similarity(t.slug,b.slug))-(a.slug===t.slug?2:similarity(t.slug,a.slug))):mode==="questions"?qs.filter(x=>x.topics.includes(t.slug)):ps.filter(x=>x.topics.includes(t.slug)).sort((a,b)=>b.year-a.year);
 const center=coordinates.get(t.slug),s=svg("svg",{viewBox:"0 0 640 410",role:"group","aria-label":L("Interactive scientific atlas","أطلس علمي تفاعلي"),"data-atlas-scale":mode});
 s.append(svg("rect",{width:640,height:410,fill:"#fff"}));
 for(const [i,d] of contours.entries())s.append(svg("path",{d,fill:"none",stroke:"#1746a2","stroke-width":.65,opacity:.07,"data-density-contour":i}));
 const visible=kind==="topic"?items:items.slice(0,32);
 const point=x=>{if(kind==="topic")return coordinates.get(x.slug);const coords=x.topics.map(k=>coordinates.get(k)).filter(Boolean),i=visible.indexOf(x);const mean=coords.reduce((a,p)=>({x:a.x+p.x,y:a.y+p.y}),{x:0,y:0});const a=i*2.399963,r=9+6*Math.sqrt(i+1);return {x:Math.max(18,Math.min(622,mean.x/Math.max(1,coords.length)+r*Math.cos(a))),y:Math.max(18,Math.min(392,mean.y/Math.max(1,coords.length)+r*Math.sin(a)))}}; 
 const position=new Map(visible.map(x=>[kind==="topic"?x.slug:kind==="question"?x.key:x.id,point(x)]));
 if(kind==="topic"){for(const x of visible){const sim=similarity(t.slug,x.slug);if(x.slug===t.slug||sim<=0)continue;const p=point(x);s.append(svg("line",{x1:center.x,y1:center.y,x2:p.x,y2:p.y,stroke:"#8ba4c8","stroke-width":.8+sim,opacity:.38}))}}
 else{for(const x of visible){const p=point(x);s.append(svg("line",{x1:center.x,y1:center.y,x2:p.x,y2:p.y,stroke:"#1746a2","stroke-width":.8,opacity:.35}))}
 if(kind==="paper"){for(const e of citations.edges){const a=position.get(e.sourcePublicationId),b=position.get(e.targetPublicationId);if(!a||!b)continue;s.append(svg("line",{x1:a.x,y1:a.y,x2:b.x,y2:b.y,stroke:"#525b66","stroke-width":.85,"stroke-dasharray":e.relation==="bibliographicCoupling"?"2 4":"none",opacity:.55}))}}}
 const buttons=el("div");buttons.className="atlas-record-buttons";const marks=[];
 function activate(x,g,b){focusKey=kind==="topic"?x.slug:kind==="question"?x.key:x.id;marks.forEach(m=>{const active=m.g===g;m.g.setAttribute("aria-pressed",String(active));m.b.setAttribute("aria-pressed",String(active))});show(x,kind)}
 const placed=[];
 visible.forEach((x,i)=>{const p=point(x),name=kind==="paper"?x.title:label(x),g=svg("g",{role:"button",tabindex:0,"aria-label":name,"aria-pressed":"false",class:"atlas-map-node","data-node-key":kind==="topic"?x.slug:kind==="question"?x.key:x.id});const title=svg("title",{});title.textContent=name;g.append(title,svg("circle",{cx:p.x,cy:p.y,r:19,fill:"transparent",class:"atlas-node-hit"}));const fill=kind==="topic"&&x.slug===t.slug?"#17191c":"#1746a2";
 g.append(kind==="paper"?svg("rect",{x:p.x-4.5,y:p.y-4.5,width:9,height:9,fill}):kind==="question"?svg("path",{d:"M"+p.x+" "+(p.y-6)+" l6 6 -6 6 -6 -6Z",fill}):svg("circle",{cx:p.x,cy:p.y,r:x.slug===t.slug?8:4.5,fill,stroke:"#fff","stroke-width":1}));
 const activeLabel=kind==="topic"&&x.slug===t.slug;
 const short=String(i+1),w=22,lx=Math.max(13,Math.min(627,p.x+12)),ly=Math.max(14,Math.min(401,p.y-10));
 const txt=svg("text",{x:lx,y:ly,"text-anchor":"middle","class":"atlas-node-number"});txt.textContent=short;g.append(txt);
 if(activeLabel)g.setAttribute("data-primary-node","true");
 const b=el("button",(i+1)+". "+name);b.type="button";b.setAttribute("aria-pressed","false");b.onclick=()=>activate(x,g,b);g.addEventListener("click",()=>activate(x,g,b));g.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();activate(x,g,b)}});marks.push({g,b,x});s.append(g);buttons.append(b)});
 const tools=el("div");tools.className="atlas-map-controls";for(const [name,action] of [[L("Zoom in","تكبير"),()=>{zoom=Math.min(2.5,zoom+.25);setView()}],[L("Zoom out","تصغير"),()=>{zoom=Math.max(1,zoom-.25);setView()}],[L("Reset view","إعادة العرض"),()=>{zoom=1;setView()}]]){const b=el("button",name);b.type="button";b.onclick=action;tools.append(b)}
 function setView(){const w=640/zoom,h=410/zoom,x=Math.max(0,Math.min(640-w,center.x-w/2)),y=Math.max(0,Math.min(410-h,center.y-h/2));s.setAttribute("viewBox",[x,y,w,h].join(" "))}
 setView();map.replaceChildren(s,tools,buttons);list.replaceChildren();items.forEach(x=>{const li=el("li");li.append(link(kind==="paper"?x.title:label(x),kind==="paper"?x.url:kind==="question"?(ar&&x.arPage?x.arPage:x.page):base+"explore/?topic="+encodeURIComponent(x.slug)));list.append(li)});
 show(t,"topic");const previous=marks.find(m=>(kind==="topic"?m.x.slug:kind==="question"?m.x.key:m.x.id)===focusKey);if(previous)activate(previous.x,previous.g,previous.b);else if(kind==="topic"&&marks.length){marks[0].g.setAttribute("aria-pressed","true");marks[0].b.setAttribute("aria-pressed","true")}
 if(!items.length)map.append(el("p",L("No results for this view.","لا توجد سجلات في هذا العرض.")));
 const method=host.querySelector(".semantic-method");method.textContent=L("Select a numbered point or its matching item in the list. Lines show research connections, not causation.","اختر نقطة مرقمة أو العنصر المقابل في القائمة. تشير الخطوط إلى روابط بحثية لا علاقات سببية.");
 const share=el("a",L("Share this view","رابط الموضوع والعرض"));const url=new URL(location.href);url.searchParams.set("topic",t.slug);url.searchParams.set("view",mode);share.href=url.pathname+url.search;tools.append(share);
}
topic.onchange=()=>{zoom=1;focusKey=null;render()};scale.onchange=()=>{focusKey=null;render()};render();controls.hidden=false;host.querySelector("[data-field-fallback]").hidden=true; if(typeof ResizeObserver!=="undefined"){new ResizeObserver(entries=>{const next=entries[0].contentRect.width<760;if(next!==compact){compact=next;render()}}).observe(host)}}
}).catch(()=>{});
})();