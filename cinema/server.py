"""HTTP server for the FormFlux 3D Cinema viewer.

Usage:
    python -m cinema.server [--host 127.0.0.1] [--port 8000]
"""

from __future__ import annotations

import argparse
import http.server
import mimetypes
import pathlib
import socketserver
import urllib.parse

from cinema.scene import build_scene_bundle

STATIC_DIR = pathlib.Path(__file__).resolve().parent / "static"


class CinemaHandler(http.server.BaseHTTPRequestHandler):
    """Serves static frontend assets and the unified binary 3D scene bundle."""

    def _send(self, status: int, body: bytes, content_type: str, cache: str = "no-store") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urllib.parse.urlparse(self.path).path

        if path == "/api/all_episodes":
            try:
                bundle = build_scene_bundle()
                self._send(200, bundle, "application/octet-stream")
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
        self._send(200, candidate.read_bytes(), mime or "application/octet-stream")

    def log_message(self, format: str, *args: object) -> None:
        return


class ThreadingCinemaServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    parser = argparse.ArgumentParser(description="FormFlux 3D Cinema server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    # Warm-up validation so geometry errors fail fast at startup.
    build_scene_bundle()
    server = ThreadingCinemaServer((args.host, args.port), CinemaHandler)
    print(f"Serving FormFlux Cinema at http://localhost:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
