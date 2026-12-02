(() => {
  const root=document.querySelector(".research-catalogue"); if(!root)return;
  const controls=root.querySelector(".research-controls");
  if(!controls)return;
  const cards=[...root.querySelectorAll(".research-paper")];
  const q=root.querySelector("#paper-search"), yr=root.querySelector("#paper-year"), country=root.querySelector("#paper-country"), collaborator=root.querySelector("#paper-author"), topic=root.querySelector("#paper-topic"), fund=root.querySelector("#paper-funding"), sort=root.querySelector("#paper-sort"), count=root.querySelector("#paper-count"), list=root.querySelector("#paper-list");
  const params=new URLSearchParams(location.search);
  if(params.has("author")&&[...collaborator.options].some(o=>o.value===params.get("author")))collaborator.value=params.get("author");
  if(params.has("country")&&[...country.options].some(o=>o.value===params.get("country")))country.value=params.get("country");
  function update(){
    const needle=q.value.trim().toLocaleLowerCase();
    let visible=0;
    cards.forEach(card=>{
      const ok=(!needle||card.textContent.toLocaleLowerCase().includes(needle))&&(!yr.value||card.dataset.year===yr.value)&&(!country.value||card.dataset.countries.split("|").includes(country.value))&&(!collaborator.value||card.dataset.authors.split("|").includes(collaborator.value))&&(!topic.value||card.dataset.topics.split("|").includes(topic.value))&&(!fund.checked||card.dataset.funded==="true");
      card.hidden=!ok; if(ok)visible++;
    });
    const ordered=[...cards].sort((a,b)=>sort.value==="citations"?Number(b.dataset.citations)-Number(a.dataset.citations)||Number(b.dataset.year)-Number(a.dataset.year):Number(b.dataset.year)-Number(a.dataset.year)||Number(b.dataset.citations)-Number(a.dataset.citations));
    ordered.forEach(c=>list.append(c));count.textContent=visible+" of "+cards.length+" publications";
  }
  controls.addEventListener("input",update);
  controls.addEventListener("change",update);
  controls.hidden=false;update();
})();