"""CHAT-001/002 · AI-FR and AI-QA 004, 006, 011, 013. No render or approval."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from harness.stage1.browser import launch
from harness.stage1.r1.ux import seed


def probe(browser, folder, width, height, touch):
    with TemporaryDirectory() as root:
        seed(root, folder)
        with launch(root) as url:
            page = browser.new_page(
                viewport=dict(width=width, height=height),
                is_mobile=touch,
                has_touch=touch,
            )
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            prompt = page.locator("#prompt")
            guide = page.locator("#guide")
            inspector = page.locator("#objects")
            history = page.locator("#conversation [data-kind]")

            def state():
                response = page.request.get(page.url + "state")
                assert response.ok
                return response.json()

            def choose(selector):
                button = page.locator(selector)
                if touch:
                    button.tap()
                else:
                    button.press("Enter")

            def draft(selector, expected):
                before = state()
                choose(selector)
                expect(prompt).to_have_value(expected)
                expect(prompt).to_be_focused()
                expect(page.locator("#approve")).to_be_hidden()
                assert state() == before

            def send(kind, text=None):
                count = history.count()
                if text is not None:
                    prompt.fill(text)
                choose("#propose")
                expect(history).to_have_count(count + 1)
                expect(history.last).to_have_attribute("data-kind", kind)
                current = state()
                assert current["scene"] == baseline
                assert (current["proposal"] is not None) == (kind == "propose")
                expect(inspector).to_have_value("Floor")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                return current

            expect(page.locator("#still")).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            choose("#rollback")
            expect(prompt).to_be_visible()
            baseline = state()["scene"]
            inspector.select_option("Floor")
            if touch:
                choose("#theme")

            send("clarify", "Paint Accent")
            expect(guide).to_contain_text("Your request names Accent")
            expect(guide).not_to_contain_text("Accent is selected")
            draft('[data-color="sage"]', "Make Accent sage")
            first = send("propose", "Use clay")
            draft("#revise", "Make Accent clay")
            choose("#cancelEdit")
            expect(page.locator("#reviewHeading")).to_be_focused()
            assert state() == first
            choose("#reject")
            expect(prompt).to_be_visible()

            send("clarify", "Could we make that one blue?")
            draft("#completeTarget", "Accent")
            second = send("propose")
            assert second["turns"][-1]["prompt"] == "Accent"
            page.reload()
            expect(page.locator("#revise")).to_be_visible()
            inspector.select_option("Floor")
            draft("#revise", "Make Accent blue")
            replacement = send("propose")
            assert replacement["proposal"]["id"] != second["proposal"]["id"]
            assert replacement["proposal"]["color"] == "#436486"
            draft("#revise", "Make Accent blue")
            send("refuse", "Move the walls")
            expect(guide).to_contain_text("No proposal is pending")
            expect(page.locator("#completeTarget")).to_be_hidden()
            draft("#questions button:last-child", "What colour is Accent?")
            result = send("answer")
            expect(guide).to_contain_text("No change was made")
            assert result["clarification"] is None and not errors, errors
            print(
                width,
                "touch" if touch else "keyboard",
                "Floor inspection, both split replies, cancellation, reload, revision, refusal and answer preserved scene",
            )
            page.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path="/usr/bin/chromium")
        for size in ((320, 640, True), (390, 844, True), (1440, 900, False)):
            probe(browser, Path(sys.argv[1]), *size)
        browser.close()
