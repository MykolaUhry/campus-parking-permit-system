import argparse
import json
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from src.db import connect, init_db
from src.permits import PermitError, get_options, get_permit, request_permit


def dispatch(db, method, path, payload=None):
    """Shared routing logic used by the HTTP server and tests."""
    url = urlsplit(path)
    try:
        if method == "GET" and url.path == "/options":
            try:
                driver_id = int(parse_qs(url.query).get("driver_id", [""])[0])
            except ValueError:
                raise PermitError(400, "driver_id is required")
            return 200, get_options(db, driver_id)
        if method == "POST" and url.path == "/permits":
            return 201, request_permit(db, payload)
        if method == "GET" and url.path.startswith("/permits/"):
            try:
                permit_id = int(url.path.removeprefix("/permits/"))
            except ValueError:
                raise PermitError(400, "Invalid permit ID")
            return 200, get_permit(db, permit_id)
        raise PermitError(404, "Route not found")
    except PermitError as error:
        return error.status, error.data


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        with closing(connect(self.server.db_path)) as db:
            self.reply(*dispatch(db, "GET", self.path))

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 10000:
                raise ValueError("Invalid size")
            payload = json.loads(self.rfile.read(size))
        except (ValueError, UnicodeError):
            self.reply(400, {"error": "Invalid JSON request"})
            return
        with closing(connect(self.server.db_path)) as db:
            self.reply(*dispatch(db, "POST", self.path, payload))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="parking.db")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with closing(connect(args.db)) as db:
        init_db(db)
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.db_path = args.db
        print(f"Campus Parking Permit API: http://127.0.0.1:{args.port}")
        print("Press Ctrl+C to stop")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
