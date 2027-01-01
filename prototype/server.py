"""Single-user loopback server. Launch link is consumed on first use."""

import argparse
import fcntl
from concurrent.futures import ThreadPoolExecutor
from http.cookies import SimpleCookie
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import secrets
import sqlite3
from .jobs import ROOT, SAMPLE, Denied, need, encode
from .project import Project
from .provenance import lookup


def request_size(headers, upload):
    lengths = headers.get_all("Content-Length", [])
    need(
        len(lengths) == 1
        and len(lengths[0]) <= 9
        and lengths[0].isascii()
        and lengths[0].isdecimal()
        and "Transfer-Encoding" not in headers
        and "Content-Encoding" not in headers,
        "INVALID_REQUEST",
    )
    if upload:
        need(
            headers.get_all("Content-Type") == ["application/octet-stream"]
            and all(
                len(headers.get_all(key, [])) == 1 for key in ("X-Project", "X-Version")
            ),
            "INVALID_UPLOAD",
        )
    size = int(lengths[0])
    need(0 < size <= (250000 if upload else 2048), "SIZE_LIMIT")
    return size


def unique(items):
    result = {}
    for k, v in items:
        need(k not in result, "INVALID_REQUEST")
        result[k] = v
    return result


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, *args):
        pass

    def send(self, data: bytes, mime: str = "application/json", code: int = 200):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
        if code == 303:
            self.send_header("Location", "/")
            self.send_header(
                "Set-Cookie",
                f"ml{self.server.server_port}={self.server.session}; HttpOnly; SameSite=Strict; Path=/",
            )
        self.end_headers()
        self.wfile.write(data)

    def dispatch(self):
        server = self.server
        need(self.headers.get_all("Host") == [server.host], "FORBIDDEN")
        if (
            self.command == "GET"
            and server.ticket
            and self.path == "/start/" + server.ticket
        ):
            server.ticket = None
            return self.send(b"", code=303)
        cookie = SimpleCookie(self.headers.get("Cookie", "")).get(
            f"ml{server.server_port}"
        )
        need(cookie and cookie.value == server.session, "FORBIDDEN")
        project = server.project
        if self.command == "GET":
            if self.path == "/":
                return self.send(
                    (ROOT / "web/index.html").read_bytes(), "text/html; charset=utf-8"
                )
            if self.path == "/state":
                return self.send(encode(project.state()))
            if self.path == "/room.fbx":
                return self.send(SAMPLE.read_bytes(), "application/octet-stream")
            if self.path.startswith("/lineage/") and self.path.endswith(".json"):
                return self.send(
                    encode(lookup(project.state(), self.path[len("/lineage/") : -5]))
                )
            if self.path.startswith("/outputs/"):
                for output in project.state()["outputs"]:
                    prefix = "/outputs/" + output["id"]
                    if self.path == prefix + ".png":
                        return self.send(project.read(output["png"]), "image/png")
                    if self.path == prefix + ".json":
                        return self.send(encode(output["report"]))
                raise Denied("UNKNOWN_RESOURCE")
            if self.path == "/still.png":
                state = project.state()
                need(state["phase"] == "RENDERED", "NO_PREVIEW")
                return self.send(project.read(state["report"]["png"]), "image/png")
            raise Denied("UNKNOWN_RESOURCE")
        need(
            self.headers.get_all("Origin") == ["http://" + server.host]
            and self.headers.get_all("X-ModelLock") == ["1"],
            "FORBIDDEN",
        )
        upload = self.path == "/upload"
        size = request_size(self.headers, upload)
        raw = self.rfile.read(size)
        need(len(raw) == size, "INCOMPLETE")
        if upload:
            request = dict(
                project=self.headers.get("X-Project"),
                version=int(self.headers.get("X-Version", "-1")),
            )
        else:
            need(
                self.headers.get_content_type() == "application/json", "INVALID_REQUEST"
            )
            request = json.loads(raw, object_pairs_hook=unique)
            need(type(request) is dict, "INVALID_REQUEST")
        result = project.change(self.path[1:], request, raw if upload else b"")
        if self.path in ("/render", "/retry") and result["job"]["status"] == "QUEUED":
            if not server.schedule(result["job"]):
                result = project.state()
        return self.send(encode(result))

    def do_GET(self):
        try:
            self.dispatch()
        except Denied as exc:
            self.send(
                encode(dict(error=str(exc))),
                code=403 if str(exc) == "FORBIDDEN" else 409,
            )
        except (ValueError, RecursionError):
            self.send(encode(dict(error="INVALID_REQUEST")), code=400)
        except Exception:
            self.send(encode(dict(error="LOCAL_FAILURE")), code=500)

    do_POST = do_GET


class Local(HTTPServer):
    def __init__(self, path: Path, port: int = 0):
        super().__init__(("127.0.0.1", port), Handler)
        self.path = path
        self.lock = path.with_suffix(".lock").open("a")
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.project = Project(path)
        self.project.recover()
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.pending = {}
        self.host = f"127.0.0.1:{self.server_port}"
        self.session = secrets.token_urlsafe()
        self.ticket = secrets.token_urlsafe()

    def schedule(self, job):
        ticket = (job["id"], job["attempt"])
        if ticket not in self.pending:
            try:
                self.pending[ticket] = self.pool.submit(self.process, *ticket)
            except (RuntimeError, OSError):
                # Keep a rejected submission until its failure commits, even
                # when another writer temporarily owns the database.
                self.pending[ticket] = None
                self.service_actions()
                return False
        return True

    def service_actions(self):
        # HTTPServer owns this connection. Never use it from a Future callback.
        for ticket, future in list(self.pending.items()):
            if future is not None and not future.done():
                continue
            if future is None or future.cancelled() or future.exception() is not None:
                try:
                    self.project.worker_lost(*ticket, before_claim=future is None)
                except sqlite3.OperationalError:
                    continue  # retry on the next server tick after transient contention
                except Denied:
                    # Corrupt state already blocks all disclosure. Do not replace it.
                    pass
            del self.pending[ticket]

    def process(self, identity, attempt):
        owner = Project(self.path)
        try:
            owner.run(identity, attempt)
        except Denied as exc:
            if str(exc) not in ("STALE_ATTEMPT", "ALREADY_CLAIMED"):
                raise
        finally:
            owner.db.close()

    def server_close(self):
        if hasattr(self, "pool"):
            self.pool.shutdown(wait=True)
            self.service_actions()
        if hasattr(self, "lock"):
            self.lock.close()
        if hasattr(self, "project"):
            self.project.db.close()
        super().server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, default=Path.home() / ".modellock-r4")
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    os.umask(0o077)
    args.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    need(
        args.directory.stat().st_uid == os.getuid()
        and not args.directory.stat().st_mode & 0o077,
        "PRIVATE_DIRECTORY_REQUIRED",
    )
    with Local(args.directory / "project.sqlite", args.port) as server:
        print(f"http://{server.host}/start/{server.ticket}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
