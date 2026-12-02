#!/usr/bin/env python3
"""Compare private Search Console exports and optional manually collected SERP/backlink evidence.
No invented search volumes, positions, backlinks or impressions. No scraping Google.
"""
import argparse,csv,json,re
from pathlib import Path
from collections import defaultdict,Counter
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
BASE="https://khalid-saqr.github.io/khalid-saqr/"
def norm(s):return " ".join(s.casefold().split())
def read(p):
    if not p:return []
    with open(p,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def canonical(url):return url.removesuffix("index.html").rstrip("/")+"/"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("gsc_csv");p.add_argument("--serps",help="CSV: query,rank,url,date,country,device; one comparable snapshot")
    p.add_argument("--backlinks",help="CSV: source_url,target_url")
    p.add_argument("--min-impressions",type=int,default=10)
    args=p.parse_args()
    demand=json.loads((ROOT/"data/search-demand.json").read_text())["queries"]
    targets={norm(x["query"]):x for x in demand}
    rows=defaultdict(list)
    for r in read(args.gsc_csv):
        if r["page"].startswith(BASE):
            rows[norm(r["query"])].append((canonical(r["page"]),float(r["clicks"]),float(r["impressions"]),float(r["position"])))
    observed=[];unobserved=[];unmapped=[];groups=defaultdict(Counter)
    for query,target in targets.items():
        rr=rows.get(query,[]);total=sum(r[2] for r in rr)
        if not total:
            unobserved.append({"query":target["query"],"destination":target["destination"],"kind":target["kind"]})
            groups[target["kind"]]["unobserved"]+=1
            continue
        best=min((r for r in rr if r[2]>0),key=lambda r:r[3])
        target_rows=[r for r in rr if r[0]==canonical(target["destination"])]
        target_imp=sum(r[2] for r in target_rows)
        target_pos=sum(r[2]*r[3] for r in target_rows)/target_imp if target_imp else None
        row={"query":target["query"],"kind":target["kind"],"destination":target["destination"],"impressions":total,"clicks":sum(r[1] for r in rr),"best_page":best[0],"best_page_average_position":best[3],"preferred_page_average_position":target_pos,"preferred_page_impressions":target_imp,"multiple_visible_pages":len({r[0] for r in rr if r[2]>=args.min_impressions})>1}
        if best[3]<=10 and total>=args.min_impressions:groups[target["kind"]]["top10_average_position_proxy"]+=1
        if best[3]<=3 and total>=args.min_impressions:groups[target["kind"]]["top3_average_position_proxy"]+=1
        if best[0]!=canonical(target["destination"]):groups[target["kind"]]["destination_mismatch"]+=1
        groups[target["kind"]]["observed"]+=1
        observed.append(row)
    for query,rr in rows.items():
        if query not in targets:unmapped.append({"query":query,"impressions":sum(r[2] for r in rr),"clicks":sum(r[1] for r in rr)})
    competitors=Counter();serp_results={}
    for r in read(args.serps):
        rank=int(r["rank"])
        if rank>10 or rank<1:continue
        domain=urlsplit(r["url"]).netloc
        if domain!="khalid-saqr.github.io":competitors[domain]+=1
        else:serp_results.setdefault(norm(r["query"]),[]).append(rank)
    backlink_domains=Counter()
    for r in read(args.backlinks):
        if r["target_url"].startswith(BASE):
            domain=urlsplit(r["source_url"]).netloc
            if domain and domain!="khalid-saqr.github.io":backlink_domains[domain]+=1
    print(json.dumps({"candidate_queries":len(targets),"groups":groups,"observed":sorted(observed,key=lambda r:-r["impressions"]),"unobserved":unobserved,"unmapped_queries":sorted(unmapped,key=lambda r:-r["impressions"]),"competitors_in_supplied_top10_snapshots":competitors if args.serps else None,"observed_top10_snapshot_ranks":serp_results if args.serps else None,"referring_domains_in_supplied_export":backlink_domains if args.backlinks else None,"limitations":"Average position is not an exact SERP rank. Absent query data is not proof of zero search demand or zero visibility. Multiple pages may be legitimate; inspect intent before merging. Compare identical country/device/date filters; manual SERP and backlink inputs are optional."},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
