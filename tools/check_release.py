#!/usr/bin/env python3
"""Release rendering, no-script and automated accessibility audit."""
import base64,json,threading,tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PAGES=sorted(p.relative_to(ROOT).as_posix().removesuffix("index.html") for p in ROOT.rglob("index.html") if "node_modules" not in p.parts and ".git" not in p.parts)
def main():
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,"khalid-saqr").symlink_to(ROOT,target_is_directory=True)
        server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=tmp))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base=f"http://127.0.0.1:{server.server_port}/khalid-saqr/"
        problems=[];issues=[];errors=[];total=0
        out=ROOT/"release-previews";out.mkdir(exist_ok=True)
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                for width,height in [(1440,900),(390,844),(320,800)]:
                    page=browser.new_page(viewport={"width":width,"height":height})
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                    for path in PAGES:
                        page.goto(base+path,wait_until="load")
                        total+=1
                        size=page.evaluate("({w:document.documentElement.scrollWidth,c:document.documentElement.clientWidth})")
                        if size["w"]>size["c"]+2:problems.append({"page":path,"width":width,"overflow":size})
                        if width==1440:
                            page.add_script_tag(path=str(ROOT/"node_modules/axe-core/axe.min.js"))
                            result=page.evaluate("async()=>await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                            for v in result["violations"]:
                                issues.append({"page":path,"rule":v["id"],"impact":v["impact"],"nodes":[{"target":n["target"],"summary":n.get("failureSummary","")} for n in v["nodes"][:4]],"count":len(v["nodes"])})
                        if width in (1440,390) and path in ("","explore/","knowledge/blood-flow-turbulence/","ar/","biography/"):
                            name=(path.strip("/").replace("/","-") or "home")+"-"+str(width)+".jpg"
                            page.screenshot(path=str(out/name),type="jpeg",quality=85)
                            if path in ("","ar/"):
                                page.screenshot(path=str(out/("full-"+name)),type="jpeg",quality=80,full_page=True)
                                page.locator(".impact-ledger").screenshot(path=str(out/("impact-"+name)),type="jpeg",quality=90)
                    page.close()
                for path in ["","explore/","research/","biography/","ar/","ar/connections/"]:
                    page=browser.new_page(java_script_enabled=False,viewport={"width":390,"height":844})
                    page.goto(base+path)
                    assert page.locator("main h1").is_visible(),path
                    if path=="explore/":assert page.locator(".explorer-record:visible").count()==160
                    if path=="research/":assert page.locator(".research-paper:visible").count()==87
                    page.keyboard.press("Tab")
                    assert page.locator(".skip").evaluate("(a)=>a===document.activeElement"),path
                    page.keyboard.press("Enter")
                    assert page.evaluate("location.hash")=="#main",path
                    page.close()
                browser.close()
            print("RELEASE_AUDIT="+json.dumps({"rendered_pages":total,"overflow":problems,"accessibility":issues,"javascript_errors":errors,"no_js_pages":6},ensure_ascii=False))
            if problems or issues or errors:raise SystemExit(1)
        finally:server.shutdown();server.server_close()
if __name__=="__main__":main()
