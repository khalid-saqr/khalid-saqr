"""Refresh canonical page discovery and the Atom feed from committed HTML.

Existing dates are preserved unless a page has a later Git modification date.
The feed announces newly published or updated pages, not the original dates
of the research papers described on those pages.
"""
import subprocess
from datetime import datetime,timezone
from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
BASE="https://khalid-saqr.github.io/khalid-saqr/"
SM="http://www.sitemaps.org/schemas/sitemap/0.9"
ATOM="http://www.w3.org/2005/Atom"

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonical=None;self.title="";self.desc="";self.read_title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="title":self.read_title=True
        if tag=="link" and a.get("rel")=="canonical":self.canonical=a.get("href")
        if tag=="meta" and a.get("name")=="description":self.desc=a.get("content","")
    def handle_endtag(self,tag):
        if tag=="title":self.read_title=False
    def handle_data(self,data):
        if self.read_title:self.title+=data

def date_for(path):
    result=subprocess.run(["git","log","-1","--format=%cs","--",str(path.relative_to(ROOT))],cwd=ROOT,capture_output=True,text=True,check=True)
    return result.stdout.strip() or datetime.now(timezone.utc).date().isoformat()

def main():
    sitemap=ROOT/"sitemap.xml";feed=ROOT/"feed.xml"
    old={x.findtext(f"{{{SM}}}loc"):x.findtext(f"{{{SM}}}lastmod") or "" for x in ET.parse(sitemap).getroot()}
    pages={};changed=[]
    for path in sorted(ROOT.rglob("index.html")):
        relative=path.relative_to(ROOT)
        if any(x.startswith(".") or x in {"node_modules","release-previews"} for x in relative.parts):continue
        m=Metadata();m.feed(path.read_text(encoding="utf-8"))
        url=BASE+relative.as_posix().removesuffix("index.html")
        if m.canonical!=url:continue
        stamp=max(date_for(path),old.get(url,""))
        pages[url]=(stamp,m)
        if stamp>old.get(url,""):changed.append(url)
    if set(old)!=set(pages) or changed:
        ET.register_namespace("",SM)
        root=ET.Element(f"{{{SM}}}urlset")
        for url,(stamp,_) in sorted(pages.items()):
            node=ET.SubElement(root,f"{{{SM}}}url")
            ET.SubElement(node,f"{{{SM}}}loc").text=url
            ET.SubElement(node,f"{{{SM}}}lastmod").text=stamp
        ET.indent(root,space="  ")
        ET.ElementTree(root).write(sitemap,encoding="utf-8",xml_declaration=True)
    if changed:
        ET.register_namespace("",ATOM)
        root=ET.parse(feed).getroot()
        previous={}
        for node in root.findall(f"{{{ATOM}}}entry"):
            previous[node.findtext(f"{{{ATOM}}}id")]=node
            root.remove(node)
        for url in changed:
            stamp,m=pages[url]
            entry=ET.Element(f"{{{ATOM}}}entry")
            for k,v in (("title",m.title.strip()),("id",url),("updated",stamp+"T00:00:00Z"),("summary",m.desc)):
                ET.SubElement(entry,f"{{{ATOM}}}{k}").text=v
            ET.SubElement(entry,f"{{{ATOM}}}link",href=url)
            previous[url]=entry
        entries=sorted((e for url,e in previous.items() if url in pages),key=lambda e:(e.findtext(f"{{{ATOM}}}updated") or "",e.findtext(f"{{{ATOM}}}id") or ""),reverse=True)[:40]
        if entries:
            root.find(f"{{{ATOM}}}updated").text=entries[0].findtext(f"{{{ATOM}}}updated")
        root.extend(entries)
        ET.indent(root,space="  ")
        ET.ElementTree(root).write(feed,encoding="utf-8",xml_declaration=True)
    print(f"Discovery: {len(pages)} canonical HTML pages, {len(changed)} added or updated.")

if __name__=="__main__":main()
