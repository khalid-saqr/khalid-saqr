#!/usr/bin/env python3
"""Functional and responsive checks using Playwright, without production traffic."""
import contextlib, json, tempfile, shutil, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PREFIX="/"
def main():
    with tempfile.TemporaryDirectory() as tmp:
        
        server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f"http://127.0.0.1:{server.server_port}"+PREFIX
        errors=[];results=[]
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                for width,height in [(1440,900),(390,844)]:
                    page=browser.new_page(viewport={"width":width,"height":height})
                    page.add_init_script("Math.random=()=>0.16")
                    page.on("pageerror",lambda error:errors.append(str(error)))
                    page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                    for path in ["","connections/","explore/","research/","biography/","works/","ar/","ar/connections/","knowledge/ai-and-critical-thinking/","knowledge/blood-flow-turbulence/","connections/liquidity-and-fluid-flow/","knowledge/citation-networks/"]:
                        page.goto(base+path)
                        assert page.locator("h1").count()==1,path
                        if path in ("","ar/"):
                            assert page.locator("h1").inner_text()==("خالد صقر" if path=="ar/" else "Khalid Saqr")
                            assert page.locator("h2#inquiry-title").count()==1
                        size=page.evaluate("({w:document.documentElement.scrollWidth,client:document.documentElement.clientWidth})")
                        assert size["w"]<=size["client"]+2,(path,width,size)
                        results.append({"page":path,"width":width,"overflow":False})
                    page.goto(base)
                    page.locator("#inquiry-rotation").wait_for(state="visible")
                    page.locator(".semantic-interactive").wait_for(state="visible")
                    assert page.locator("[data-density-contour]").count()==6
                    assert page.locator("[data-atlas-scale=topics] [data-node-key]").count()==29
                    page.locator("[data-field-topic]").select_option("vascular-haemodynamics")
                    page.locator("[data-field-scale]").select_option("questions")
                    page.locator("[data-field-map] button").first.click()
                    assert page.locator("[data-field-inspector] a").count()>0
                    page.locator("[data-field-scale]").select_option("papers")
                    page.locator("[data-atlas-scale=papers] [data-node-key]").first.focus()
                    page.keyboard.press("Enter")
                    assert page.locator("[data-field-inspector] a").count()>0
                    assert page.locator("#inquiry-choices a").count()==20
                    assert page.locator("#inquiry-title").inner_text()=="Why does market liquidity disappear?"
                    assert page.locator("#atlas-domains a").count()==2
                    page.locator("#atlas-domains a").first.click()
                    assert page.locator("#atlas-back").is_enabled()
                    page.locator("#atlas-back").click()
                    assert page.locator("#inquiry-title").inner_text()=="Why does market liquidity disappear?"
                    assert page.locator("#inquiry-rotation button").count()==3
                    page.locator("#question-index summary").click()
                    page.locator('#inquiry-choices [data-inquiry="market"]').click()
                    assert page.locator("#inquiry-title").inner_text()=="Why does market liquidity disappear?"
                    assert page.locator("#inquiry-guide").get_attribute("href").endswith("liquidity-and-fluid-flow/")
                    assert page.locator(".impact-source").first.inner_text().startswith("Google Scholar")
                    page.locator("#home-search").fill("why do stock markets crash")
                    page.locator(".search-entry button").click()
                    page.wait_for_url("**/explore/?q=*")
                    page.locator("#connection-market").wait_for(state="visible")
                    page.goto(base+"explore/?topic=vascular-haemodynamics")
                    assert page.locator("#work-85091426040").is_visible()
                    assert not page.locator("#work-84897727140").is_visible()
                    page.locator("#explorer-clear").click()
                    assert "160 of 160" in page.locator("#explorer-count").inner_text()
                    page.locator("#explorer-query").fill("zzzxxyyqq")
                    assert page.locator("#explorer-empty").is_visible()
                    page.goto(base+"connections/liquidity-and-fluid-flow/")
                    page.locator("#trade-size").fill("150")
                    page.locator("#trade-depth").fill("20")
                    assert "90 units unfilled" in page.locator("#trade-result").inner_text()
                    page.goto(base+"knowledge/blood-flow-turbulence/")
                    page.select_option("#pulse-mode","steady")
                    assert "constant" in page.locator("#pulse-note").inner_text()
                    page.goto(base+"knowledge/citation-networks/")
                    page.select_option("#citation-mode","concentrated")
                    assert "not evidence of misconduct" in page.locator("#citation-note").inner_text()
                    page.goto(base+"knowledge/ai-and-critical-thinking/")
                    page.locator("[data-checklist] input").first.check()
                    assert "1 of 5" in page.locator("[data-checklist] [role=status]").inner_text()
                    page.goto(base+"research/?country=Japan")
                    assert page.locator("#paper-country").input_value()=="Japan"
                    page.goto(base+"ar/")
                    assert page.locator("html").get_attribute("dir")=="rtl"
                    assert page.locator("body").evaluate("(e)=>getComputedStyle(e).direction")== "rtl"
                    assert page.locator(".site-header nav").evaluate("(e)=>getComputedStyle(e).direction")== "rtl"
                    page.locator("#inquiry-rotation").wait_for(state="visible")
                    assert page.locator("#inquiry-choices a").count()==20
                    assert page.locator(".impact-source").first.inner_text().startswith("Google Scholar")
                    page.close()
                # Deterministic clock tests for autonomous rotation, independent of real time.
                rotation_page=browser.new_page(viewport={"width":1440,"height":900})
                rotation_page.on("pageerror",lambda error:errors.append(str(error)))
                rotation_page.add_init_script("Math.random=()=>0.16")
                rotation_page.clock.install()
                rotation_page.mouse.move(0,0)
                rotation_page.goto(base)
                rotation_page.locator("#inquiry-rotation").wait_for(state="visible")
                def leave_inquiry():
                    # Move to a real point outside the inquiry while retaining its visibility.
                    # The larger homepage can place viewport (0,0) inside the inquiry.
                    rotation_page.evaluate("window.scrollTo(0,0)")
                    rotation_page.locator(".site-header .wordmark").hover()
                    assert rotation_page.evaluate("!document.querySelector('#inquiry').matches(':hover')")
                    assert rotation_page.locator("#inquiry").evaluate("(e)=>{const r=e.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight}")
                initial=rotation_page.locator("#inquiry-title").inner_text()
                assert rotation_page.locator("#inquiry-rotation").get_attribute("data-state")=="paused"
                rotation_page.clock.fast_forward(10000)
                assert rotation_page.locator("#inquiry-title").inner_text()==initial,"question changed without consent"
                rotation_page.locator("#rotation-toggle").click()
                leave_inquiry()
                rotation_page.wait_for_function("document.querySelector('#inquiry-rotation').dataset.state==='running'")
                rotation_page.clock.fast_forward(5001)
                second=rotation_page.locator("#inquiry-title").inner_text()
                assert second!=initial,"autonomous question did not change"
                rotation_page.locator("#inquiry-title").hover()
                rotation_page.clock.fast_forward(10000)
                assert rotation_page.locator("#inquiry-title").inner_text()==second,"rotation while hovering"
                leave_inquiry()
                rotation_page.clock.fast_forward(5001)
                third=rotation_page.locator("#inquiry-title").inner_text()
                assert third not in (initial,second),"question repeated before full cycle"
                rotation_page.locator("#rotation-toggle").click()
                leave_inquiry()
                rotation_page.clock.fast_forward(10000)
                assert rotation_page.locator("#inquiry-title").inner_text()==third,"pause failed"
                rotation_page.locator("#rotation-toggle").click()
                leave_inquiry()
                rotation_page.clock.fast_forward(5001)
                fourth=rotation_page.locator("#inquiry-title").inner_text()
                assert fourth not in (initial,second,third),"resume failed"
                rotation_page.locator("#question-index summary").click()
                leave_inquiry()
                rotation_page.clock.fast_forward(10000)
                assert rotation_page.locator("#inquiry-title").inner_text()==fourth,"active inquiry was interrupted"
                assert rotation_page.locator("#inquiry-rotation").get_attribute("data-state")in ("held","paused")
                rotation_page.locator("#rotation-next").click()
                assert rotation_page.locator("#inquiry-title").inner_text()!=fourth,"manual next failed"
                rotation_page.close()
                reduced_page=browser.new_page(reduced_motion="reduce")
                reduced_page.add_init_script("Math.random=()=>0")
                reduced_page.clock.install()
                reduced_page.goto(base+"ar/")
                reduced_page.locator("#inquiry-rotation").wait_for(state="visible")
                assert reduced_page.locator("#inquiry-rotation").get_attribute("data-state")=="paused"
                first_ar=reduced_page.locator("#inquiry-title").inner_text()
                reduced_page.clock.fast_forward(10000)
                assert reduced_page.locator("#inquiry-title").inner_text()==first_ar
                reduced_page.locator("#rotation-next").click()
                assert reduced_page.locator("#inquiry-title").inner_text()!=first_ar
                reduced_page.close()
                appearance_page=browser.new_page(viewport={"width":390,"height":844},color_scheme="dark")
                appearance_page.goto(base)
                appearance_page.locator("#site-appearance").wait_for()
                assert appearance_page.evaluate("document.documentElement.dataset.appearance")=="system"
                appearance_page.locator("#site-appearance").select_option("light")
                appearance_page.goto(base+"ar/")
                assert appearance_page.locator("#site-appearance").input_value()=="light"
                appearance_page.locator("#site-appearance").select_option("dark")
                assert appearance_page.evaluate("document.documentElement.dataset.appearance")=="dark"
                appearance_page.close()
                browser.close()
            assert not errors,errors
            print(json.dumps({"responsive_checks":results,"functional_checks":"passed","javascript_errors":errors},ensure_ascii=False,indent=2))
        finally:
            server.shutdown();server.server_close()
if __name__=="__main__":main()
