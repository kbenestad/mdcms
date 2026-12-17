#!/usr/bin/env python3
"""Minimal receiver for MD-CMS page-view logging (`log-url:` in config.yml).

Appends each POSTed JSON record as one row to a CSV file. Standard library only.

    python3 log_receiver.py --port 8090 --file pageviews.csv

Then set `log-url: "https://your-host/mdcms-log"` in config.yml and put this
behind your web server's HTTPS proxy. It stores no IP address.
"""
import argparse
import csv
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

FIELDS = ["time", "site", "page", "folder", "section", "category", "session"]
MAX_BODY = 4096


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 < length <= MAX_BODY:
            return self.reply(413)
        try:
            rec = json.loads(self.rfile.read(length))
        except ValueError:
            return self.reply(400)
        if not isinstance(rec, dict) or not rec.get("page"):
            return self.reply(400)
        row = [str(rec.get(k, ""))[:500] for k in FIELDS]
        new = not os.path.exists(self.server.csv_path)
        with open(self.server.csv_path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(FIELDS)
            w.writerow(row)
        self.reply(204)

    def reply(self, code):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def log_message(self, *args):
        pass  # no access log: it would record IP addresses


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8090)
    p.add_argument("--file", default="pageviews.csv")
    a = p.parse_args()
    server = HTTPServer((a.host, a.port), Handler)
    server.csv_path = a.file
    print(f"Logging page views to {a.file} on http://{a.host}:{a.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
