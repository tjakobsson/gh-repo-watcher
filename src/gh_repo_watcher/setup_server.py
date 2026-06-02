from __future__ import annotations

import time
from dataclasses import dataclass
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from queue import Queue
from urllib.parse import parse_qs, urlparse

from gh_repo_watcher.manifest import GitHubAppManifest


@dataclass(frozen=True)
class ManifestCallback:
    code: str
    state: str | None


class _CallbackHandler(BaseHTTPRequestHandler):
    queue: Queue[ManifestCallback]
    expected_path: str

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        parsed = urlparse(self.path)
        if parsed.path != self.expected_path:
            self.send_response(404)
            self.end_headers()
            return

        params = parse_qs(parsed.query)
        code = params.get("code", [""])[0]
        state = params.get("state", [None])[0]
        if not code:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Missing code")
            return

        self.queue.put(ManifestCallback(code=code, state=state))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"GitHub App manifest code received. You can close this tab.")

    def log_message(self, format: str, *args: object) -> None:
        return


def wait_for_manifest_callback(
    host: str = "127.0.0.1",
    port: int = 3000,
    path: str = "/github/app-manifest/callback",
    timeout_seconds: int = 300,
) -> ManifestCallback:
    queue: Queue[ManifestCallback] = Queue(maxsize=1)

    class Handler(_CallbackHandler):
        pass

    Handler.queue = queue
    Handler.expected_path = path

    server = HTTPServer((host, port), Handler)
    server.timeout = timeout_seconds
    server.handle_request()
    if queue.empty():
        raise TimeoutError("Timed out waiting for GitHub App manifest callback.")
    return queue.get_nowait()


def serve_registration_form_until_callback(
    manifest: GitHubAppManifest,
    org: str,
    state: str | None = None,
    host: str = "127.0.0.1",
    port: int = 3000,
    callback_path: str = "/github/app-manifest/callback",
    timeout_seconds: int = 300,
    github_web_url: str = "https://github.com",
) -> ManifestCallback:
    queue: Queue[ManifestCallback] = Queue(maxsize=1)
    started_at = time.monotonic()

    class Handler(_CallbackHandler):
        def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
            parsed = urlparse(self.path)
            if parsed.path in ("/", "/register"):
                self._write_registration_form(manifest, org, state)
                return
            super().do_GET()

        def _write_registration_form(
            self,
            manifest: GitHubAppManifest,
            org: str,
            state: str | None,
        ) -> None:
            action = manifest.registration_url(org, state, web_url=github_web_url)
            body = f"""<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>Register gh-repo-watcher</title></head>
  <body>
    <h1>Register gh-repo-watcher</h1>
    <p>This submits the GitHub App Manifest to GitHub for organization {escape(org)}.</p>
    <form action="{escape(action)}" method="post">
      <input type="hidden" name="manifest" value="{escape(manifest.form_value())}">
      <button type="submit">Create GitHub App</button>
    </form>
  </body>
</html>
""".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    Handler.queue = queue
    Handler.expected_path = callback_path

    server = HTTPServer((host, port), Handler)
    server.timeout = 1
    while queue.empty() and time.monotonic() - started_at < timeout_seconds:
        server.handle_request()
    if queue.empty():
        raise TimeoutError("Timed out waiting for GitHub App manifest callback.")
    return queue.get_nowait()
