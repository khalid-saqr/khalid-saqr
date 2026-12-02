#!/usr/bin/env python3
"""Harvest incoming citations from OpenAlex, preserving source IDs and provenance.
Requires OPENALEX_API_KEY. Does not scrape Google Scholar or publish citation claims.
Run: OPENALEX_API_KEY=... python3 tools/harvest_citations.py
"""
import datetime, json, os, time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
ROOT = Path(__file__).resolve().parents[1]
KEY = os.environ.get("OPENALEX_API_KEY")
if not KEY:
    raise SystemExit("Set OPENALEX_API_KEY in your environment; never commit it.")
def api(path, **params):
    params["api_key"] = KEY
    url = "https://api.openalex.org/" + path + "?" + urlencode(params)
    for attempt in range(5):
        try:
            with urlopen(Request(url, headers={"User-Agent": "KhalidSaqrResearchGraph/1.0"}), timeout=60) as response:
                return json.load(response)
        except HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise RuntimeError(f"OpenAlex request failed: HTTP {e.code}") from None
        except (URLError, TimeoutError):
            if attempt == 4:
                raise RuntimeError("OpenAlex connection failed") from None
        time.sleep(2 ** attempt)
def short(identifier):
    return identifier.rsplit("/", 1)[-1]
def run():
    records = json.loads((ROOT / "data/doi-index.json").read_text())
    supplement = ROOT / "data/publications-supplement.json"
    if supplement.exists():
        records.extend(json.loads(supplement.read_text()))
    records = list({r["doi"].lower(): r for r in records if r.get("doi")}.values())
    works, edges, targets, missing = {}, {}, {}, []
    for record in records:
        doi = record["doi"].lower()
        target = api("works/https://doi.org/" + doi, select="id,doi,display_name,cited_by_count")
        if not target:
            missing.append(doi)
            continue
        tid = short(target["id"])
        targets[tid] = {"doi": doi, "reported_citations": target.get("cited_by_count")}
        cursor = "*"
        while cursor:
            result = api("works", filter="cites:" + tid, cursor=cursor, per_page=200, select="id,doi,display_name,publication_year,authorships,topics,primary_location,is_retracted")
            if result is None:
                raise RuntimeError("Citation query returned no response")
            for w in result["results"]:
                wid = short(w["id"])
                works[wid] = w
                edges[(wid, tid)] = {"citing": wid, "cited": tid, "source": "OpenAlex", "context_status": "unreviewed"}
            nxt = result["meta"].get("next_cursor")
            if not result["results"] or nxt == cursor:
                break
            cursor = nxt
    output = {"source": "OpenAlex", "retrieved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "targets": targets, "unmatched_dois": missing, "works": works, "edges": list(edges.values()), "coverage": "DOI-indexed source works only; not Google Scholar totals; no endorsement inferred"}
    out = ROOT / "graph/citations/openalex.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)
    print(f"{len(targets)} targets; {len(works)} citing works; {len(edges)} citation edges; {len(missing)} unmatched DOIs")
if __name__ == "__main__":
    run()
