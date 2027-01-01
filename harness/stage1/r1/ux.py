"""Prompt 14 R1 independent UX probe. Replay synthetic results without rendering."""

import json
from pathlib import Path
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

from harness.stage1.browser import launch
from prototype import jobs
from prototype.project import Project


def seed(directory, fixture):
    project = Project(Path(directory) / "project.sqlite")
    with project.db:
        for path in [
            jobs.LAB / "stage1/blocked.fbx",
            jobs.SAMPLE,
            jobs.ROOT / "importer/expected.json",
            fixture / "audit.json",
            fixture / "facts.json",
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


def fields(page, panel):
    listing = page.locator("#" + panel)
    expect(listing).to_be_visible()
    return dict(
        zip(
            listing.locator("dt").all_text_contents(),
            listing.locator("dd").all_text_contents(),
            strict=True,
        )
    )


def check_receipt(page, report, saved=False):
    links = report["lineage"]
    assert links["missing"] == [] and links["delivery"] == "BLOCKED"
    assert fields(page, "savedLinks" if saved else "reportLinks") == {
        "Report ID": report["id"],
        "Import run": links["importRun"],
        "Audit": links["audit"],
        "Turn": links["turn"],
        "Approval": links["approvalId"],
        "Job": report["job"]["id"],
        "Missing links": "None recorded",
    }
    dimensions = ["Geometry", "Camera", "Appearance"]
    diagnostics = report["job"]["diagnostics"]
    assert all(diagnostics[key.lower()] == "PASS" for key in dimensions)
    assert fields(page, "savedChecks" if saved else "checks") == dict.fromkeys(
        dimensions, "Matched"
    )
    assert diagnostics["image"]["status"] == "PASS"
    image = page.locator("#savedImageCheck" if saved else "#imageCheck")
    expect(image).to_be_visible()
    expect(image).to_have_text(
        "Pixel variation · PASS · " + diagnostics["image"]["reason"]
    )
    raw = page.locator("#savedReport" if saved else "#report")
    expect(raw).to_be_visible()
    assert json.loads(raw.text_content()) == report


def probe(browser, fixture, width, height, touch):
    with tempfile.TemporaryDirectory() as directory:
        seed(directory, fixture)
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
            for section in ("job", "audit", "evidence"):
                page.locator(f"#{section} summary").press("Enter")
            report = json.loads((fixture / "report.json").read_bytes())
            assert report == state["report"] and report["job"] == state["job"]
            assert report["lineage"]["approvalId"] == jobs.digest(state["receipt"])
            assert report["lineage"]["conversation"] == [
                turn["id"] for turn in state["turns"]
            ]
            expect(page.locator("#jobId")).to_have_text(report["job"]["id"])
            rows = page.locator("#timeline li")
            expect(rows).to_have_count(len(report["job"]["events"]))
            for index, event in enumerate(report["job"]["events"]):
                row = rows.nth(index)
                expect(row).to_be_visible()
                expect(row.locator("strong")).to_have_text(f"#{event['seq']}")
                expect(row.locator("span")).to_contain_text(event["status"])
                expect(row.locator("small")).to_contain_text("Wall time")
            audit = json.loads((fixture / "audit.json").read_bytes())
            assert audit == state["audit"]
            assert jobs.digest(audit) == report["lineage"]["audit"]
            assert state["protected"] == json.loads(
                (fixture / "manifest.json").read_bytes()
            )
            expect(page.locator("#previewStatus")).to_have_text(
                "File integrity · SHA-256 matched. Preview decoded."
            )
            expect(page.locator("#renderInfo")).to_contain_text(
                "Delivery remains blocked"
            )
            check_receipt(page, report)
            for field in ("baseline", "source", "manifest", "importRun"):
                assert state[field] == report["lineage"][field]
                expect(page.locator("#lineage")).to_contain_text(state[field])
            assert (
                page.locator("#limitations li").all_text_contents() == state["warnings"]
            )
            findings = fields(page, "auditFacts")
            assert findings["Status"] == audit["status"] == "partial"
            assert (
                findings["Source appearance"]
                == audit["classification"]
                == "flat colours"
            )
            assert audit["eligibility"]["verified"] is False
            assert audit["eligibility"]["preview"] is True
            assert findings["Verified output"] == "Blocked"
            assert findings["Local preview"] == "Eligible"
            assert (
                fields(page, "lineage")["Eligibility"] == audit["eligibility"]["reason"]
            )
            assert findings["Losses"].splitlines() == audit["losses"]
            for key in ("Recovered", "Unavailable"):
                for value in audit[key.lower()].values():
                    assert value in findings[key]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            tile = page.locator("#revisions button")
            tile.press("Enter")
            expect(page.locator("#closeRevision")).to_be_focused()
            expect(page.locator("#downloadReport")).to_be_visible()
            page.locator("#savedDetails summary").press("Enter")
            check_receipt(page, report, saved=True)
            page.keyboard.press("Escape")
            expect(tile).to_be_focused()

            expect(page.locator("#savedReport")).to_be_empty()
            # A damaged saved image must not reuse the previous dialog receipt.
            page.route("**/outputs/*.png", lambda route: route.fulfill(body=b"invalid"))
            tile.press("Enter")
            expect(page.locator("#revisionError")).to_contain_text(
                "could not be checked"
            )
            for panel in (
                "savedStill",
                "savedChecks",
                "savedLinks",
                "savedImageCheck",
                "savedDetails",
                "downloadReport",
            ):
                expect(page.locator("#" + panel)).to_be_hidden()
            page.unroute("**/outputs/*.png")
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
            expect(page.locator("#selectionNote")).to_contain_text("Inspection only")
            page.locator("#objectHeading").press("Enter")
            tide = state["protected"]["objects"]["Tide"]
            assert fields(page, "protectedFacts")["Signature"] == tide["signature"]
            picker.press("Home")
            picker.press("ArrowDown")
            expect(picker).to_have_value("Accent")
            expect(page.locator("#inspectName")).to_contain_text("Scene / Accent")
            assert (
                picker.locator("option").count() == len(state["scene"]["objects"]) + 1
            )
            facts = fields(page, "protectedFacts")
            accent = state["protected"]["objects"]["Accent"]
            assert facts["Source mapping"] == "FBX · " + str(accent["sourceId"])
            assert facts["Identity scope"] == state["protected"]["mapping"]
            assert facts["Signature"] == accent["signature"]
            assert facts["Triangles"] == str(accent["faces"])
            assert facts["Appearance"] == audit["areas"]["Accent"]
            assert accent["material"]["name"] in facts["Material boundary"]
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
            expect(page.locator("#previewStatus")).to_contain_text("report withheld")
            for panel in (
                "still",
                "switchView",
                "checks",
                "renderChecks",
                "imageCheck",
                "evidence",
                "report",
                "reportLinks",
            ):
                expect(page.locator("#" + panel)).to_be_hidden()
            for panel in ("checks", "imageCheck", "report", "reportLinks"):
                expect(page.locator("#" + panel)).to_be_empty()
            expect(
                page.get_by_text("Matched", exact=True).filter(visible=True)
            ).to_have_count(0)
            # A distinct, scoped approval check is independent of the preview.
            expect(page.locator("#verification")).to_contain_text("scene only")
            page.unroute("**/still.png")
            page.locator("#refresh").press("Enter")
            expect(page.locator("#still")).to_be_visible()
            check_receipt(page, report)
            assert page.request.get(page.url + "state").json() == state
            print(
                width,
                "corrupt live and saved previews withheld, refresh restored receipt",
            )
            assert not errors, errors
            page.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path="/usr/bin/chromium")
        print("Chromium", browser.version)
        fixture = (
            Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("run")
        )
        probe(browser, fixture, 390, 844, True)
        probe(browser, fixture, 1440, 960, False)
        browser.close()
