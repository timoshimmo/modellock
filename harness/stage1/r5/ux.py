"""Exercise slot recovery, explicit review and cancellation on the R5 build."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from harness.stage1.browser import launch
from harness.stage1.r1.ux import seed


def probe(browser, folder, width, touch):
    with TemporaryDirectory() as root:
        seed(root, folder)
        with launch(root) as url:
            page = browser.new_page(
                viewport=dict(width=width, height=860), is_mobile=touch, has_touch=touch
            )
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url)

            def state():
                return page.request.get(page.url + "state").json()

            def choose(selector):
                if touch:
                    page.locator(selector).tap()
                else:
                    page.locator(selector).press("Enter")

            def send(kind, text=None):
                history = page.locator("#conversation [data-kind]")
                count = history.count()
                if text is not None:
                    page.fill("#prompt", text)
                choose("#propose")
                expect(history).to_have_count(count + 1)
                expect(history.last).to_have_attribute("data-kind", kind)
                current = state()
                assert current["scene"] == base["scene"]
                assert (current["proposal"] is not None) == (kind == "propose")
                return current

            expect(page.locator("#still")).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            choose("#rollback")
            expect(page.locator("#prompt")).to_be_visible()
            base = state()
            before = send("clarify", "Could we make that one blue?")
            button = page.locator("#completeTarget")
            expect(button).to_have_text("Use Accent for blue")
            choose("#completeTarget")
            expect(page.locator("#prompt")).to_have_value("Accent")
            expect(page.locator("#prompt")).to_be_focused()
            assert state() == before
            pending = send("propose")
            assert pending["proposal"]["color"] == "#436486"
            choose("#revise")
            send("refuse", "Please don’t tint Accent blue.")
            expect(page.locator("#approve")).to_be_hidden()
            expect(button).to_be_hidden()
            send("answer", "Which camera am I looking through right now?")
            expect(page.locator("#conversation li").last).to_contain_text("Interior")
            send("clarify", "Make Accent warmer")
            expect(page.locator("#guide")).to_contain_text("Choose one colour")
            result = send("propose", "Use clay")
            assert result["proposal"]["id"] != pending["proposal"]["id"]
            assert result["proposal"]["color"] == "#ba684c"
            choose("#reject")
            expect(page.locator("#prompt")).to_be_visible()
            assert state()["scene"] == base["scene"] and not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            print(
                width,
                "drafted missing target, withdrew consent on refusal, answered camera, clarified colour, rejected change",
            )
            page.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path="/usr/bin/chromium")
        for width in (390, 1440):
            probe(browser, Path(sys.argv[1]), width, width == 390)
        browser.close()
