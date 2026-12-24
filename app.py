#!/usr/bin/env python3
"""Local-only Hevy analytics server. Python 3 standard library; no packages needed."""
from argparse import ArgumentParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json
import os

ROOT = Path(__file__).resolve().parent

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=ROOT / 'workouts',
                        help='Folder containing Hevy CSV exports (default: workouts/)')
    parser.add_argument('--port', type=int, default=8000, help='Local port (default: 8000)')
    args = parser.parse_args()
    folder = args.folder.expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    
    class Handler(BaseHTTPRequestHandler):
        def respond(self, code, content, content_type):
            self.send_response(code)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(content)

        def do_GET(self):
            # Protect the local API against requests to unexpected hostnames.
            host = self.headers.get('Host', '').lower()
            if host not in {f'localhost:{args.port}', f'127.0.0.1:{args.port}', 'localhost', '127.0.0.1'}:
                return self.respond(403, b'Local requests only', 'text/plain; charset=utf-8')
            path = urlsplit(self.path).path
            if path in ('/', '/index.html'):
                return self.respond(200, (ROOT / 'index.html').read_bytes(), 'text/html; charset=utf-8')
            if path == '/api/hevy-folder':
                entries = []
                for item in sorted(folder.iterdir()):
                    if item.is_symlink() or not item.is_file() or item.suffix.lower() != '.csv':
                        continue
                    try:
                        stat = item.stat()
                        value = item.read_text(encoding='utf-8-sig')
                        entries.append({'name': item.name, 'size': stat.st_size,
                                        'modified': stat.st_mtime_ns // 1_000_000,
                                        'text': value})
                    except (OSError, UnicodeError):
                        continue
                payload = json.dumps({'kind': 'hevy-local-folder-v1',
                                      'folder': folder.name, 'files': entries}, ensure_ascii=False).encode('utf-8')
                return self.respond(200, payload, 'application/json; charset=utf-8')
            if path == '/favicon.ico':
                return self.respond(204, b'', 'image/x-icon')
            return self.respond(404, b'Not found', 'text/plain; charset=utf-8')
    port = int(os.environ.get("PORT", args.port))
    host = "0.0.0.0" if os.getenv("RENDER") == "true" else "127.0.0.1"
    server = ThreadingHTTPServer((host, port), Handler)
    print(f'Hevy dashboard: http://{host}:{args.port}', flush=True)
    print(f'Watching CSV folder: {folder}', flush=True)
    print('Press Ctrl+C to stop the server.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
