"""Read-only conversation with the applications that hold the numbers and the texts.

Econoland keeps the economic series and works out every comparison. Scriptorium keeps the texts. Vox stores references
to them, never their contents. Omni writes down which applications run and where (omni.studio-snapshot/1), so no port is
written here. An application counts as present only after it has said who it is.

Nothing here can change anything in another application: every operation is on a short list of reading operations.
"""
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlsplit
import hashlib
import http.client
import json
import os
import re
import threading
import time

from .store import check

APPS = dict(
    econoland=dict(title="Econoland", identity="/api/v1/server", says=("econoland",), front="/composer/", holds="economic series"),
    scriptorium=dict(title="Scriptorium", identity="/api/identity", says=("scriptorium",), front="/", holds="texts"))
# Reading operations only. Anything else is refused before a request is made.
ECON = ("history_catalog", "history_answer", "history_point", "history_country")
TEXTS = ("passage", "read", "search", "page", "companions", "ideas", "idea", "genealogies", "lineage", "catalogue")
NATURE = ("official figure", "estimate", "reconstruction", "model", "computed", "projection")
KEY = re.compile(r"[A-Za-z0-9_-]{1,60}:[\w.\-]{1,120}")
FRESH, KEEP = 900, 240


class Absent(ValueError):
    """The application is not running, or is one that cannot answer this."""
    busy = False


class Busy(Absent):
    """It is running and did not answer in time. Saying that it is not running would be untrue."""
    busy = True


def _get(port, path, body=None, headers=None, wait=8, limit=12_000_000):
    c = http.client.HTTPConnection("127.0.0.1", int(port), timeout=wait)
    try:
        c.request("GET" if body is None else "POST", path, None if body is None else json.dumps(body).encode(),
                  {"Content-Type": "application/json", **(headers or {})})
        r = c.getresponse()
        data = r.read(limit + 1)
        if len(data) > limit:
            raise ValueError("The answer is too large")
        try:
            out = json.loads(data)
        except ValueError:
            raise ValueError("The answer could not be read") from None
        if r.status >= 400:
            raise ValueError(str(out.get("error") or f"Status {r.status}")[:300] if isinstance(out, dict) else f"Status {r.status}")
        return out
    finally:
        c.close()


def snapshot():
    """Omni's list of running applications: the folder Omni named when it started Vox, else the newest on this computer."""
    named = os.environ.get("OMNI_STUDIO_SNAPSHOT")
    folders = [Path(named)] if named else []
    base = os.environ.get("LOCALAPPDATA")
    if not folders and base:
        found = []
        for f in Path(base).glob("Omni*/state/studio/index.json"):
            try:
                found.append((f.stat().st_mtime, f.parent))
            except OSError:
                continue
        folders = [p for _, p in sorted(found, reverse=True)]
    for folder in folders:
        try:
            doc = json.loads((folder / "runtimes.json").read_text("utf-8-sig"))
            if doc.get("schema") == "omni.studio-section/1" and isinstance(doc.get("data"), list):
                return doc["data"]
        except (OSError, ValueError, AttributeError):
            continue
    return []


