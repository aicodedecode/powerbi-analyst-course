"""Serve the site under /powerbi-analyst-course/ like GitHub Pages does.

    python tests/serve.py [port]      # default 8765

Unknown paths return 404 with the site's 404.html, directories serve index.html,
and a directory URL without a trailing slash redirects (as on GitHub Pages).
"""
import http.server, os, sys, posixpath, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIX = "/powerbi-analyst-course"

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def send_404(self):
        body = open(os.path.join(ROOT, "404.html"), "rb").read()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        self.route()

    def do_HEAD(self):
        self.route()

    def route(self):
        path = urllib.parse.urlsplit(self.path).path
        if path == "/" :
            self.send_response(302); self.send_header("Location", PREFIX + "/"); self.end_headers(); return
        if not (path == PREFIX or path.startswith(PREFIX + "/")):
            return self.send_404()
        rel = urllib.parse.unquote(path[len(PREFIX):]) or "/"
        if any(part.startswith(".") and part not in (".nojekyll",) for part in rel.split("/") if part):
            return self.send_404()
        fs = os.path.join(ROOT, rel.lstrip("/"))
        if os.path.isdir(fs):
            if not rel.endswith("/"):
                self.send_response(301); self.send_header("Location", path + "/"); self.end_headers(); return
            fs = os.path.join(fs, "index.html")
        if not os.path.isfile(fs):
            return self.send_404()
        self.path = "/" + os.path.relpath(fs, ROOT).replace(os.sep, "/")
        if self.command == "HEAD":
            return super().do_HEAD()
        return super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Serving {ROOT} at http://127.0.0.1:{port}{PREFIX}/", flush=True)
    srv.serve_forever()
