from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlencode, urlsplit, parse_qsl
import html
import json
import sqlite3
import traceback
import webbrowser
import re

from . import __version__, partners, service
from .media import CREDITS
from .query import export
from .store import ROOT, connect, check, dump, one


class Handler(BaseHTTPRequestHandler):
    def handle(self):
        # A map cancels requests for tiles that left the view. A closed connection is not an error.
        try:
            super().handle()
        except ConnectionError:
            pass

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

    def asset(self, path):
        """One file of the shared geographic library, with byte ranges so a map reads only the tiles it shows."""
        from .geo import LIB
        dataset, name = path[len("/geo/"):].split("/")
        target = LIB.path(dataset, name)
        if not target:
            return self.send({"error":"This dataset is not on this computer"},code=404)
        info = target.stat()
        size, tag = info.st_size, f'"{info.st_mtime_ns:x}-{info.st_size:x}"'
        if self.headers.get("If-None-Match") == tag and not self.headers.get("Range"):
            self.send_response(304)
            self.send_header("ETag",tag)
            self.end_headers()
            return
        spec = re.fullmatch(r"bytes=(\d*)-(\d*)",self.headers.get("Range","").strip())
        start, end = 0, size-1
        # A range made against an older file is answered with the whole current one, as HTTP requires.
        partial = bool(spec and (spec[1] or spec[2]) and self.headers.get("If-Range",tag) == tag)
        if partial:
            start, end = (int(spec[1]), min(int(spec[2] or size-1),size-1)) if spec[1] else (max(0,size-int(spec[2])),size-1)
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range",f"bytes */{size}")
                self.send_header("Content-Length","0")
                self.end_headers()
                return
        self.send_response(206 if partial else 200)
        self.send_header("Content-Type",{".geojson":"application/geo+json",".json":"application/json"}.get(target.suffix,"application/octet-stream"))
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Accept-Ranges","bytes")
        self.send_header("ETag",tag)
        self.send_header("Cache-Control","private, max-age=0, must-revalidate")
        if partial:
            self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length",str(end-start+1))
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(target,"rb") as f:
            f.seek(start)
            left = end-start+1
            while left:
                block = f.read(min(left,1<<18))
                if not block:
                    break
                self.wfile.write(block)
                left -= len(block)

    def leave(self, app, to):
        """Open a reference in the application that owns it, at the address where that application runs now."""
        check(app in partners.APPS, "Unknown application")
        check(len(to) <= 4000 and "\n" not in to and "\r" not in to, "This reference is too long")
        try:
            address = partners.LIVE.address(app,to)
        except partners.Absent:
            title = partners.APPS[app]["title"]
            page = (f"<!doctype html><html lang=en><meta charset=utf-8><title>{title} is not running</title><link rel=stylesheet href=/style.css>"
                    f"<body style='padding:12vh 24px'><main style='max-width:34rem;margin:auto'><h1>{title} is not running</h1>"
                    f"<p>This reference is kept in {title}. Open {title} from Omni, then try again.</p>"
                    f"<p><a href='?{html.escape(urlencode(dict(to=to)),quote=True)}'>Try again</a></p><p><a href=/>Back to Vox</a></p></main></body></html>")
            return self.send(page.encode(),"text/html; charset=utf-8",503)
        self.send_response(302)
        self.send_header("Location",address)
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length","0")
        self.end_headers()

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
        if re.fullmatch(r"/geo/[a-z0-9-]+/[A-Za-z0-9._-]+",path):
            return self.asset(path)
        if path.startswith("/open/"):
            return self.leave(path[6:],args.get("to",""))
        if self.command == "GET" and path[5:] in partners.READS and path.startswith("/api/"):
            # Another application may take seconds to answer. No database is held open meanwhile.
            return self.send(partners.read(path[5:],args))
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
        files = {"/lang.js":"web/lang.js","/lang.css":"web/lang.css","/journey.js":"web/journey.js","/journey.css":"web/journey.css","/economy.js":"web/economy.js","/economy.css":"web/economy.css","/histatlas.js":"web/histatlas.js","/histatlas.css":"web/histatlas.css","/inst.js":"web/inst.js","/inst.css":"web/inst.css","/carto.js":"web/carto.js","/carto.css":"web/carto.css","/mapkit.js":"web/mapkit.js","/vendor/maplibre-gl.mjs":"web/vendor/maplibre-gl.mjs","/vendor/maplibre-gl-worker.mjs":"web/vendor/maplibre-gl-worker.mjs","/vendor/maplibre-gl.css":"web/vendor/maplibre-gl.css","/vendor/pmtiles.js":"web/vendor/pmtiles.js",
                 "/bio.js":"web/bio.js","/bio.css":"web/bio.css","/instruments.js":"web/instruments.js","/words.js":"web/words.js","/industry.js":"web/industry.js","/regional.js":"web/regional.js","/regional.css":"web/regional.css","/atlas.js":"web/atlas.js","/atlas.css":"web/atlas.css","/land.js":"web/land.js","/":"web/index.html","/app.js":"web/app.js","/style.css":"web/style.css",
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
        elif re.fullmatch(r"/plate/[\w.-]{2,80}",path):
            # A credited plate, or its small version when the name ends in .t
            target=home/"media"/"plates"/(path[7:]+".jpg")
        elif path.startswith("/media/") and path[7:] in CREDITS:
            target = home/"media"/(path[7:]+".jpg")
        else:
            return self.send({"error":"Not found"},code=404)
        if not target.is_file():
            return self.send({"error":"Not found"},code=404)
        mime = {".js":"application/javascript",".mjs":"application/javascript",".css":"text/css",".md":"text/plain; charset=utf-8",
                ".html":"text/html; charset=utf-8",".json":"application/json",".svg":"image/svg+xml",
                ".jpg":"image/jpeg"}.get(target.suffix)
        if path in files and target.suffix in (".js",".mjs",".css",".svg"):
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
    # A page opens many small files at once. The default queue of five refuses some of them when two pages open together.
    class Server(ThreadingHTTPServer):
        request_queue_size = 64
    with Server(("127.0.0.1",port), Handler) as server:
        server.home=home
        address = f"http://127.0.0.1:{server.server_port}/"
        print(address,flush=True)
        if open_browser:
            webbrowser.open(address)
        server.serve_forever()
