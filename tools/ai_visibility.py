"""Summarize a manually collected, fixed-prompt AI citation benchmark.
Input JSONL fields: engine, prompt, date, answer, citations (list of URLs).
A textual mention is not a citation. Sampled responses are not an index audit.
"""
import argparse,json,re
from collections import defaultdict
from urllib.parse import urlsplit
BASE="https://khalid-saqr.github.io/khalid-saqr/"
NAME=re.compile(r"khal(?:i|e)d\s+(?:m\.?\s+)?saqr|خالد\s*صقر",re.I)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("jsonl");args=p.parse_args()
    groups=defaultdict(lambda:{"responses":0,"name_mentions":0,"site_citations":0})
    with open(args.jsonl,encoding="utf-8") as f:
        for line in f:
            if not line.strip():continue
            row=json.loads(line);a=groups[(row["engine"],row["date"])]
            a["responses"]+=1
            a["name_mentions"]+=bool(NAME.search(row.get("answer","")))
            a["site_citations"]+=any(isinstance(u,str) and u.startswith(BASE) for u in row.get("citations",[]))
    print(json.dumps([{"engine":e,"date":d,**a,"site_citation_rate":a["site_citations"]/a["responses"]} for (e,d),a in sorted(groups.items())],ensure_ascii=False,indent=2))

if __name__=="__main__":main()
