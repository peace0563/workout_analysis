#!/usr/bin/env python3

"""Hevy analytics server for local hosting and Render."""

from argparse import ArgumentParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import json
import os
import base64
import hmac

ROOT = Path(__file__).resolve().parent


def main():

    parser = ArgumentParser(description=__doc__)

    parser.add_argument(
        "--folder",
        type=Path,
        default=ROOT / "workouts",
        help="Folder containing Hevy CSV exports"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=8000
    )

    args = parser.parse_args()

    folder = args.folder.expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)

    # Hosting configuration
    on_render = os.getenv("RENDER") == "true"

    port = int(os.getenv("PORT", args.port))
    host = "0.0.0.0" if on_render else "127.0.0.1"

    # Authentication configuration
    username = os.getenv("DASHBOARD_USERNAME", "admin")
    password = os.getenv("DASHBOARD_PASSWORD")

    if on_render and not password:
        raise RuntimeError(
            "Set DASHBOARD_PASSWORD in Render environment variables"
        )

    class Handler(BaseHTTPRequestHandler):

        def respond(self, code, content, content_type):

            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(content)

        def authenticate(self):

            if not on_render:
                return True

            credentials = base64.b64encode(
                f"{username}:{password}".encode()
            ).decode()

            expected = f"Basic {credentials}"
            supplied = self.headers.get("Authorization", "")

            if hmac.compare_digest(
                supplied.encode(),
                expected.encode()
            ):
                return True

            self.send_response(401)
            self.send_header(
                "WWW-Authenticate",
                'Basic realm="Hevy Dashboard"'
            )
            self.send_header("Content-Length", "0")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()

            return False

        def do_HEAD(self):

            self.do_GET()

        def do_GET(self):

            path = urlsplit(self.path).path

            # Host validation for local hosting only
            if not on_render:

                request_host = self.headers.get(
                    "Host", ""
                ).lower()

                allowed_hosts = {
                    f"localhost:{port}",
                    f"127.0.0.1:{port}",
                    "localhost",
                    "127.0.0.1"
                }

                if request_host not in allowed_hosts:
                    return self.respond(
                        403,
                        b"Forbidden",
                        "text/plain"
                    )

            # Render health check endpoint
            if path == "/health":
                return self.respond(
                    200,
                    b"OK",
                    "text/plain"
                )

            # Protect website and workout API
            if not self.authenticate():
                return

            # Dashboard
            if path in ("/", "/index.html"):

                return self.respond(
                    200,
                    (ROOT / "index.html").read_bytes(),
                    "text/html; charset=utf-8"
                )

            # Read workout CSV folder
            if path == "/api/hevy-folder":

                entries = []

                for item in sorted(folder.iterdir()):

                    if (
                        item.is_symlink()
                        or not item.is_file()
                        or item.suffix.lower() != ".csv"
                    ):
                        continue

                    try:
                        stat = item.stat()

                        value = item.read_text(
                            encoding="utf-8-sig"
                        )

                        entries.append({
                            "name": item.name,
                            "size": stat.st_size,
                            "modified": (
                                stat.st_mtime_ns // 1_000_000
                            ),
                            "text": value
                        })

                    except (OSError, UnicodeError):
                        continue

                payload = json.dumps({
                    "kind": "hevy-local-folder-v1",
                    "folder": folder.name,
                    "files": entries
                }, ensure_ascii=False).encode("utf-8")

                return self.respond(
                    200,
                    payload,
                    "application/json; charset=utf-8"
                )

            if path == "/favicon.ico":
                return self.respond(
                    204,
                    b"",
                    "image/x-icon"
                )

            return self.respond(
                404,
                b"Not found",
                "text/plain; charset=utf-8"
            )

    server = ThreadingHTTPServer(
        (host, port),
        Handler
    )

    print(f"Hevy dashboard: http://{host}:{port}", flush=True)
    print(f"Watching CSV folder: {folder}", flush=True)
    print("Press Ctrl+C to stop the server.", flush=True)

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        pass

    finally:
        server.server_close()


if __name__ == "__main__":
    main()
