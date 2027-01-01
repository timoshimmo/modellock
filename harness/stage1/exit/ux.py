"""Prompt 14 independent UX probe. Replay synthetic results without rendering."""

import json
from pathlib import Path
import tempfile

from playwright.sync_api import expect, sync_playwright

from harness.stage1.browser import launch
from prototype import jobs
from prototype.project import Project


def seed(directory):
    fixture = jobs.LAB / "stage1/stills/evidence"
    project = Project(Path(directory) / "project.sqlite")
    with project.db:
        for path in [
            jobs.LAB / "stage1/blocked.fbx",
            jobs.SAMPLE,
            jobs.ROOT / "importer/expected.json",
            fixture / "baseline.json",
            fixture / "manifest.json",
            fixture / "capture.json",
            fixture / "still.png",
        ]:
            project.store(path.read_bytes())
        for event in json.loads((fixture / "history.json").read_bytes()):
            project.append(project.state()["revision"], event)
            if event["action"] == "render":
                break
        assert project.state()["phase"] == "RENDERED"
    project.db.close()


def probe(browser, width, height, touch):
    with tempfile.TemporaryDirectory() as directory:
        seed(directory)
        with launch(directory) as url:
            page = browser.new_page(
                viewport=dict(width=width, height=height),
                is_mobile=touch,
                has_touch=touch,
            )
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(url)
            expect(page.locator("#still")).to_be_visible()
            state = page.request.get(page.url + "state").json()
            for section in ("audit", "evidence"):
                page.locator(f"#{section} summary").press("Enter")
            for field in ("baseline", "source", "manifest"):
                expect(page.locator("#lineage")).to_contain_text(state[field])
            assert (
                page.locator("#limitations li").all_text_contents() == state["warnings"]
            )
            assert json.loads(page.locator("#report").text_content()) == state["report"]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            tile = page.locator("#revisions button")
            tile.press("Enter")
            expect(page.locator("#closeRevision")).to_be_focused()
            expect(page.locator("#downloadReport")).to_be_visible()
            for panel in ("checks", "savedChecks"):
                assert page.locator(f"#{panel} dt").all_text_contents() == [
                    "Geometry",
                    "Camera",
                    "Appearance",
                ]
                assert (
                    page.locator(f"#{panel} dd").all_text_contents() == ["Matched"] * 3
                )
            page.keyboard.press("Escape")
            expect(tile).to_be_focused()

            page.locator("#switchView").press("Enter")
            scene = page.locator("#scene")
            scene.scroll_into_view_if_needed()
            scene.screenshot()
            (scene.tap if touch else scene.click)()
            picker = page.get_by_role("combobox", name="Hierarchy")
            expect(picker).to_have_value("Tide")
            expect(page.locator("#inspectName")).to_contain_text("Artwork / Tide")
            picker.press("Home")
            picker.press("ArrowDown")
            expect(picker).to_have_value("Accent")
            expect(page.locator("#inspectName")).to_contain_text("Scene / Accent")
            assert (
                picker.locator("option").count() == len(state["scene"]["objects"]) + 1
            )
            scene.press("Home")
            before = scene.screenshot()
            scene.press("ArrowRight")
            assert scene.screenshot() != before
            scene.press("Home")
            assert scene.screenshot() == before
            assert page.request.get(page.url + "state").json() == state
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            print(
                width,
                "selection, orbit, immutable state, audit, reports and dialog focus OK",
            )
            page.route("**/still.png", lambda route: route.fulfill(body=b"invalid"))
            page.locator("#refresh").press("Enter")
            expect(page.get_by_role("alert")).to_contain_text(
                "Image integrity check failed"
            )
            expect(page.locator("#still")).to_be_hidden()
            print(
                width,
                "withheld preview; current checks:",
                page.locator("#checks").inner_text().splitlines(),
            )
            assert not errors, errors
            page.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path="/usr/bin/chromium")
        print("Chromium", browser.version)
        probe(browser, 390, 844, True)
        probe(browser, 1440, 960, False)
        browser.close()
