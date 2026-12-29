"""Local HTTP lab. Toggle maintenance at startup to reproduce a readiness failure."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/live":
            code, status = 200, "alive"
        elif path == "/ready":
            code, status = (503, "maintenance") if self.server.maintenance else (200, "ready")
        else:
            code, status = 404, "unknown route"
        body = json.dumps({"status": status}).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def create_server(host="127.0.0.1", port=8000, maintenance=False):
    server = ThreadingHTTPServer((host, port), Handler)
    server.maintenance = maintenance
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--maintenance", action="store_true")
    args = parser.parse_args()
    with create_server(args.host, args.port, args.maintenance) as httpd:
        print(f"Listening on {args.host}:{httpd.server_port} | maintenance={args.maintenance}", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