class Partners:
    def __init__(self):
        self.lock, self.held, self.seen, self.flight = threading.Lock(), OrderedDict(), {}, {}
        self.door = {a: threading.Lock() for a in APPS}

    # ------------------------------------------------------------ who is there
    def ports(self, app):
        named = os.environ.get("VOX_" + app.upper())     # An address given by hand, used by the tests.
        if named is not None:
            return [urlsplit(named).port] if named else []
        rows = [r for r in snapshot() if isinstance(r, dict) and r.get("app") == app and r.get("state") == "ready" and r.get("port")]
        return [r["port"] for r in sorted(rows, key=lambda r: str(r.get("ready_at") or ""), reverse=True)]

    def find(self, app, fresh=6):
        check(app in APPS, "Unknown application")
        with self.door[app]:                             # Twenty widgets that open together ask once.
            at, held = self.seen.get(app, (0, None))
            if time.time() - at < fresh:
                return held
            out = self._look(app, held)
            self.seen[app] = (time.time(), out)
            return out

    def _look(self, app, held):
        a, slow = APPS[app], None
        for port in self.ports(app):
            try:
                who = _get(port, a["identity"], wait=3)
                if isinstance(who, dict) and who.get("app") in a["says"]:
                    return dict(port=port, version=str(who.get("version") or ""))
            except TimeoutError:
                # Omni lists it and it holds its port. If it said who it is before, that still stands.
                slow = slow or (held if held and held["port"] == port and not held.get("slow") else dict(port=port, version="", slow=True))
            except (OSError, ValueError, http.client.HTTPException):
                continue
        return slow

    def state(self):
        with ThreadPoolExecutor(2) as pool:
            found = dict(zip(APPS, pool.map(self.find, APPS)))
        return {k: dict(title=a["title"], holds=a["holds"], running=bool(found[k]), version=(found[k] or {}).get("version", "")) for k, a in APPS.items()}

    def need(self, app):
        f = self.find(app)
        if not f:
            raise Absent(APPS[app]["title"] + " is not running")
        if f.get("slow"):
            self.seen.pop(app, None)
            raise Busy(APPS[app]["title"] + " is running but did not answer in time")
        return f

    def address(self, app, to=""):
        """Where a reference opens now. The part after # is the application's own address for the place."""
        f = self.find(app) or self.need(app)             # A slow application may still open its own page.
        return f"http://127.0.0.1:{f['port']}{APPS[app]['front']}" + ("#" + quote(to, safe=":/=&.,-_~%") if to else "")

    # ------------------------------------------------------------ asking
    def _ask(self, app, op, given):
        f = self.need(app)
        try:
            if app == "econoland":
                check(op in ECON, "Vox only reads from Econoland")
                token = f.get("token")
                if not token:
                    token = f["token"] = _get(f["port"], "/api/v1/canvas")["token"]
                return _get(f["port"], "/api/v1/canvas/" + op, given, {"X-Econoland-Token": token}, wait=45)
            check(op in TEXTS, "Vox only reads from Scriptorium")
            return _get(f["port"], "/api/tool", dict(tool=op, input=given), wait=30)["result"]
        except (OSError, http.client.HTTPException) as e:
            self.seen.pop(app, None)
            if isinstance(e, TimeoutError):
                raise Busy(APPS[app]["title"] + " is running but did not answer in time") from None
            raise Absent(APPS[app]["title"] + " stopped answering") from None

    def ask(self, app, op, given, keep=True):
        """An answer, remembered in memory for a quarter of an hour. When the application is gone, the last answer is
        returned with the time it was read, so an open Study stays readable. Nothing is written to disk."""
        key = (app, op, json.dumps(given, sort_keys=True))
        with self.lock:
            hit = self.held.get(key)
            if hit:
                self.held.move_to_end(key)
            gate = self.flight.setdefault(key, threading.Lock())
        if hit and time.time() - hit[0] < FRESH and self.find(app):
            return hit[1], None
        with gate:                                       # Two widgets asking the same thing ask once.
            with self.lock:
                again = self.held.get(key)
            if again and again is not hit and time.time() - again[0] < FRESH:
                return again[1], None
            try:
                out = self._ask(app, op, given)
            except Absent:
                if hit:
                    return hit[1], hit[0]
                raise
            finally:
                with self.lock:
                    self.flight.pop(key, None)
        if keep:
            with self.lock:
                self.held[key] = (time.time(), out)
                while len(self.held) > KEEP:
                    self.held.popitem(last=False)
        return out, None


LIVE = Partners()


# ---------------------------------------------------------------- numbers

def recipe(value):
    """One question for Econoland's history engine, in that engine's own terms (econoland.history/1)."""
    r = json.loads(value) if isinstance(value, str) else value
    check(isinstance(r, dict) and set(r) <= {"items", "display", "params"}, "A recipe names items, a display and parameters")
    check(isinstance(r.get("items"), list) and 1 <= len(r["items"]) <= 6 and all(isinstance(i, str) and re.fullmatch(r"[a-z0-9_.]{2,60}", i) for i in r["items"]), "Name one to six indicators")
    check(r.get("display") == "histline", "Vox draws lines over time. Open the other displays in Econoland")
    check(isinstance(r.get("params"), dict) and len(json.dumps(r)) <= 3000, "Give the parameters")
    return r


def figure(a):
    """An answer as one of Vox's own figures. The values, their nature and the warnings are Econoland's."""
    many = len(a["items"]) > 1
    names = {i["id"]: i for i in a["items"]}
    offset = a.get("align", {}).get("by") not in (None, "calendar")
    series = []
    for l in a.get("lines") or []:
        i = names[l["item"]]
        kinds = l.get("n") or []
        pts = [dict(t=str(x), v=y, basis=NATURE[kinds[k]] if k < len(kinds) and isinstance(kinds[k], int) and kinds[k] < len(NATURE) else "")
               for k, (x, y) in enumerate(zip(l["x"], l["y"])) if y is not None]
        if pts:
            series.append(dict(label=l["name"] + (" · " + (i.get("short") or i["label"]) if many else ""), ent=l["ent"], item=l["item"], zero=l.get("zero"), points=pts))
    return dict(title=" and ".join(i["label"] for i in a["items"]), unit=a.get("unit") or ", ".join(a.get("units") or []), series=series, scale="log" if a.get("log") else "", axis="offset" if offset else "")


