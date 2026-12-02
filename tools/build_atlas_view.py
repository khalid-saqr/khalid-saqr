#!/usr/bin/env python3
"""Rebuild the public discovery projection from the canonical knowledge records.
Existing Arabic labels and short editorial questions are preserved. New records
fall back to source text until translations are supplied. The graphs are read-only.
"""
import argparse, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/"data/atlas-view.json"
def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))
def build(old):
    graph=load("graph/connections.json")
    inquiry=load("data/inquiry.json")
    topics=load("data/research-topics.json")
    bridges={b["explorerUrl"].split("#connection-")[-1]:b for b in load("data/semantic-bridges.json")["bridges"]}
    cat=load("data/research-catalogue.json")
    oldq={q["key"]:q for q in old["questions"]}
    oldt={t["slug"]:t for t in old["topics"]}
    oldd={d["id"]:d for d in old["domains"]}
    ds=[{"id":n["id"],"en":n["name"],"ar":oldd.get(n["id"],{}).get("ar",n["name"])} for n in graph["nodes"] if n["type"]=="Domain"]
    dids={d["id"] for d in ds}
    ts=[{"slug":t["slug"],"en":t["name"],"ar":oldt.get(t["slug"],{}).get("ar",t["name"])} for t in topics["topics"]]
    tsids={t["slug"] for t in ts}
    qs=[]
    for e in inquiry["entries"]:
        prior=oldq.get(e["key"],{})
        ar=e.get("ar") or {}
        b=bridges[e["key"]]
        domains=[edge["target"] for edge in graph["edges"] if edge["source"]==b["id"] and edge["relation"]=="connectsDomain"]
        assert set(domains)<=dids
        assert set(e["topics"])<=tsids
        qs.append({"key":e["key"],"en":prior.get("en",e["title"]),"ar":prior.get("ar",ar.get("title",e["title"])),
            "description":e["description"],"arDescription":ar.get("description",prior.get("arDescription",e["description"])),
            "page":e["page"],"arPage":ar.get("page"),"domains":domains,"topics":e["topics"],
            "evidence":[{k:s[k] for k in ("title","url","type")} for s in e["evidence"]]})
    papers=[{"id":p["id"],"title":p["title"],"year":p["year"],"topics":p.get("researchTopics",[]),
             "url":"/khalid-saqr/research/papers/"+p["id"]+"/","doi":p.get("doi") or None} for p in cat["records"]]
    return {"topics":ts,"domains":ds,"questions":qs,"papers":papers}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    old=load("data/atlas-view.json")
    new=build(old)
    if args.check:
        assert new==old,"Atlas projection is stale; run python tools/build_atlas_view.py"
    else:
        TARGET.write_text(json.dumps(new,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":
    main()
