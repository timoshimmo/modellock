"""Exercise RND-QA-007/013/014 across real browser, scheduler and worker boundaries."""

from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright, expect
from prototype.project import Project
from prototype import jobs
from .browser import launch


def exercise():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path="/usr/bin/chromium")
        page = browser.new_page(viewport=dict(width=390, height=844))
        status = page.locator("#jobStatus")
        with launch(tmp) as url:
            page.goto(url)
            page.click("#sample")
            page.click("#select")
            page.fill("#prompt", "Make Accent sage")
            page.click("#propose")
            page.click("#approve")
            page.click("#render")
            expect(status).to_have_text("RENDERING", timeout=30000)
            page.click("#cancel")
            expect(status).to_have_text("CANCELLED", timeout=15000)
            state = page.request.get(page.url + "state").json()
            assert not state["outputs"] and state["report"] is None
            assert state["job"]["events"][-1]["reason"] == "STOP_DURING_RENDERING"
            assert state["job"]["usage"]["completed"] == 0
            assert page.request.get(page.url + "still.png").status == 409
            print("Phone cancelled active render, no published output", flush=True)

        # Stage the committed request left behind by an interrupted scheduler.
        store = Project(Path(tmp) / "project.sqlite")
        try:
            request = dict(
                project=state["project"],
                version=state["version"],
                key="recovery-test",
                view="Interior",
                profile="room-cpu-v1",
            )
            pending = store.change("render", request)["job"]
            assert pending["id"] != state["job"]["id"] and pending["status"] == "QUEUED"
        finally:
            store.db.close()
        with launch(tmp) as url:
            page.goto(url)
            expect(status).to_have_text("FAILED", timeout=15000)
            interrupted = page.request.get(page.url + "state").json()["job"]
            assert interrupted["error"] == "INTERRUPTED"
            page.click("#retry")
            expect(status).to_have_text("COMPLETE", timeout=420000)
            result = page.request.get(page.url + "state").json()
            job = result["job"]
            assert pending["id"] == job["id"] and job["attempt"] == 2
            assert job["events"][:2] == interrupted["events"]
            assert job["events"][2]["reason"] == "RETRY"
            assert job["usage"]["completed"] == 1 and job["usage"]["charges"] == 0
            assert len(result["outputs"]) == 1
            assert (
                jobs.sha(page.request.get(page.url + "still.png").body())
                == result["report"]["png"]
            )
            print(
                "Recovered queued job, completed attempt 2 once, zero charges",
                result["report"]["png"],
            )
        browser.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    exercise()
