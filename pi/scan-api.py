#!/usr/bin/env python3
"""Tiny helper so the lights page can run WLED discovery on demand.

GET or POST http://<pi>:8091/scan runs ~/wled-pi/discover-wled.py and returns
/var/www/sites/lights/controllers.json. One scan at a time; a scan that finished
less than 10 seconds ago is reused. Started by Jacob's crontab (@reboot and a
*/5 watchdog). No sudo needed.
"""
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8091
HERE = os.path.dirname(os.path.abspath(__file__))
DISCOVER = os.path.join(HERE, "discover-wled.py")
OUT = "/var/www/sites/lights/controllers.json"
REUSE_SECONDS = 10

lock = threading.Lock()
last_done = 0.0


def run_scan():
    global last_done
    with lock:
        if time.time() - last_done >= REUSE_SECONDS:
            try:
                subprocess.run([sys.executable, DISCOVER], timeout=60,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
            last_done = time.time()
        try:
            with open(OUT, "rb") as f:
                return f.read()
        except OSError:
            return json.dumps({"updatedAt": 0, "controllers": []}).encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Cache-Control", "no-store")

    def reply(self, code, body):
        self.send_response(code)
        self.cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def handle_scan(self):
        if self.path.split("?")[0].rstrip("/") != "/scan":
            return self.reply(404, b'{"error":"not found"}')
        self.reply(200, run_scan())

    do_GET = handle_scan
    do_POST = handle_scan


if __name__ == "__main__":
    # One scan at startup so controllers.json exists and is current after a reboot.
    threading.Thread(target=run_scan, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
