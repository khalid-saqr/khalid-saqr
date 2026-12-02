#!/usr/bin/env python3
"""Conservative DOI reconciliation for the owner's private Scopus CSV.

Run locally; the CSV and unresolved reference strings are never committed.
Optional Crossref bibliographic queries are limited by --max-queries.
Candidates lacking sufficient title, year and author evidence stay unresolved.
"""
import argparse, csv, json, re, time, unicodedata, html, hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]
DOI=re.compile(r"10\.\d{4,9}/[^\s<>\"]+",re.I)
YEAR=re.compile(r"\((19\d{2}|20\d{2})\)\s*\.?\s*$")
def norm(text):
    text=unicodedata.normalize("NFKD",html.unescape(str(text))).casefold()
    return " ".join(re.findall(r"[^\W_]+","".join(c for c in text if not unicodedata.combining(c)),re.UNICODE))
def read_json(p):return json.loads(p.read_text(encoding="utf-8"))
def conservative(fragment,title,year,author=""):
    t=norm(title); y=YEAR.search(fragment); text=norm(fragment)
    if len(t)<20 or len(t.split())<4 or not y or not year:return False
    if abs(int(y.group(1))-int(year))>1:return False
    if " "+t+" " not in " "+text+" ":return False
    if not author:return False
    return norm(author).split()[-1] in text.split()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv");p.add_argument("--output",required=True)
    p.add_argument("--resolve-missing",action="store_true")
    p.add_argument("--max-queries",type=int,default=100)
    p.add_argument("--mailto",default="")
    a=p.parse_args();out=Path(a.output).expanduser().resolve()
    if out==ROOT or ROOT in out.parents:raise SystemExit("Output must be outside the public repository.")
    known=read_json(ROOT/"graph/doi-references.json")["references"]
    graph=read_json(ROOT/"graph/citations.json")
    local={p["id"]:p for p in graph["publications"]}
    known.extend({"doi":p["doi"],"title":p["title"],"year":p["year"],"author":(p["authors"] or [""])[0]} for p in local.values() if p["doi"])
    unique={r["doi"].lower():r for r in known if r.get("doi")}
    references=list(unique.values());results=[];cache={};count=0;errors=0
    with open(a.csv,encoding="utf-8-sig",newline="") as fh:
        for row in csv.DictReader(fh):
            eid=row.get("EID","").split("-")[-1]
            if eid not in local:continue
            for fragment in re.split(r"(?<=\))\s*;\s*",row.get("References","")):
                if not fragment.strip():continue
                key=hashlib.sha256(norm(fragment).encode()).hexdigest()
                direct=DOI.search(fragment);year=YEAR.search(fragment)
                candidates=[]
                if direct:
                    doi=direct.group().rstrip(".,;").lower()
                    if doi in unique:candidates=[doi]
                if not candidates:
                    candidates=[r["doi"].lower() for r in references if r.get("title") and r.get("year") and conservative(fragment,r["title"],r["year"],r.get("author") or "")]
                candidates=sorted(set(candidates));basis="known identifier or conservative metadata match"
                if not candidates and a.resolve_missing and year:
                    if key not in cache and count<a.max_queries:
                        count+=1
                        params={"query.bibliographic":fragment,"rows":3,"select":"DOI,title,author,published"}
                        if a.mailto:params["mailto"]=a.mailto
                        try:
                            req=Request("https://api.crossref.org/works?"+urlencode(params),headers={"User-Agent":"ResearchBibliographyReconciliation/1.0"+(" (mailto:"+a.mailto+")" if a.mailto else "")})
                            with urlopen(req,timeout=30) as resp:items=json.load(resp)["message"]["items"]
                            cache[key]=[]
                            for item in items:
                                t=(item.get("title") or [""])[0];y=(item.get("published",{}).get("date-parts") or [[0]])[0][0];au=(item.get("author") or [{}])[0].get("family","")
                                if y and conservative(fragment,t,y,au):cache[key].append(item["DOI"].lower())
                        except Exception:errors+=1;cache[key]=[]
                        time.sleep(0.5)
                    candidates=sorted(set(cache.get(key,[])));basis="Crossref bibliographic metadata match"
                results.append({"sourcePublicationId":eid,"referenceHash":key,"targetDOI":candidates[0] if len(candidates)==1 else None,"status":"candidate" if len(candidates)==1 else "ambiguous" if candidates else "unresolved","basis":basis,"candidateDOIs":candidates})
    summary={"referenceFragments":len(results),"matchedCandidates":sum(r["status"]=="candidate" for r in results),"ambiguous":sum(r["status"]=="ambiguous" for r in results),"unresolved":sum(r["status"]=="unresolved" for r in results),"queries":count,"requestErrors":errors}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({"summary":summary,"records":results},indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
