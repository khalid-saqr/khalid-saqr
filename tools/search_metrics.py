#!/usr/bin/env python3
"""Read a Search Console query/page export CSV; print an offline summary.
Required columns: query,page,clicks,impressions,position. Use the same time
period, country/device/search-type filters for comparisons. No data is published.
Rows are query/page aggregates; average position <=3 is not an exact live rank.
"""
import argparse, csv, json, re
from collections import defaultdict
from urllib.parse import urlsplit
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("csvfile")
a=p.parse_args()
base="https://khalid-saqr.github.io/khalid-saqr/"
rows=[]
with open(a.csvfile,encoding="utf-8-sig",newline="") as f:
    reader=csv.DictReader(f)
    reader.fieldnames=[n.strip().lower() for n in reader.fieldnames or []]
    if not {"query","page","clicks","impressions","position"} <= set(reader.fieldnames):
        p.error("CSV requires query,page,clicks,impressions,position columns")
    for r in reader:
        if not r["page"].startswith(base): continue
        rows.append((r["query"].strip().casefold(),r["page"],float(r["clicks"]),float(r["impressions"]),float(r["position"])))
brand=re.compile(r"(?:khal(?:i|e)d\s+(?:m\.?\s+)?saqr|خالد\s+صقر|khalid-saqr)",re.I)
def report(rs):
    queries=defaultdict(lambda:[0,0])
    for q,page,c,i,pos in rs:
        queries[q][0]+=i
        queries[q][1]+=i*pos
    return {"query_page_rows":len(rs),"observed_queries":len(queries),"queries_with_impression_weighted_average_position_at_most_3":sum(1 for i,s in queries.values() if i and s/i<=3),"clicks":sum(r[2] for r in rs),"impressions":sum(r[3] for r in rs)}
print(json.dumps({"biography":report([r for r in rows if r[1] in (base,base+"index.html")]),"sitewide_query_page_aggregates":report(rows),"branded_query_page_aggregates":report([r for r in rows if brand.search(r[0])]),"nonbranded_query_page_aggregates":report([r for r in rows if not brand.search(r[0])]),"note":"Summed page impressions can double-count searches; anonymised queries and export truncation limit coverage. Average position is not a real-time top-three ranking."},ensure_ascii=False,indent=2))
