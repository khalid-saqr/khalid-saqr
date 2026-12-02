"""Submit public canonical URLs to IndexNow after a successful Pages deployment.
The verification key is public, not a credential. No third-party search API keys are required.
Only URLs in the site's own path are submitted. HTTP 200/202 indicates receipt, not indexing.
"""
import json
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HOST="khalid-saqr.github.io"
BASE="https://"+HOST+"/khalid-saqr/"
KEY="khalidsaqr5c79e2b813a64d9fb7e03a12"
KEY_URL=BASE+KEY+".txt"
def main():
    with urllib.request.urlopen(KEY_URL, timeout=20) as r:
        if r.read().decode().strip()!=KEY:
            raise SystemExit("Published IndexNow key differs; no URLs submitted.")
    with urllib.request.urlopen(BASE+"sitemap.xml", timeout=20) as r:
        live=ET.fromstring(r.read())
    urls=[n.text for n in live.findall(".//{*}loc")]
    local=[n.text for n in ET.parse(ROOT/"sitemap.xml").findall(".//{*}loc")]
    if set(urls)!=set(local) or any(not u.startswith(BASE) or not u.endswith("/") for u in urls):
        raise SystemExit("Published sitemap does not match the current public URL set; no URLs submitted.")
    payload={"host":HOST,"key":KEY,"keyLocation":KEY_URL,"urlList":urls}
    req=urllib.request.Request("https://api.indexnow.org/indexnow",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json; charset=utf-8"},method="POST")
    with urllib.request.urlopen(req,timeout=30) as r:
        print(f"IndexNow HTTP {r.status}: {len(urls)} public URLs submitted. Indexing is not guaranteed.")
if __name__=="__main__":main()
