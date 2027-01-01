"""Check saved report bytes and keyboard recovery without granting consent."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

from playwright.sync_api import expect, sync_playwright

from harness.stage1.browser import launch
from harness.stage1.r1.ux import seed
from prototype.jobs import encode


def probe(browser, fixture):
    with TemporaryDirectory() as directory:
        seed(directory, fixture)
        with launch(directory) as url:
            page = browser.new_page(viewport=dict(width=390, height=844))
            page.goto(url)

            def state():
                return page.request.get(page.url + "state").json()

            def press(selector):
                page.locator(selector).press("Enter")

            expect(page.locator("#still")).to_be_visible()
            report = state()["report"]
            changed = b'{"camera":false,' + encode(report)[1:]
            assert json.loads(changed) == report
            page.route(
                "**/outputs/*.json",
                lambda route: route.fulfill(
                    body=changed, content_type="application/json"
                ),
            )
            press("#revisions button")
            expect(page.locator("#revisionError")).to_contain_text(
                "could not be checked"
            )
            for name in ("savedStill", "downloadReport", "savedChecks"):
                expect(page.locator("#" + name)).to_be_hidden()
            expect(page.locator("#savedReport")).to_be_empty()
            page.keyboard.press("Escape")
            page.unroute("**/outputs/*.json")
            press("#revisions button")
            expect(page.locator("#downloadReport")).to_be_visible()
            page.keyboard.press("Escape")

            page.once("dialog", lambda dialog: dialog.accept())
            press("#rollback")
            expect(page.locator("#prompt")).to_be_visible()
            page.fill("#prompt", "Move the walls")
            press("#propose")
            expect(page.locator("#guide")).to_contain_text("draft a supported message")
            declined = state()
            assert declined["turns"][-1]["response"]["kind"] == "refuse"
            press("#questions button:first-child")
            expect(page.locator("#prompt")).to_have_value("How many objects?")
            press('[data-color="blue"]')
            expect(page.locator("#prompt")).to_be_focused()
            expect(page.locator("#prompt")).to_have_value("Make Accent blue")
            assert state() == declined
            press("#propose")
            expect(page.locator("#approve")).to_be_visible()
            proposed = state()
            assert (
                proposed["phase"] == "PROPOSED"
                and proposed["scene"] == declined["scene"]
            )
            press("#reject")
            expect(page.locator("#prompt")).to_be_visible()
            assert state()["scene"] == declined["scene"]
            print(
                "Duplicate field withheld, valid receipt restored. Draft required Send, rejection preserved scene."
            )
            page.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path="/usr/bin/chromium")
        probe(browser, Path(sys.argv[1]))
        browser.close()
