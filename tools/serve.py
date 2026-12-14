"""Serve Trading Compass on http://localhost:8000 and keep backups in ai-workshop/backups/trading-compass/.

Run:  python3 -I /Users/MikaellaBabili1/ai-workshop/projects/trading-compass/tools/serve.py

- Normal pages and files are served from the trading-compass folder, like before.
- POST /backup saves the app's data as a dated file plus latest.json.
- GET /backup/latest returns latest.json, so the app can restore it.
Only this computer can reach it (127.0.0.1).
"""
import datetime as dt
import functools
import http.server
import json
from pathlib import Path

APP = Path(__file__).resolve().parents[1]  # the trading-compass folder, wherever it lives
BACKUPS = APP.parents[1] / 'backups' / 'trading-compass'  # sibling 'backups' folder next to 'projects'
MAX_BYTES = 5 * 1024 * 1024  # a backup is a few hundred KB; refuse anything huge


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Always ask the browser to check for a newer version, so app updates show up on the next refresh.
        if b'Cache-Control' not in b''.join(getattr(self, '_headers_buffer', [])):
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def send_json(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split('?')[0] == '/backup/latest':
            latest = BACKUPS / 'latest.json'
            if not latest.exists():
                return self.send_json(404, {'error': 'No backup yet'})
            body = latest.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def do_POST(self):
        if self.path != '/backup':
            return self.send_json(404, {'error': 'Unknown address'})
        size = int(self.headers.get('Content-Length') or 0)
        if not 0 < size <= MAX_BYTES:
            return self.send_json(413, {'error': 'Backup is empty or too large'})
        try:
            data = json.loads(self.rfile.read(size))
        except ValueError:
            return self.send_json(400, {'error': 'Not valid data'})
        if not isinstance(data, dict) or not isinstance(data.get('apps'), list):
            return self.send_json(400, {'error': 'This does not look like Trading Compass data'})
        BACKUPS.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now().strftime('%Y-%m-%d-%H%M')
        data['backedUpAt'] = dt.datetime.now().isoformat(timespec='minutes')
        text = json.dumps(data, ensure_ascii=False, indent=1)
        (BACKUPS / f'compass-{stamp}.json').write_text(text)
        (BACKUPS / 'latest.json').write_text(text)
        self.send_json(200, {'saved': f'compass-{stamp}.json', 'at': data['backedUpAt']})


if __name__ == '__main__':
    handler = functools.partial(Handler, directory=str(APP))
    with http.server.ThreadingHTTPServer(('127.0.0.1', 8000), handler) as server:
        print('Trading Compass running at http://localhost:8000/')
        server.serve_forever()
