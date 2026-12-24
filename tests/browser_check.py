"""Visual/layout smoke test on GitHub-hosted Chromium, using temporary test content."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import json
import sys
import shutil
import threading
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import build

with TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    shutil.copytree(build.ROOT/"content",tmp/"content")
    shutil.copytree(build.SITE,tmp/"site")
    entry=dict(title="QA preview page",slug="qa-preview-page",published=True,navigation=True,layout="standard",
               body='<h2>Sample heading</h2><p><strong>Sample text</strong></p><img src="/images/about-cms/about.png" alt="Ministry sample photo">')
    (tmp/"content/pages/qa-preview-page.json").write_text(json.dumps(entry))
    entry.update(title="QA article",slug="qa-article",date="2026-12-24")
    (tmp/"content/articles/qa-article.json").write_text(json.dumps(entry))
    with patch.multiple(build,ROOT=tmp,SITE=tmp/"site",DIST=tmp/"project"):
        build.build()
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(tmp)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/project/"
    with sync_playwright() as p:
        browser=p.chromium.launch(args=["--no-sandbox"])
        for width,height in [(1440,900),(390,844)]:
            page=browser.new_page(viewport=dict(width=width,height=height))
            # Verify only local behavior; do not contact payment, video or font providers.
            page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(url) else route.abort())
            page.goto(url,wait_until="domcontentloaded")
            assert page.locator(".hero").is_visible()
            if width<1100:
                page.locator(".nav-hamburger").click()
                page.locator("#mobile-menu a[href='#about']").click()
            else:
                page.locator(".nav-links a[href='#about']").click()
            page.locator("#about.active-section").wait_for()
            assert page.locator("#about").is_visible()
            page.wait_for_load_state("load")
            for image in page.locator("#about img").all():
                # Hidden desktop-only photos cannot be scrolled into view on mobile.
                if image.is_visible():
                    image.scroll_into_view_if_needed()
                else:
                    image.evaluate("(i)=>{i.loading='eager'}")
                image.evaluate("(i)=>i.decode()")
                assert image.evaluate("(i)=>i.complete && i.naturalWidth>0")
            for section in ["vision","founder","mentorship","fundraising","programs","gallery","podcast","contact","donate","who","involve"]:
                page.goto(url+"#"+section,wait_until="domcontentloaded")
                # Hash-only navigation does not trigger DOMContentLoaded; call click flow through original page script.
                page.reload(wait_until="domcontentloaded")
                page.locator("#"+section+".active-section").wait_for()
                assert page.locator("#"+section).is_visible(), section
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (section,width)
            page.goto(url,wait_until="domcontentloaded")
            if width<1100:page.locator(".nav-hamburger").click();menu=page.locator("#mobile-menu")
            else:menu=page.locator(".nav-links")
            menu.locator("summary").click()
            menu.get_by_role("link",name="QA preview page").click()
            page.get_by_role("heading",name="QA preview page",exact=True).wait_for()
            page.wait_for_load_state("load")
            assert page.locator(".entry-content strong").inner_text()=="Sample text"
            image=page.locator(".entry-content img")
            image.scroll_into_view_if_needed()
            image.evaluate("(i)=>i.decode()")
            assert image.evaluate("(i)=>i.complete && i.naturalWidth>0")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.goto(url+"news/",wait_until="domcontentloaded")
            page.get_by_role("link",name="QA article").click()
            page.get_by_role("heading",name="QA article",exact=True).wait_for()
            assert page.locator(".entry-content").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.close()
            print(f"Browser checks passed at {width} x {height}")
        browser.close()
    server.shutdown()
