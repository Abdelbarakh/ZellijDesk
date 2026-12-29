"""Run after npm run build; requires playwright and Chromium."""
import os
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
(root/"assets/screenshots").mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(["python","-m","http.server","8765","--bind","127.0.0.1"],cwd=root/"frontend/dist",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    time.sleep(.5)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None,args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":1440,"height":920},device_scale_factor=1)
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto("http://127.0.0.1:8765/")
        page.get_by_role("heading",name="Service desk").wait_for()
        page.screenshot(path=str(root/"assets/screenshots/desktop-dark.png"),full_page=True)
        page.get_by_role("button",name="Light theme").click()
        page.screenshot(path=str(root/"assets/screenshots/desktop-light.png"),full_page=True)
        page.get_by_role("button",name="New ticket").click()
        page.get_by_label("Subject").fill("VPN connection troubleshooting")
        page.get_by_label("Description").fill("VPN connection failure restart client")
        page.get_by_role("button",name="Create & analyze").click()
        page.get_by_role("heading",name="VPN connection troubleshooting").wait_for()
        page.get_by_role("button",name="Approve draft").click()
        page.get_by_text("Workflow: demo only").wait_for()
        page.get_by_role("button",name="Knowledge base").click()
        page.get_by_label("Document title").fill("Test runbook")
        page.get_by_label("Document text").fill("A synthetic runbook with a test procedure.")
        page.get_by_role("button",name="Add document").click()
        page.get_by_text("Test runbook").wait_for()
        page.get_by_role("button",name="Automation").click()
        page.get_by_role("heading",name="Audit events").wait_for()
        page.get_by_role("button",name="Analytics").click()
        page.get_by_role("heading",name="Queue analytics").wait_for()
        page.get_by_role("button",name="Architecture").click()
        page.get_by_role("heading",name="System architecture").wait_for()
        mobile=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True)
        mobile.goto("http://127.0.0.1:8765/")
        mobile.get_by_role("heading",name="Service desk").wait_for()
        mobile.screenshot(path=str(root/"assets/screenshots/mobile-dark.png"),full_page=True)
        mobile.get_by_role("button",name="Toggle theme").click()
        mobile.screenshot(path=str(root/"assets/screenshots/mobile-light.png"),full_page=True)
        assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth"),"mobile overflow"
        assert not errors, errors
        browser.close()
        print("Browser smoke passed: create, approve, knowledge, audit, analytics, architecture, both themes, mobile width.")
finally:
    server.terminate()
