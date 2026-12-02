"""Static release checks for search discovery and visitor-facing copy."""
import re
from build_atlas_view import build, load
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
BASE="https://khalid-saqr.github.io/khalid-saqr/"
def urls(name):
    return [n.text for n in ET.parse(ROOT/name).findall(".//{*}loc")]
def main():
    pages=urls("sitemap.xml")
    resources=urls("sitemap-resources.xml")
    expected={BASE+p.relative_to(ROOT).as_posix().removesuffix("index.html") for p in ROOT.rglob("index.html") if ".git" not in p.parts and "node_modules" not in p.parts}
    assert set(pages)==expected, (set(pages)-expected,expected-set(pages))
    assert len(pages)==len(set(pages)) and not set(pages)&set(resources)
    assert all(u.startswith(BASE) and (ROOT/u[len(BASE):]).is_file() for u in resources)
    guide=(ROOT/"llms.txt").read_text(encoding="utf-8")
    for u in pages:
        if re.search(r"/(?:knowledge|connections)/[^/]+/$",u): assert u in guide,u
    assert guide==(ROOT/"content/llms.md").read_text(encoding="utf-8")
    for p in ["index.html","ar/index.html","assets/js/atlas.js"]:
        s=(ROOT/p).read_text(encoding="utf-8")
        assert "Pause rotation" not in s and "Resume rotation" not in s,p
    assert "delay=5000" in (ROOT/"assets/js/atlas.js").read_text()
    atlas=load("data/atlas-view.json")
    assert build(atlas)==atlas,"Atlas projection must be regenerated from the canonical graph"
    citation=load("graph/citations.json")
    sections=load("data/citation-sections.json")
    ids={p["id"] for p in citation["publications"]}
    assert set(sections)==ids=={p["id"] for p in atlas["papers"]}
    assert all(e["sourcePublicationId"] in ids for e in citation["edges"])
    assert all(e.get("targetPublicationId",e["sourcePublicationId"]) in ids for e in citation["edges"])
    for pid,section in sections.items():
        page=(ROOT/"research"/"papers"/pid/"index.html").read_text(encoding="utf-8")
        assert section in page, "Missing or stale citation section "+pid
    demand=load("data/search-demand.json")["queries"]
    assert len({q["query"].casefold() for q in demand})==len(demand)
    assert all(q["destination"] in pages for q in demand)
    doi=load("graph/doi-references.json")
    assert len(doi["records"])==len({r["doi"].lower() for r in doi["records"]})==sum(bool(p["doi"]) for p in atlas["papers"])
    assert len({(e["source"],e["target"]) for e in doi["edges"]})==len(doi["edges"])
    assert all(e["sourcePublicationId"] in ids for e in doi["edges"])
    assert all(e["url"] in pages for e in load("data/discovery-index.json")["entries"])
    print(f"Discovery verified: {len(pages)} HTML pages; {len(resources)} research resources; complete guide links.")
if __name__=="__main__":main()
