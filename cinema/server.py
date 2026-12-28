"""HTTP server for the FormFlux 3D Cinema viewer.

Usage:
    python -m cinema.server [--host 127.0.0.1] [--port 8000]
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import http.server
import mimetypes
import os
import pathlib
import socketserver
import threading
import urllib.parse

from cinema.scene import build_scene_bundle

STATIC_DIR = pathlib.Path(__file__).resolve().parent / "static"

_bundle_lock = threading.Lock()
_bundle_raw: bytes | None = None
_bundle_gz: bytes | None = None
_bundle_etag: str = ""


def _load_bundle(force: bool = False) -> tuple[bytes, bytes, str]:
    """Return cached (raw_bytes, gzip_bytes, etag) for the unified 3D scene."""
    global _bundle_raw, _bundle_gz, _bundle_etag
    with _bundle_lock:
        if force or _bundle_raw is None or _bundle_gz is None:
            raw = build_scene_bundle()
            gz = gzip.compress(raw, compresslevel=5)
            etag = f'"{hashlib.sha256(raw).hexdigest()[:16]}"'
            _bundle_raw, _bundle_gz, _bundle_etag = raw, gz, etag
        return _bundle_raw, _bundle_gz, _bundle_etag


class CinemaHandler(http.server.BaseHTTPRequestHandler):
    """Serves static frontend assets and the cached binary 3D scene bundle."""

    def _send(
        self,
        status: int,
        body: bytes,
        content_type: str,
        cache: str = "no-store",
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", cache)
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/healthz":
            self._send(200, b"ok", "text/plain; charset=utf-8")
            return

        if path == "/api/all_episodes":
            qs = urllib.parse.parse_qs(parsed.query)
            force = qs.get("reload", ["0"])[0] == "1"
            try:
                raw, gz, etag = _load_bundle(force=force)
                if not force and self.headers.get("If-None-Match") == etag:
                    self.send_response(304)
                    self.send_header("ETag", etag)
                    self.end_headers()
                    return
                accept_enc = self.headers.get("Accept-Encoding", "")
                if "gzip" in accept_enc:
                    self._send(
                        200,
                        gz,
                        "application/octet-stream",
                        cache="public, max-age=3600",
                        extra_headers={
                            "Content-Encoding": "gzip",
                            "ETag": etag,
                            "Vary": "Accept-Encoding",
                        },
                    )
                else:
                    self._send(
                        200,
                        raw,
                        "application/octet-stream",
                        cache="public, max-age=3600",
                        extra_headers={"ETag": etag, "Vary": "Accept-Encoding"},
                    )
            except Exception as exc:
                self._send(500, str(exc).encode("utf-8"), "text/plain; charset=utf-8")
            return

        rel = "index.html" if path in ("/", "/index.html") else path.lstrip("/")
        candidate = (STATIC_DIR / rel).resolve()
        if not candidate.is_file() or STATIC_DIR not in candidate.parents:
            self._send(404, b"Not found", "text/plain; charset=utf-8")
            return

        mime, _ = mimetypes.guess_type(candidate.name)
        if candidate.suffix == ".js":
            mime = "application/javascript; charset=utf-8"
        elif candidate.suffix == ".css":
            mime = "text/css; charset=utf-8"
        elif candidate.suffix == ".html":
            mime = "text/html; charset=utf-8"
        self._send(200, candidate.read_bytes(), mime or "application/octet-stream", cache="public, max-age=300")

    def log_message(self, format: str, *args: object) -> None:
        return


class ThreadingCinemaServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    default_port = int(os.environ.get("PORT", "8000"))
    default_host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"

    parser = argparse.ArgumentParser(description="FormFlux 3D Cinema server")
    parser.add_argument("--host", default=default_host)
    parser.add_argument("--port", type=int, default=default_port)
    args = parser.parse_args()

    raw, gz, _ = _load_bundle()
    print(
        f"Cached scene bundle: {len(raw):,} bytes raw / {len(gz):,} bytes gzip",
        flush=True,
    )
    server = ThreadingCinemaServer((args.host, args.port), CinemaHandler)
    print(f"Serving FormFlux Cinema at http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
