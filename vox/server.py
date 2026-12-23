from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qsl
import json
import sqlite3
import traceback
import webbrowser
import re

from . import __version__, service
from .media import CREDITS
from .query import export
from .store import ROOT, connect, check, dump, one


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 12

    def log_message(self, *args):
        pass  # No research queries in server logs.

    def send(self, result, mime="application/json; charset=utf-8", code=200, filename=None):
        content = result if isinstance(result, bytes) else dump(result).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "media-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        if getattr(self,"static_tag",None):
            self.send_header("ETag",self.static_tag)
            self.send_header("Cache-Control","private, no-cache")
            self.static_tag=None
        else:
            self.send_header("Cache-Control", "private, max-age=3600" if mime == "image/jpeg" else "no-store")
        self.send_header("Content-Length", str(len(content)))
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(content)

    def route(self):
        port = self.server.server_port
        host = self.headers.get("Host")
        if host not in (f"127.0.0.1:{port}", f"localhost:{port}") or self.headers.get("Origin", "http://"+host) != "http://"+host:
            return self.send({"error":"Local access only"},code=403)
        parts = urlsplit(self.path)
        path = parts.path
        args = dict(parse_qsl(parts.query, max_num_fields=40))
        home = self.server.home
        if path == "/api/identity":
            return self.send(dict(app="vox",root=ROOT.as_posix(),version=__version__))
        if path == "/api/health":
            with closing(connect(home)) as db:
                return self.send(dict(status="ok",schema=one(db,"PRAGMA user_version")))
        if path.startswith("/api/"):
            name = path[5:]
            with closing(connect(home)) as db, db:
                if self.command == "POST":
                    check(self.headers.get_content_type() == "application/json","Send JSON")
                    n = int(self.headers.get("Content-Length","0"))
                    check(0 < n <= 12_000_000, "Send up to 12 MB of JSON")
                    result = service.write(db,name,json.loads(self.rfile.read(n)),home)
                elif name == "export":
                    fmt = args.pop("format","json")
                    db.execute("BEGIN")
                    result = export(db,args,fmt)
                    return self.send(result,"application/json" if fmt in ("json","map") else "text/csv; charset=utf-8",
                                     filename=f"vox-{fmt}."+("json" if fmt in ("json","map") else "csv"))
                else:
                    db.execute("BEGIN")
                    result = service.read(db,name,args,home)
            return self.send(result)
        files = {"/bio.js":"web/bio.js","/bio.css":"web/bio.css","/instruments.js":"web/instruments.js","/words.js":"web/words.js","/industry.js":"web/industry.js","/regional.js":"web/regional.js","/regional.css":"web/regional.css","/atlas.js":"web/atlas.js","/atlas.css":"web/atlas.css","/land.js":"web/land.js","/":"web/index.html","/app.js":"web/app.js","/style.css":"web/style.css",
                 "/mark.svg":"web/mark.svg", "/template":"sample/template.json","/example":"sample/turn.json",
                 "/pulse.js":"web/pulse.js", "/pulse.css":"web/pulse.css",
                 "/observatory.js":"web/observatory.js", "/observatory.css":"web/observatory.css",
                 "/newsroom.js":"web/newsroom.js", "/newsroom.css":"web/newsroom.css",
                 "/mapping.js":"web/mapping.js", "/mapping.css":"web/mapping.css",
                 "/protocol":"docs/AGENTS.md"}
        if path in files:
            target = ROOT/files[path]
        elif re.fullmatch(r"/regional/[a-f0-9]{64}",path):
            target=home/"media"/"regional"/(path[10:]+".jpg")
        elif path.startswith("/media/") and path[7:] in CREDITS:
            target = home/"media"/(path[7:]+".jpg")
        else:
            return self.send({"error":"Not found"},code=404)
        if not target.is_file():
            return self.send({"error":"Not found"},code=404)
        mime = {".js":"application/javascript",".css":"text/css",".md":"text/plain; charset=utf-8",
                ".html":"text/html; charset=utf-8",".json":"application/json",".svg":"image/svg+xml",
                ".jpg":"image/jpeg"}.get(target.suffix)
        if path in files and target.suffix in (".js",".css",".svg"):
            self.static_tag=f'"{target.stat().st_mtime_ns}-{target.stat().st_size}"'
            if self.headers.get("If-None-Match")==self.static_tag:
                self.send_response(304)
                self.send_header("ETag",self.static_tag)
                self.end_headers()
                self.static_tag=None
                return
        self.send(target.read_bytes(),mime or "application/octet-stream")

    def do_GET(self):
        try:
            self.route()
        except (ConnectionError,TimeoutError):
            return
        except (ValueError,KeyError,TypeError,AttributeError,sqlite3.IntegrityError, IndexError) as e:
            self.send({"error":f"Missing field {e}" if isinstance(e,KeyError) else str(e)},code=400)
        except Exception:
            traceback.print_exc()
            self.send({"error":"Local operation failed. Check the server log and workspace."},code=500)

    do_POST = do_GET


def serve(home,port,open_browser=False):
    with ThreadingHTTPServer(("127.0.0.1",port), Handler) as server:
        server.home=home
        address = f"http://127.0.0.1:{server.server_port}/"
        print(address,flush=True)
        if open_browser:
            webbrowser.open(address)
        server.serve_forever()
