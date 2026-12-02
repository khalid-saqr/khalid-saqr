#!/usr/bin/env python3
"""Functional and responsive checks using Playwright, without production traffic."""
import contextlib, json, tempfile, shutil, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PREFIX="/khalid-saqr/"
def main():
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,"khalid-saqr").symlink_to(ROOT,target_is_directory=True)
        server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=tmp))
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
                        size=page.evaluate("({w:document.documentElement.scrollWidth,client:document.documentElement.clientWidth})")
                        assert size["w"]<=size["client"]+2,(path,width,size)
                        results.append({"page":path,"width":width,"overflow":False})
                    page.goto(base)
                    page.locator("#inquiry-actions").wait_for(state="visible")
                    assert page.locator("#inquiry-choices a").count()==20
                    assert page.locator("#inquiry-title").inner_text()=="Is blood flow laminar or turbulent?"
                    assert page.locator("#field-threads .field-thread").count()==3
                    assert page.locator("#inquiry-field path").count()>3
                    page.locator("#field-threads .thread-compare").first.click()
                    assert page.locator("#comparison-heading").is_visible()
                    page.locator('[data-mode="decompose"]').click()
                    assert page.locator("#inquiry-output ol li").count()==3
                    page.locator('[data-mode="connect"]').click()
                    page.locator("#inquiry-output .compare-action").first.click()
                    assert page.locator("#comparison-heading").is_visible()
                    page.locator("#question-index summary").click()
                    page.locator('[data-inquiry="market"]').click()
                    page.locator('[data-mode="challenge"]').click()
                    assert "No physical equivalence" in page.locator("#inquiry-output").inner_text()
                    assert page.locator("#inquiry-output li a").count()>0
                    page.locator('[data-mode="reconstruct"]').click()
                    assert page.locator("#inquiry-output ol li").count()==2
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
                    page.locator("#inquiry-actions").wait_for(state="visible")
                    assert page.locator("#inquiry-choices a").count()==8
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
                initial=rotation_page.locator("#inquiry-title").inner_text()
                rotation_page.wait_for_function("document.querySelector('#inquiry-rotation').dataset.state==='running'")
                rotation_page.clock.fast_forward(18001)
                second=rotation_page.locator("#inquiry-title").inner_text()
                assert second!=initial,"autonomous question did not change"
                assert rotation_page.locator("#field-trail button").count()==1,"automatic rotation polluted inquiry history"
                rotation_page.locator("#inquiry-title").hover()
                rotation_page.clock.fast_forward(36000)
                assert rotation_page.locator("#inquiry-title").inner_text()==second,"rotation while hovering"
                rotation_page.mouse.move(0,0)
                rotation_page.clock.fast_forward(18001)
                third=rotation_page.locator("#inquiry-title").inner_text()
                assert third not in (initial,second),"question repeated before full cycle"
                rotation_page.locator("#rotation-toggle").click()
                rotation_page.mouse.move(0,0)
                rotation_page.clock.fast_forward(36000)
                assert rotation_page.locator("#inquiry-title").inner_text()==third,"pause failed"
                rotation_page.locator("#rotation-toggle").click()
                rotation_page.mouse.move(0,0)
                rotation_page.clock.fast_forward(18001)
                fourth=rotation_page.locator("#inquiry-title").inner_text()
                assert fourth not in (initial,second,third),"resume failed"
                rotation_page.locator('[data-mode="challenge"]').click()
                rotation_page.mouse.move(0,0)
                rotation_page.clock.fast_forward(36000)
                assert rotation_page.locator("#inquiry-title").inner_text()==fourth,"active inquiry was interrupted"
                assert rotation_page.locator("#inquiry-rotation").get_attribute("data-state")=="paused"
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
                reduced_page.clock.fast_forward(36000)
                assert reduced_page.locator("#inquiry-title").inner_text()==first_ar
                reduced_page.locator("#rotation-next").click()
                assert reduced_page.locator("#inquiry-title").inner_text()!=first_ar
                reduced_page.close()
                browser.close()
            assert not errors,errors
            print(json.dumps({"responsive_checks":results,"functional_checks":"passed","javascript_errors":errors},ensure_ascii=False,indent=2))
        finally:
            server.shutdown();server.server_close()
if __name__=="__main__":main()
