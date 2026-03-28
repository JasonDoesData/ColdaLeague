#!/usr/bin/env python3
"""
COLDA Local Server
------------------
Serves the COLDA darts league HTML pages and handles match data storage.

Usage:
    python3 server.py

Then open http://localhost:8000 in your browser.
Press Ctrl+C to stop.

Data is stored in data.json in the same folder as this script.
"""

import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

# ── Config ────────────────────────────────────────────────────────────────────
PORT      = 8000
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE  = os.path.join(SCRIPT_DIR, 'data.json')

CONTENT_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.css':  'text/css; charset=utf-8',
    '.js':   'application/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png':  'image/png',
    '.jpg':  'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.ico':  'image/x-icon',
    '.svg':  'image/svg+xml',
}

# ── Data helpers ──────────────────────────────────────────────────────────────

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'matches': []}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ── Request handler ───────────────────────────────────────────────────────────

class COLDAHandler(BaseHTTPRequestHandler):

    # ── CORS & common headers ──────────────────────────────────

    def _cors_headers(self):
        self.send_header('Access-Control-Allow-Origin',  '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def _json_response(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)

    # ── OPTIONS (preflight) ────────────────────────────────────

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    # ── GET ────────────────────────────────────────────────────

    def do_GET(self):
        parsed = urlparse(self.path)
        path   = parsed.path

        # Default route → league tables
        if path in ('', '/'):
            path = '/league_tables.html'

        # ── /data.json — return all match data ────────────────
        if path == '/data.json':
            data = load_data()
            self._json_response(200, data)
            return

        # ── Static file serving ───────────────────────────────
        file_path = os.path.join(SCRIPT_DIR, path.lstrip('/'))

        # Prevent directory traversal
        real_file = os.path.realpath(file_path)
        real_dir  = os.path.realpath(SCRIPT_DIR)
        if not real_file.startswith(real_dir):
            self.send_error(403, 'Forbidden')
            return

        if not os.path.isfile(real_file):
            self.send_error(404, f'Not found: {path}')
            return

        ext          = os.path.splitext(real_file)[1].lower()
        content_type = CONTENT_TYPES.get(ext, 'application/octet-stream')

        with open(real_file, 'rb') as f:
            body = f.read()

        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)

    # ── POST ───────────────────────────────────────────────────

    def do_POST(self):
        parsed = urlparse(self.path)
        path   = parsed.path

        if path != '/submit':
            self.send_error(404, 'Not found')
            return

        try:
            length = int(self.headers.get('Content-Length', 0))
            raw    = self.rfile.read(length)
            match  = json.loads(raw)

            data = load_data()
            data['matches'].append(match)
            save_data(data)

            self._json_response(200, {'status': 'ok'})

        except json.JSONDecodeError as e:
            self._json_response(400, {'status': 'error', 'message': f'Invalid JSON: {e}'})
        except Exception as e:
            self._json_response(500, {'status': 'error', 'message': str(e)})

    # ── Logging ────────────────────────────────────────────────

    def log_message(self, fmt, *args):
        method = self.command if hasattr(self, 'command') else '?'
        print(f'  {self.address_string()} [{method}] {fmt % args}')


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    server = HTTPServer(('localhost', PORT), COLDAHandler)
    print()
    print('🎯  COLDA Local Server')
    print(f'    Running at → http://localhost:{PORT}')
    print(f'    Data file  → {DATA_FILE}')
    print()
    print('    Open http://localhost:8000 in your browser to get started.')
    print('    Press Ctrl+C to stop the server.')
    print()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n\n    Server stopped. See you at the oche! 🎯\n')
        sys.exit(0)
