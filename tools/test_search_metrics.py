#!/usr/bin/env python3
"""Synthetic regression test for the offline Search Console summary."""
import csv,json,subprocess,sys,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp);base="https://khalid-saqr.github.io/"
    rows=[["query","page","clicks","impressions","position"],["blood flow",base+"biography/",4,25,2],["blood flow",base+"knowledge/blood-flow-turbulence/",8,25,4],["Khalid Saqr",base,20,50,1],["irrelevant",base,0,40,1],["rare",base,1,1,1]]
    with (p/"current.csv").open("w",newline="") as f:csv.writer(f).writerows(rows)
    with (p/"baseline.csv").open("w",newline="") as f:csv.writer(f).writerows([rows[0],rows[1],["Khalid Saqr",base,10,25,1]])
    with (p/"relevance.csv").open("w",newline="") as f:csv.writer(f).writerows([["query","relevant"],["blood flow","yes"],["irrelevant","no"]])
    data=json.loads(subprocess.check_output([sys.executable,str(Path(__file__).with_name("search_metrics.py")),str(p/"current.csv"),"--baseline",str(p/"baseline.csv"),"--relevance",str(p/"relevance.csv")]))
    assert data["current"]["biography_nonbranded"]["relevant_top3_reviewed_count"]==1
    assert data["current"]["nonbranded"]["top3_average_position_candidates"]==2
    assert data["current"]["nonbranded"]["relevant_top3_reviewed_count"]==1
    assert data["branded_page_impression_ratio"]==2
    assert data["current"]["nonbranded"]["top10_average_position_candidates"]==2
    assert data["current"]["nonbranded"]["relevant_top10_reviewed_count"]==1
    assert data["nonbranded_page_impression_ratio"]==91/25
print("Search-metrics synthetic regression passed")
