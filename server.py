#!/usr/bin/env python3
# server.py — HTTP handler that routes GET requests to the correct response logic

import json
import os
import threading
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse

import simulator

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        pass

    def do_GET(self):
        # Dispatches GET requests to sub-handlers; /stop and /clear mutate shared simulator state.
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._serve_html()
        elif path == "/start":
            self._start_capture()
        elif path == "/stop":
            simulator.logging_active = False
            self._respond(200, "text/plain", b"stopped")
        elif path == "/clear":
            with simulator.log_lock:
                simulator.packet_log.clear()
                simulator.controller_events.clear()
            self._respond(200, "text/plain", b"cleared")
        elif path == "/data":
            self._send_data()
        else:
            self._respond(404, "text/plain", b"Not found")

    def _serve_html(self):
        # Reads and sends index.html from the static/ directory.
        html_path = os.path.join(STATIC_DIR, "index.html")
        with open(html_path, "rb") as f:
            body = f.read()
        self._respond(200, "text/html", body)

    def _start_capture(self):
        # Spawns a daemon capture thread only if one isn't already running.
        if not simulator.logging_active:
            simulator.logging_active = True
            threading.Thread(target=simulator.capture_loop, daemon=True).start()
        self._respond(200, "text/plain", b"started")

    def _send_data(self):
        # Snapshots both shared logs under the lock and returns them as JSON.
        with simulator.log_lock:
            payload = json.dumps({
                "packets": list(simulator.packet_log),
                "events":  list(simulator.controller_events)
            }).encode()
        self._respond(200, "application/json", payload)

    def _respond(self, code, ct, body):
        # Writes status line, Content-Type/Length headers, and body in one call.
        self.send_response(code)
        self.send_header("Content-Type", ct)
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)
