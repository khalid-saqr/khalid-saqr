#!/usr/bin/env python3
"""Static checks for the public website. Run with Python 3.11+."""
import json, sys, re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from collections import Counter
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
BASE="https://khalid-saqr.github.io/"
PREFIX="/"
issues=[]
def check(ok,msg):
    if not ok: issues.append(msg)
def load(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__(convert_charrefs=True)
        self.path=path;self.url=BASE+path.relative_to(ROOT).as_posix().removesuffix("index.html")
        self.ids=[];self.refs=[];self.alt={};self.schema=[];self.canonical=[];self.h1=0;self.lang=None;self.dir=None;self.main=0;self.buffer=None;self.base=None
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="html":self.lang=a.get("lang");self.dir=a.get("dir")
        if tag=="h1":self.h1+=1
        if tag=="main":self.main+=1
        if a.get("id"):self.ids.append(a["id"])
        if tag=="base" and a.get("href"):self.base=a["href"]
        if tag=="link" and a.get("rel")=="canonical":self.canonical.append(a.get("href"))
        if tag=="link" and a.get("rel")=="alternate" and a.get("hreflang"):self.alt[a["hreflang"]]=a.get("href")
        for key in ("href","src","action"):
            if a.get(key):self.refs.append((tag,key,a[key]))
        if tag=="script" and a.get("type")=="application/ld+json":self.buffer=""
    def handle_data(self,text):
        if self.buffer is not None:self.buffer+=text
    def handle_endtag(self,tag):
        if tag=="script" and self.buffer is not None:
            try:self.schema.append(json.loads(self.buffer))
            except ValueError:issues.append(str(self.path)+": malformed JSON-LD")
            self.buffer=None
CEREBRO_PROJECT_URLS = frozenset(["https://khalid-saqr.github.io/cerebro/","https://khalid-saqr.github.io/cerebro/scholarly/","https://khalid-saqr.github.io/cerebro/connections/","https://khalid-saqr.github.io/cerebro/sitemap.xml","https://khalid-saqr.github.io/cerebro/articles/the-ai-mistake-i-see-smart-people-making/","https://khalid-saqr.github.io/cerebro/articles/why-ai-is-making-us-worse-at-thinking/","https://khalid-saqr.github.io/cerebro/articles/ai-will-never-save-science-from-fraud/","https://khalid-saqr.github.io/cerebro/articles/einsteins-make-terrible-edisons/","https://khalid-saqr.github.io/cerebro/articles/science-without-scientists/","https://khalid-saqr.github.io/cerebro/articles/science-in-the-crossfire/"])

def resolve(url,base):
    absolute=urljoin(base,url)
    if absolute in CEREBRO_PROJECT_URLS:return None
    u=urlsplit(absolute)
    if u.scheme not in ("http","https") or u.netloc!="khalid-saqr.github.io" or not u.path.startswith(PREFIX):return None
    rel=unquote(u.path[len(PREFIX):])
    path=ROOT/(rel+"index.html" if not rel or rel.endswith("/") else rel)
    return path,unquote(u.fragment)
def main():
    pages={p:Page(p) for p in ROOT.rglob("index.html") if ".git" not in p.parts and "node_modules" not in p.parts}
    local=0;frags=0
    for path,p in pages.items():
        name=path.relative_to(ROOT).as_posix()
        check(p.canonical==[p.url],name+": canonical mismatch")
        check(p.h1==1 and p.main==1 and "main" in p.ids,name+": main/H1")
        check(len(p.ids)==len(set(p.ids)),name+": duplicate IDs")
        check(p.lang in ("en","ar"),name+": language")
        check(p.lang!="ar" or p.dir=="rtl",name+": Arabic layout direction")
        for tag,key,url in p.refs:
            pair=resolve(url,urljoin(p.url,p.base) if p.base else p.url)
            if not pair:continue
            target,fragment=pair;local+=1
            check(target.is_file(),name+": missing path "+str(target.relative_to(ROOT)))
            if target in pages and fragment:
                frags+=1;check(fragment in pages[target].ids,name+": missing fragment "+url)
        if p.alt:
            check(p.alt.get(p.lang)==p.url,name+": missing self hreflang")
            for lang,url in p.alt.items():
                pair=resolve(url,p.url)
                if not pair or pair[0] not in pages:
                    issues.append(name+": missing alternate "+str(url));continue
                target=pages[pair[0]]
                if lang!="x-default":check(target.lang==lang,name+": alternate language mismatch")
                check(target.alt.get(p.lang)==p.url,name+": nonreciprocal hreflang "+str(url))
    sm=ET.parse(ROOT/"sitemap.xml")
    locs=[x.text for x in sm.findall(".//{*}loc")]
    check(len(locs)==len(set(locs)),"duplicate sitemap locations")
    for p in pages.values():check(p.url in locs,"missing sitemap "+p.url)
    g=load("graph/knowledge.json")["@graph"];ids={n["@id"] for n in g}
    check(len(ids)==len(g),"duplicate graph nodes")
    topics=load("data/research-topics.json")
    for e in topics["relationships"]:check(e["source"] in ids and e["target"] in ids,"missing topic endpoint")
    cat=load("data/research-catalogue.json");r=pages[ROOT/"research/index.html"];c=pages[ROOT/"collaborations/index.html"]
    check(len(cat["records"])==87 and len(topics["publications"])==87,"publication coverage")
    check(sum(p["citations"] for p in cat["records"])==2222,"citation total")
    for a in cat["records"]:check("p-"+a["id"] in r.ids,"missing publication "+a["id"])
    for a in cat["authors"]:
        if a["id"]!="23567148300":check("a-"+a["id"] in c.ids,"missing collaborator "+a["id"])
    check(len(load("data/featured-guides.json")["guides"])==8,"flagship guide count")
    root=pages[ROOT/"index.html"];bio=pages[ROOT/"biography/index.html"]
    check(root.schema[0]==load("data/person.schema.json"),"homepage identity record")
    check(bio.schema[0]["mainEntity"]["@id"]==BASE+"#khalid-saqr","biography identity")
    inquiry=load("data/inquiry.json")
    bridges=load("data/semantic-bridges.json")["bridges"]
    facts=load("data/facts.json")["researchImpact"]
    bridge_by_key={b["explorerUrl"].split("#connection-")[-1]:b for b in bridges}
    check(set(e["key"] for e in inquiry["entries"])==set(bridge_by_key),"inquiry guide coverage")
    for e in inquiry["entries"]:
        b=bridge_by_key[e["key"]]
        check(e["description"]==b["description"] and e["limit"]==b["limitations"],"inquiry scope mismatch")
        check({s["url"] for s in e["evidence"]}=={s["id"] for s in b["evidence"]},"inquiry evidence mismatch")
        check(bool(e["mechanisms"]),"missing inquiry mechanism")
        if e.get("ar"):check(bool(e["ar"]["mechanisms"]),"missing Arabic mechanisms")
    for p in ["index.html","ar/index.html"]:
        h=(ROOT/p).read_text(encoding="utf-8")
        panel=h.split('class="proof-panel impact-ledger"',1)[-1].split("</section>",1)[0]
        check("Google Scholar" in panel and "Scopus" in panel and panel.index("Google Scholar")<panel.index("Scopus"),"metric order "+p)
        for m in [facts["googleScholar"]["citations"],facts["googleScholar"]["hIndex"],facts["scopus"]["citations"],facts["scopus"]["hIndex"],facts["scopus"]["documents"]]:
            check("<strong>"+f"{m:,}"+"</strong>" in panel,"metric mismatch "+p)
    print(json.dumps({"pages":len(pages),"local_references":local,"cross_and_local_fragments":frags,"structured_data_blocks":sum(len(p.schema) for p in pages.values()),"topics":len(topics["topics"]),"topic_relationships":len(topics["relationships"]),"issues":issues},indent=2))
    return bool(issues)
if __name__=="__main__":sys.exit(main())