def numbers(given):
    r = recipe(given)
    (out, stale) = LIVE.ask("econoland", "history_answer", dict(asks=[r]))
    a = out["answers"][0]
    check(not a.get("error"), a.get("error"))
    check(a.get("lines"), "Econoland answered, but there is nothing Vox can draw")
    items = [{k: i.get(k) for k in ("id", "label", "unit", "note", "basis", "source", "geo", "first", "last")} for i in a["items"]]
    return dict(figure=figure(a), items=items, align=a.get("align"), excluded=a.get("excluded") or [], warnings=a.get("warnings") or [], notes=a.get("notes") or [],
                claim=a.get("claim"), library=a.get("library"), stale=stale, digest=digest([[s["ent"], s["item"], [[p["t"], p["v"]] for p in s["points"]]] for s in figure(a)["series"]]))


def point(a):
    (out, stale) = LIVE.ask("econoland", "history_point", dict(item=a["item"], ent=a["ent"], year=int(a["year"])))
    return dict({k: out.get(k) for k in ("item", "country", "year", "value", "nature", "means", "rule", "near", "others", "source", "then", "points")}, stale=stale)


def holdings():
    """What can be asked for: indicators and countries, without their values."""
    c, stale = LIVE.ask("econoland", "history_catalog", {})
    check(c.get("available"), "Econoland is running, but its history library is not on this computer")
    return dict(indicators=[{k: i[k] for k in ("id", "label", "unit", "group", "first", "last", "entities")} for i in c["indicators"]],
                entities=[{k: e[k] for k in ("id", "name", "past", "first", "last")} for e in c["entities"]], stale=stale)


# ---------------------------------------------------------------- texts

def digest(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False).encode()).hexdigest()[:16]


def _text(key):
    check(KEY.fullmatch(key or ""), "Name one passage, for example politicsen:Politics.1.1258b")
    out, stale = LIVE.ask("scriptorium", "passage", dict(key=key, limit=1))
    items = out.get("items") if isinstance(out, dict) else out
    check(items, "This passage is not in the library")
    p = items[0]
    return dict(key=key, body=p["body"], ref=p.get("ref", ""), label=p.get("label", ""), work=p.get("work", ""), edition=p.get("edition", ""), digest=digest(p["body"]), stale=stale)


def passage(a):
    """One passage, with a second edition beside it when one is named. Read when it is shown."""
    out = _text(a["key"])
    if a.get("beside"):
        try:
            out["beside"] = _text(a["beside"])
        except ValueError as e:
            if isinstance(e, Absent):
                raise
            out["beside"] = dict(key=a["beside"], error=str(e))
    works = catalogue()
    out["about"] = works.get(out["work"], {})
    if out.get("beside", {}).get("work"):
        out["beside"]["about"] = works.get(out["beside"]["work"], {})
    return out


def catalogue():
    try:
        c, _ = LIVE.ask("scriptorium", "catalogue", {})
        if not isinstance(c, dict) or "works" not in c:
            return {}
        return {w["id"]: {k: w.get(k) for k in ("title", "author", "period", "original")} for w in c["works"]}
    except ValueError:
        return {}


def search(a):
    q = (a.get("q") or "").strip()
    check(2 <= len(q) <= 120, "Give a word or a phrase")
    given = dict(q=q, limit=min(30, max(1, int(a.get("limit") or 12))))
    for k in ("work", "language"):
        if a.get(k):
            given[k] = str(a[k])[:60]
    out, stale = LIVE.ask("scriptorium", "search", given)
    items = out if isinstance(out, list) else out.get("items") or []
    return dict(items=[{k: x.get(k) for k in ("key", "title", "work", "edition", "label", "unit", "body")} for x in items], stale=stale)


def ideas():
    """Scriptorium's journeys of ideas. Releases before 8 have none, which is an answer and not a fault."""
    f = LIVE.need("scriptorium")
    if not f["version"] or int(re.match(r"\d*", f["version"])[0] or 0) < 8:
        return dict(items=[], version=f["version"], note="The running Scriptorium is release " + (f["version"] or "unknown") + ". Journeys of ideas begin with release 8.")
    out, stale = LIVE.ask("scriptorium", "ideas", {})
    return dict(items=[{k: x.get(k) for k in ("id", "title", "question", "lead")} for x in out["items"]], version=f["version"], stale=stale)


READS = {"partners": "", "partner-numbers": "recipe", "partner-point": "item, ent, year", "partner-holdings": "", "partner-passage": "key, beside?", "partner-search": "q, work?, language?, limit?", "partner-ideas": ""}


def read(name, a):
    try:
        if name == "partners":
            return LIVE.state()
        if name == "partner-numbers":
            return numbers(a["recipe"])
        if name == "partner-point":
            return point(a)
        if name == "partner-holdings":
            return holdings()
        if name == "partner-passage":
            return passage(a)
        if name == "partner-search":
            return search(a)
        if name == "partner-ideas":
            return ideas()
    except Absent as e:
        # Not an error of Vox: the page says what is missing and offers to try again.
        return dict(absent=str(e), busy=e.busy, app="econoland" if name in ("partner-numbers", "partner-point", "partner-holdings") else "scriptorium")
    raise ValueError("Unknown operation")
