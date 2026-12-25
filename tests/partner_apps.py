"""Two invented applications that answer as Econoland and Scriptorium do. Run it to print their addresses:  python -m tests.partner_apps"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import json
import sys
import time

ITEM = dict(id="income", label="Income per person", short="Income", unit="dollars of 1900", note="Invented.", basis="reconstruction", source="Example Database", geo="modern", first=1200, last=1500, group="Income", entities=2)
TEXT = {"canonen:Canon.1.2": "Nobody shall lend for gain.", "canonla:Canon.1.2": "Nemo pecuniam lucri causa det.", "replyen:Reply.4": "The canon says that nobody shall lend for gain. It does not say why."}


def answer(op, given):
    if op == "history_catalog":
        return dict(available=True, indicators=[ITEM], entities=[dict(id="ALV", name="Alvia", past=False, first=1200, last=1500), dict(id="BOR", name="Borea", past=False, first=1200, last=1400)])
    if op == "history_answer":
        p = given["asks"][0]["params"]
        lines = [dict(ent=k, name=dict(ALV="Alvia", BOR="Borea")[k], item="income", x=[1200, 1300, 1400], y=[500, 650 if k == "ALV" else 540, 800 if k == "ALV" else 510], n=[2, 2, 1]) for k in p["ents"] if k in ("ALV", "BOR")]
        return dict(answers=[dict(items=[ITEM], unit=ITEM["unit"], lines=lines, align=dict(by="calendar"), warnings=["Borders of today."], notes=[], excluded=[dict(ent=k, why="no record") for k in p["ents"] if k not in ("ALV", "BOR")])
                              if lines else dict(error="Not in the library: " + ", ".join(p["ents"]))])
    if op == "history_point":
        return dict(item=ITEM, country=dict(id=given["ent"], name="Alvia"), year=given["year"], value=650, nature="reconstruction", means="Rebuilt from partial evidence", rule="", near=[], others=[],
                    source=dict(title="Example Database", edition="2nd", publisher="Example Press", page="https://example.org/data", limits="Few parishes.", licence=dict(name="CC BY 4.0")))
    raise ValueError("Unknown " + op)


class App(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def say(self, body, status=200, kind="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self):
        s = self.server
        s.asked.append(self.path)
        if s.slow:
            time.sleep(s.slow)
        given = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path in ("/api/v1/server", "/api/identity"):
            return self.say(dict(app=s.name, version=s.version))
        if self.path == "/api/v1/canvas":
            return self.say(dict(token="secret"))
        if self.path.startswith("/api/v1/canvas/"):
            if self.headers.get("X-Econoland-Token") != "secret":
                return self.say(dict(error="No token"), 403)
            try:
                return self.say(answer(self.path[15:], given))
            except ValueError as e:
                return self.say(dict(error=str(e)), 400)
        if self.path == "/api/tool":
            op, a = given["tool"], given["input"]
            if op == "passage":
                return self.say(dict(result=dict(items=[dict(key=a["key"], body=TEXT[a["key"]], ref=a["key"].split(":")[1], label="2", work=a["key"].split(":")[1].split(".")[0], edition=a["key"].split(":")[0])] if a["key"] in TEXT else [])))
            if op == "catalogue":
                return self.say(dict(result=dict(works=[dict(id="Canon", title="The Canon", author="A council", period="1190", original="Latin")])))
            if op == "search":
                return self.say(dict(result=[dict(key=k, title=k.split(":")[1], work="Canon", edition=k.split(":")[0], label="1", unit="", body=v) for k, v in TEXT.items() if a["q"].lower() in v.lower()]))
            return self.say(dict(error="Unknown tool"), 400)
        return self.say(f"<!doctype html><title>{s.name}</title><h1>{s.name}</h1>", kind="text/html")

    do_GET = do_POST = handle_any


class Quiet(ThreadingHTTPServer):
    def handle_error(self, *_):          # A caller that gave up waiting is part of the test.
        pass


def start(name, version, port=0):
    s = Quiet(("127.0.0.1", port), App)
    s.name, s.version, s.slow, s.asked = name, version, 0, []
    s.url = f"http://127.0.0.1:{s.server_port}"
    Thread(target=s.serve_forever, daemon=True).start()
    return s


if __name__ == "__main__":
    print(json.dumps([start("econoland", "0.3.0").url, start("scriptorium", "9.0").url]), flush=True)
    sys.stdin.read()
