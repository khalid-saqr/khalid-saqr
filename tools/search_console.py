"""Submit site sitemaps or export authorized Search Console query/page metrics.
Credentials must be supplied through the environment; exports stay local.
"""
import argparse
import csv
import json
import os
from pathlib import Path
from urllib.parse import quote
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession

BASE="https://khalid-saqr.github.io/khalid-saqr/"
API="https://www.googleapis.com/webmasters/v3/sites/"
PROPERTY=os.environ.get("GSC_SITE_URL") or BASE

def session(write=False):
    secret=os.environ.get("GSC_SERVICE_ACCOUNT_JSON")
    if not secret:
        raise SystemExit("Configure GSC_SERVICE_ACCOUNT_JSON in the environment.")
    scope="https://www.googleapis.com/auth/webmasters"+("" if write else ".readonly")
    credentials=service_account.Credentials.from_service_account_info(json.loads(secret),scopes=[scope])
    return AuthorizedSession(credentials)

def submit():
    with session(True) as s:
        for name in ("sitemap.xml","sitemap-resources.xml","feed.xml"):
            url=API+quote(PROPERTY,safe="")+"/sitemaps/"+quote(BASE+name,safe="")
            response=s.put(url,timeout=30)
            response.raise_for_status()
            print(f"Submitted {name}: HTTP {response.status_code}")

def export(args):
    output=Path(args.output).expanduser().resolve()
    root=Path(__file__).resolve().parents[1]
    if root==output or root in output.parents:
        raise SystemExit("Choose an output outside the public website repository.")
    query={"startDate":args.start,"endDate":args.end,"dimensions":["query","page"],"type":"web","dataState":"final","rowLimit":25000,
           "dimensionFilterGroups":[{"filters":[{"dimension":"page","operator":"contains","expression":BASE}]}]}
    if args.country:query["dimensionFilterGroups"][0]["filters"].append({"dimension":"country","operator":"equals","expression":args.country.lower()})
    if args.device:query["dimensionFilterGroups"][0]["filters"].append({"dimension":"device","operator":"equals","expression":args.device.upper()})
    url=API+quote(PROPERTY,safe="")+"/searchAnalytics/query"
    with session() as s, output.open("w",encoding="utf-8",newline="") as f:
        fields=["query","page","clicks","impressions","ctr","position"]
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        start=0
        while True:
            response=s.post(url,json={**query,"startRow":start},timeout=60)
            response.raise_for_status()
            rows=response.json().get("rows",[])
            for row in rows:
                keys=row["keys"]
                if keys[1].startswith(BASE):
                    writer.writerow(dict(query=keys[0],page=keys[1],**{k:row[k] for k in fields[2:]}))
            if len(rows)<query["rowLimit"]:break
            start+=len(rows)
    print("Search Console export saved locally. The API may omit low-volume or anonymized queries.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("submit")
    exp=sub.add_parser("export");exp.add_argument("--start",required=True);exp.add_argument("--end",required=True);exp.add_argument("--output",required=True)
    exp.add_argument("--country",help="Three-letter country code, e.g. egy")
    exp.add_argument("--device",choices=["desktop","mobile","tablet"])
    args=parser.parse_args()
    submit() if args.command=="submit" else export(args)

if __name__=="__main__":main()
