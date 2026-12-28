"""Check SCN-QA-105 on two Chromium viewport fixtures. No external assets."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import threading

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
CAPTURES = ROOT.parents[1] / "docs/stage-0/scene"


class LocalFiles(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path not in {"/viewer.html", "/scene.json"}:
            self.send_error(404)
            return
        super().do_GET()


def exercise(browser, url, snapshot, name, width, height):
    phone = name == "phone"
    page = browser.new_page(viewport={"width": width, "height": height}, has_touch=phone)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url)
    objects = snapshot["scene"]["objects"]
    expect(page.locator("#tree button")).to_have_count(len(objects))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#warnings")).to_contain_text(str(len(snapshot["scene"]["warnings"])))
    revision = snapshot["baseline"]["id"]
    expect(page.locator("#info")).to_contain_text(revision[:8])
    selected = page.locator("#selection")
    canvas = page.locator("canvas")
    before = canvas.screenshot()
    for target in ("UnitB", "UnitA"):
        button = page.get_by_role("button", name=target, exact=True)
        if phone:
            button.tap()
        else:
            button.press("Enter")
        expect(selected).to_have_text(target)
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#info")).to_contain_text(
            next(o["sourceId"] for o in objects if o["name"] == target))
    page.locator("#view").select_option(index=1)
    expect(selected).to_have_text(snapshot["scene"]["cameras"][0]["name"])
    expect(page.locator("#pose")).to_contain_text("Camera pose")
    assert canvas.screenshot() != before
    canvas.press("ArrowLeft")
    expect(page.locator("#view")).to_have_value("")
    expect(page.locator("#pose")).to_contain_text("Orbit")
    page.locator("#reset").click()
    page.get_by_role("button", name="UnitA", exact=True).click()
    expect(page.locator("#identity")).to_contain_text(revision)
    page.evaluate("window.scrollTo(0,0)")
    assert not errors, errors
    page.screenshot(path=CAPTURES / f"{name}.png", full_page=True)
    print(name, width, height, "SCN-QA-105 lab checks passed")
    page.close()


def main():
    data = (ROOT / "scene.json").read_bytes()
    snapshot = json.loads(data)
    CAPTURES.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), LocalFiles) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/viewer.html"
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path="/usr/bin/chromium")
                print("Chromium", browser.version)
                exercise(browser, url, snapshot, "phone", 390, 844)
                exercise(browser, url, snapshot, "laptop", 1440, 900)
                browser.close()
        finally:
            server.shutdown()
    assert (ROOT / "scene.json").read_bytes() == data


if __name__ == "__main__":
    main()
