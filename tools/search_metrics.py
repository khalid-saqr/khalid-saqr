#!/usr/bin/env python3
"""Offline evaluation of Search Console exports; no network or publication.
Input CSV: query,page,clicks,impressions,position. Optional relevance CSV:
query, relevant (yes/no). Keep country, device, date range and search type
constant. Query/page aggregates are not real-time ranks or unique searches.
"""
import argparse, csv, json, re, math
from collections import defaultdict
from urllib.parse import urlsplit
BASE="https://khalid-saqr.github.io/"
BRAND=re.compile(r"(?:khal(?:i|e)d[\s.-]*(?:m[.\s-]+)?saqr|خالد\s*صقر|khalidsaqr|khalid-saqr)",re.I)
def norm(s): return " ".join(s.casefold().split())
def read_csv(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        r.fieldnames=[n.strip().lower() for n in r.fieldnames or []]
        return list(r)
def rows(path):
    for r in read_csv(path):
        if not {"query","page","clicks","impressions","position"}<=r.keys():
            raise ValueError("CSV requires query,page,clicks,impressions,position")
        u=urlsplit(r["page"])
        if u.netloc!="khalid-saqr.github.io" or not u.path.startswith("/"):continue
        c,i,p=(float(r[k]) for k in ("clicks","impressions","position"))
        if not all(math.isfinite(x) for x in (c,i,p)) or min(c,i,p)<0: raise ValueError("Invalid numeric values")
        yield (norm(r["query"]),u.path,c,i,p)
def report(rs,minimum,labels):
    a=defaultdict(lambda:[0.,0.,0.])
    for q,path,c,i,p in rs:
        a[q][0]+=c;a[q][1]+=i;a[q][2]+=i*p
    obs=[(q,c,i,s/i) for q,(c,i,s) in a.items() if i]
    top=[(q,c,i,p) for q,c,i,p in obs if i>=minimum and p<=3]
    reviewed=[x for x in top if labels.get(x[0])=="yes"]
    top10=[(q,c,i,p) for q,c,i,p in obs if i>=minimum and p<=10]
    reviewed10=[x for x in top10 if labels.get(x[0])=="yes"]
    return {"top10_average_position_candidates":len(top10),"relevant_top10_reviewed_count":len(reviewed10) if labels else None,"unreviewed_top10_candidates":sum(q not in labels for q,*_ in top10),"top10_candidates":[{"query":q,"clicks":c,"page_impressions":i,"impression_weighted_average_position":round(p,2),"relevance":labels.get(q,"unreviewed")} for q,c,i,p in sorted(top10,key=lambda x:(x[3],-x[2]))],"observed_queries":len(obs),"clicks":sum(x[1] for x in obs),"page_impressions":sum(x[2] for x in obs),"top3_average_position_candidates":len(top),"relevant_top3_reviewed_count":len(reviewed) if labels else None,"unreviewed_top3_candidates":sum(q not in labels for q,*_ in top),"top3_candidates":[{"query":q,"clicks":c,"page_impressions":i,"impression_weighted_average_position":round(p,2),"relevance":labels.get(q,"unreviewed")} for q,c,i,p in sorted(top,key=lambda x:-x[2])]}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csvfile");p.add_argument("--min-impressions",type=int,default=20)
    p.add_argument("--relevance");p.add_argument("--baseline")
    p.add_argument("--period",default="unspecified");p.add_argument("--baseline-period",default="unspecified")
    a=p.parse_args()
    if a.min_impressions<1:p.error("minimum impressions must be positive")
    labels={}
    if a.relevance:
        for r in read_csv(a.relevance):
            if r.get("relevant") not in ("yes","no"):raise ValueError("relevance must be yes or no")
            labels[norm(r["query"])]=r["relevant"]
    def split(rs):
        bio=[r for r in rs if r[1] in ("/biography/","/biography/index.html")]
        home=[r for r in rs if r[1] in ("/","/index.html")]
        branded=[r for r in rs if BRAND.search(r[0])]
        non=[r for r in rs if not BRAND.search(r[0])]
        return {k:report(v,a.min_impressions,labels) for k,v in {"biography":bio,"homepage":home,"sitewide":rs,"branded":branded,"nonbranded":non,"biography_nonbranded":[r for r in bio if not BRAND.search(r[0])],"supporting_nonbranded":[r for r in non if r not in bio and r not in home]}.items()}
    current=split(list(rows(a.csvfile)));out={"period":a.period,"min_impressions":a.min_impressions,"current":current}
    if a.baseline:
        b=split(list(rows(a.baseline)));old=b["branded"]["page_impressions"]
        out["nonbranded_page_impression_ratio"]=current["nonbranded"]["page_impressions"]/b["nonbranded"]["page_impressions"] if b["nonbranded"]["page_impressions"] else None
        out["baseline_period"]=a.baseline_period;out["baseline"]=b;out["branded_page_impression_ratio"]=current["branded"]["page_impressions"]/old if old else None
    out["note"]="Average position is a proxy, not an exact Google ranking. Page impressions may double-count searches. Only reviewed relevant queries qualify for the primary KPI. Compare equal windows with identical filters. Branded impressions are a recognition proxy, not a reputation multiplier."
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
