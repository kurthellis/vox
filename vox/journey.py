"""Historical journeys: dated places, routes, events and credited plates, joined to the other instruments.

A journey never copies a person, a figure, an expression or an essay. It names them, and the import refuses a
name that leads nowhere. Every place, route and event cites its evidence. A population figure says whether it
is a census, a register, a modern estimate or a contemporary claim, and who made it.
"""
import hashlib
import json
import re
import shutil
from collections import Counter
from pathlib import Path

from .store import check, dump, now, one, rows

SCHEMA = "vox.journey/1"
READS = {
    "journeys": "Every journey with its question and what it holds",
    "journey": "One journey: periods, places, routes, events, passages and the names of what it links to",
    "plate": "One credited image record",
    "plates": "The plates of one journey",
}
WRITES = {"journey-import": "Preview or apply a vox.journey/1 package"}
VIEWS = ("map", "timeline", "gallery", "plate", "places", "passages")
NATURES = ("contemporary work", "later representation", "modern photograph", "historical map", "modern reconstruction", "document", "artefact")
BASES = ("census", "register", "measured", "estimate", "claim")
ROUTES = ("sea", "river", "canal", "road", "caravan", "rail", "lake", "aqueduct")
CERTAINTY = ("documented stages", "surveyed", "schematic")
EVENTS = ("politics", "trade", "technology", "disaster", "ideas", "war", "building", "labour")
LICENCE = re.compile(r"(?i)^(public domain|pd\b|cc0|cc by(-sa)?( \d\.\d)?( [a-z]{2,6})?|no known (copyright )?restrictions|open access)")
KEY = re.compile(r"[\w.-]{2,80}")
YEAR = re.compile(r"-?\d{1,4}(-\d\d(-\d\d)?)?")
LIMIT = 6_000_000


def year(t):
    """The year of a date written as -150, 742, 1453 or 1453-05-29."""
    m = re.match(r"(-?\d{1,4})", str(t))
    check(m, "Dates are years, such as -150, 742 or 1453-05-29")
    return int(m[1])


def folder(home):
    return Path(home) / "media" / "plates"


def _text(d, key, limit, required=True):
    v = d.get(key) or ""
    check(isinstance(v, str) and len(v) <= limit and (v.strip() or not required), f"Supply {key} (up to {limit:,} characters)")
    return v.strip()


def _refs(d, cites, what):
    refs = d.get("evidence") or []
    check(isinstance(refs, list) and refs, f"Cite the evidence for {what}")
    for r in refs:
        check((r if isinstance(r, str) else r.get("ref")) in cites, f"Unresolved evidence {r} in {what}")
    return refs


def _span(d, what):
    a, b = d.get("from"), d.get("to")
    check(a is None or isinstance(a, int), f"{what}: 'from' is a year")
    check(b is None or isinstance(b, int), f"{what}: 'to' is a year")
    check(a is None or b is None or a <= b, f"{what}: it ends before it begins")


def _figure(p, what):
    check(isinstance(p, dict) and YEAR.fullmatch(str(p.get("t", ""))), f"{what}: date each figure")
    check(isinstance(p.get("v"), (int, float)) and p["v"] >= 0, f"{what}: give a number")
    check(p.get("basis") in BASES, f"{what}: say whether a figure is a census, a register, measured, an estimate or a claim")
    check(p["basis"] in ("census", "measured") or (p.get("by") or "").strip(), f"{what}: name who made the {p['basis']}")
    lo, hi = p.get("lo"), p.get("hi")
    check((lo is None) == (hi is None) and (lo is None or lo <= p["v"] <= hi), f"{what}: a range holds its figure")


def _passage(q, cites, what):
    """A passage keeps its original wording. A translation names its translator."""
    check(isinstance(q, dict) and isinstance(q.get("original"), str) and 0 < len(q["original"].strip()) <= 1500 and re.fullmatch("[a-z]{2,3}", q.get("lang") or "") and q.get("ref") in cites,
          what + ": a passage needs its wording, language and source")
    check(not q.get("english") or (q.get("translator") or "").strip(), what + ": name the translator")
    return q["ref"]


def _resolve(db, kind, ref):
    if kind == "bio":
        return one(db, "SELECT id FROM entity WHERE id=?", ref) or one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", ref)
    table = dict(lex="lexeme", m="measure", essay="essay", plate="plate", study="study", journey="journey", fact="econ_fact", cmp="econ_comparison", thread="thread")[kind]
    return one(db, f"SELECT id FROM {table} WHERE id=?", ref)


def _put(db, table, key, columns, body, origin):
    check(KEY.fullmatch(key), "Use short stable keys")
    names = [*columns, "document", "origin", "updated"]
    values = [*columns.values(), dump(body), origin, now()]
    if one(db, f"SELECT 1 FROM {table} WHERE id=?", key):
        db.execute(f"UPDATE {table} SET {','.join(n + '=?' for n in names)},revision=revision+1 WHERE id=?", (*values, key))
        return "updated"
    db.execute(f"INSERT INTO {table}(id,{','.join(names)}) VALUES({','.join('?' * (len(names) + 1))})", (key, *values))
    return "added"


def _cite(db, scope, key, refs, cites):
    db.execute("DELETE FROM culture_evidence WHERE scope=? AND target=?", (scope, key))
    for r in refs:
        ref, quote = (r, "") if isinstance(r, str) else (r["ref"], r.get("quote") or "")
        db.execute("INSERT OR IGNORE INTO culture_evidence VALUES(?,?,?,?,?)", (scope, key, ref, cites[ref], quote))


def _picture(path):
    path = Path(path)
    check(path.is_file(), f"Picture not found: {path.name}")
    data = path.read_bytes()
    check(data[:2] == b"\xff\xd8" and 2_000 < len(data) <= LIMIT, f"{path.name}: expected a JPEG of at most {LIMIT // 1_000_000} MB")
    return data


def import_package(db, package, home):
    from .knowledge import add_evidence, _bump
    check(isinstance(package, dict) and package.get("schema") == SCHEMA, "Expected " + SCHEMA)
    origin = (package.get("origin") or SCHEMA).strip()[:80]
    apply = package.get("apply") is True
    report, problems, cites, copies = Counter(), [], {}, []
    db.execute("SAVEPOINT journey")
    try:
        for key, item in (package.get("evidence") or {}).items():
            try:
                cites[key] = add_evidence(db, item)
            except (ValueError, TypeError) as err:
                problems.append(f"evidence {key} · {err}")

        def each(section, fn):
            for key, item in (package.get(section) or {}).items():
                db.execute("SAVEPOINT one_record")
                try:
                    check(isinstance(item, dict), "Expected a record")
                    report[section + " " + fn(key, item)] += 1
                except (ValueError, TypeError, KeyError, OSError) as err:
                    db.execute("ROLLBACK TO one_record")
                    problems.append(f"{section} {key} · {('missing ' + str(err)) if isinstance(err, KeyError) else err}")
                db.execute("RELEASE one_record")

        def put_plate(key, d):
            for k, n in (("title", 200), ("creator", 200), ("made", 80), ("depicts", 600), ("credit", 400), ("licence", 80)):
                _text(d, k, n)
            check(d.get("nature") in NATURES, "Say what kind of image this is: " + ", ".join(NATURES))
            check(d["nature"] not in ("later representation", "modern reconstruction") or (isinstance(d.get("gap"), str) and 0 < len(d["gap"].strip()) <= 500), "Say how much later it was made and why it is still shown")
            check(LICENCE.match(d["licence"]), "Only public-domain or openly licensed images: " + d["licence"])
            check(re.match(r"https?://", _text(d, "page", 600)), "Give the page of the holding institution")
            held = one(db, "SELECT digest FROM plate WHERE id=?", key)
            digest = held
            if d.get("file"):
                data = _picture(d["file"])
                digest = hashlib.sha256(data).hexdigest()
                copies.append((key, Path(d["file"]), Path(d["thumb"]) if d.get("thumb") and _picture(d["thumb"]) else None))
            check(digest, "Supply the picture file")
            body = {k: v for k, v in d.items() if k not in ("file", "thumb", "title", "nature")}
            body["thumb"] = bool(d.get("thumb")) if d.get("file") else bool((json.loads(one(db, "SELECT document FROM plate WHERE id=?", key) or "{}")).get("thumb"))
            return _put(db, "plate", key, dict(title=d["title"].strip(), nature=d["nature"], digest=digest), body, origin)

        links = []

        def put_journey(key, d):
            for k, n in (("title", 160), ("question", 500), ("standfirst", 900), ("author", 160), ("written", 20)):
                _text(d, k, n)
            view = d.get("view") or {}
            c = view.get("center")
            check(isinstance(c, list) and len(c) == 2 and -360 <= c[0] <= 360 and -90 <= c[1] <= 90 and 0 <= view.get("zoom", -1) <= 20, "Give the map position")
            frames = d.get("frames") or {}
            check(isinstance(frames, dict) and len(frames) <= 6 and all(KEY.fullmatch(k) and isinstance(f, dict) and isinstance(f.get("center"), list) and len(f["center"]) == 2 and all(isinstance(x, (int, float)) for x in f["center"]) and -360 <= f["center"][0] <= 360 and -90 <= f["center"][1] <= 90 and isinstance(f.get("zoom"), (int, float)) and 0 <= f["zoom"] <= 20 for k, f in frames.items()), "Each map frame has a centre and a zoom")
            periods = d.get("periods") or []
            check(isinstance(periods, list) and 1 <= len(periods) <= 12, "Give one to twelve periods")
            for p in periods:
                check(KEY.fullmatch(p.get("id", "")) and _text(p, "label", 80) and isinstance(p.get("from"), int) and isinstance(p.get("to"), int) and p["from"] <= p["to"], "Each period has an id, a label and its years")
            places = d.get("places") or {}
            check(isinstance(places, dict) and 1 <= len(places) <= 80, "Give one to eighty places")
            refs = set()
            for pid, p in places.items():
                what = "place " + pid
                check(KEY.fullmatch(pid), "Use short stable keys for places")
                _text(p, "name", 120), _text(p, "role", 900), _text(p, "kind", 40)
                check(isinstance(p.get("lon"), (int, float)) and isinstance(p.get("lat"), (int, float)) and -360 <= p["lon"] <= 360 and -90 <= p["lat"] <= 90, what + ": give its position")
                _span(p, what)
                refs.update(r if isinstance(r, str) else r["ref"] for r in _refs(p, cites, what))
                for f in p.get("pop") or []:
                    _figure(f, what)
                    check(not f.get("ref") or f["ref"] in cites, what + ": unresolved source of a figure")
                    refs.add(f.get("ref") or "")
                for q in p.get("passages") or []:
                    refs.add(_passage(q, cites, what))
            for q in d.get("passages") or []:
                check(not q.get("place") or q["place"] in places, "A passage names an unknown place")
                refs.add(_passage(q, cites, "the journey"))
            routes = d.get("routes") or []
            check(isinstance(routes, list) and len(routes) <= 60, "Use up to sixty routes")
            for r in routes:
                what = "route " + str(r.get("id"))
                check(KEY.fullmatch(r.get("id", "")) and _text(r, "name", 160), "Name each route")
                check(r.get("kind") in ROUTES, what + ": unknown kind of route")
                check(r.get("certainty") in CERTAINTY, what + ": say whether its line is documented, surveyed or schematic")
                path = r.get("path") or []
                check(isinstance(path, list) and 2 <= len(path) <= 400 and all(isinstance(x, list) and len(x) == 2 and -540 <= x[0] <= 540 and -90 <= x[1] <= 90 for x in path), what + ": give its line")
                check(all(s in places for s in r.get("stops") or []), what + ": it stops at an unknown place")
                _span(r, what)
                refs.update(x if isinstance(x, str) else x["ref"] for x in _refs(r, cites, what))
            events = d.get("events") or []
            check(isinstance(events, list) and len(events) <= 120, "Use up to 120 events")
            for ev in events:
                what = "event " + str(ev.get("title"))[:40]
                check(YEAR.fullmatch(str(ev.get("t", ""))) and (not ev.get("end") or YEAR.fullmatch(str(ev["end"]))), what + ": date it")
                _text(ev, "title", 160), _text(ev, "text", 900)
                check(ev.get("kind") in EVENTS, what + ": unknown kind of event")
                check(not ev.get("place") or ev["place"] in places, what + ": unknown place")
                refs.update(x if isinstance(x, str) else x["ref"] for x in _refs(ev, cites, what))
            regions = d.get("regions") or []
            check(isinstance(regions, list) and len(regions) <= 30, "Use up to thirty regions")
            for g in regions:
                what = "region " + str(g.get("id"))
                check(KEY.fullmatch(g.get("id", "")) and _text(g, "name", 160) and _text(g, "certainty", 300), what + ": name it and say how certain its outline is")
                ring = g.get("ring") or []
                check(isinstance(ring, list) and 3 <= len(ring) <= 600 and all(isinstance(x, list) and len(x) == 2 for x in ring), what + ": give its outline")
                _span(g, what)
                refs.update(x if isinstance(x, str) else x["ref"] for x in _refs(g, cites, what))
            check(isinstance(d.get("layers") or [], list) and len(d.get("layers") or []) <= 8, "Use up to eight library layers")
            state = _put(db, "journey", key, dict(title=d["title"].strip()), d, origin)
            _cite(db, "journey", key, sorted(refs - {""}), cites)
            links.append((key, d))
            return state

        each("plates", put_plate)
        each("journeys", put_journey)
        for key, d in links:
            wanted = set()
            for owner in [d, *d["places"].values(), *(d.get("events") or [])]:
                for kind, field in (("bio", "people"), ("m", "measures"), ("lex", "lexemes"), ("plate", "plates"), ("essay", "essays")):
                    wanted |= {(kind, x) for x in owner.get(field) or []}
                if owner.get("plate"):
                    wanted.add(("plate", owner["plate"]))
            db.execute("DELETE FROM culture_link WHERE scope='journey' AND target=?", (key,))
            for kind, ref in sorted(wanted):
                found = _resolve(db, kind, ref)
                if found:
                    db.execute("INSERT OR IGNORE INTO culture_link VALUES('journey',?,?,?)", (key, kind, found))
                else:
                    problems.append(f"journey {key} links to missing {kind}:{ref}")
        check(not problems or not apply, "Nothing saved. " + " | ".join(problems[:10]))
        if apply:
            target = folder(home)
            target.mkdir(parents=True, exist_ok=True)
            for key, picture, thumb in copies:
                shutil.copyfile(picture, target / (key + ".jpg"))
                if thumb:
                    shutil.copyfile(thumb, target / (key + ".t.jpg"))
            db.execute("INSERT INTO settings VALUES('lang-rev','1') ON CONFLICT(key) DO UPDATE SET value=CAST(value AS INTEGER)+1")
            db.execute("DELETE FROM culture_cache")
            _bump(db)
        else:
            db.execute("ROLLBACK TO journey")
        return dict(report, problems=problems, saved=apply)
    except Exception:
        db.execute("ROLLBACK TO journey")
        raise
    finally:
        db.execute("RELEASE journey")


# ---------------------------------------------------------------- reading

def _evidence(db, scope, target):
    return {r["ref"]: dict(r) for r in rows(db, """SELECT c.ref,v.url,v.title,v.publisher,v.kind,v.language,v.published,v.accessed
            FROM culture_evidence c JOIN evidence v ON v.id=c.evidence WHERE c.scope=? AND c.target=? ORDER BY c.ref""", scope, target)}


def plate(db, a):
    r = db.execute("SELECT * FROM plate WHERE id=?", (a["id"],)).fetchone()
    check(r, "Unknown plate")
    return dict(json.loads(r["document"]), id=r["id"], title=r["title"], nature=r["nature"])


def _studies(db, key):
    from .store import studies
    return [dict(id=s["id"], name=s["name"]) for s in studies(db) if any(w.get("type") == "journey" and w.get("journey") == key for w in s["widgets"])]


def journey(db, a):
    r = db.execute("SELECT * FROM journey WHERE id=?", (a["id"],)).fetchone()
    check(r, "Unknown journey")
    d = dict(json.loads(r["document"]), id=r["id"], revision=r["revision"])
    names = {}
    for kind, ref in db.execute("SELECT kind,ref FROM culture_link WHERE scope='journey' AND target=?", (r["id"],)):
        if kind == "bio":
            e = db.execute("SELECT id,name,native,role,kind FROM entity WHERE id=?", (ref,)).fetchone()
            keys = [k[0] for k in db.execute("SELECT key FROM entity_key WHERE scheme='knowledge' AND entity=?", (ref,))]
            for k in [ref, *keys]:
                names["bio:" + k] = dict(id=e["id"], name=e["name"], native=e["native"], role=e["role"], kind=e["kind"])
        elif kind == "m":
            m = db.execute("SELECT id,title,unit FROM measure WHERE id=?", (ref,)).fetchone()
            names["m:" + ref] = dict(title=m["title"], unit=m["unit"])
        elif kind == "lex":
            x = db.execute("SELECT id,term,lang,document FROM lexeme WHERE id=?", (ref,)).fetchone()
            doc = json.loads(x["document"])
            names["lex:" + ref] = dict(term=x["term"], lang=x["lang"], gloss=doc.get("gloss", ""), reading=doc.get("reading", ""))
        elif kind == "essay":
            x = db.execute("SELECT id,title,kind FROM essay WHERE id=?", (ref,)).fetchone()
            names["essay:" + ref] = dict(title=x["title"], kind=x["kind"])
        elif kind == "plate":
            names["plate:" + ref] = plate(db, dict(id=ref))
    from .economy import for_journey
    return dict(d, names=names, evidence=_evidence(db, "journey", r["id"]), studies=_studies(db, r["id"]), economy=for_journey(db, r["id"]))


def journeys(db):
    out = []
    for r in db.execute("SELECT id,title,document FROM journey ORDER BY title"):
        d = json.loads(r["document"])
        out.append(dict(id=r["id"], title=r["title"], question=d["question"], plate=d.get("plate") or "", places=len(d["places"]), routes=len(d.get("routes") or []), events=len(d.get("events") or []),
                        span=[min(p["from"] for p in d["periods"]), max(p["to"] for p in d["periods"])], studies=_studies(db, r["id"])))
    return out


def plates(db, a):
    d = journey(db, a)
    ids = [k[6:] for k in d["names"] if k.startswith("plate:")]
    order = {p: i for i, p in enumerate(d.get("plates") or [])}
    return dict(journey=d["id"], title=d["title"], items=sorted((d["names"]["plate:" + i] for i in ids), key=lambda p: (order.get(p["id"], 999), year(p.get("t") or 0))))


def read(db, name, a):
    if name == "journeys":
        return dict(items=journeys(db))
    if name == "journey":
        return journey(db, a)
    if name == "plate":
        return plate(db, a)
    if name == "plates":
        return plates(db, a)
    raise ValueError("Unknown operation")


def check_widget(w):
    check(w.get("view", "map") in VIEWS, "Unknown journey view")
    for k in ("journey", "item", "period", "linked", "place", "frame"):
        check(isinstance(w.get(k, ""), str) and len(w.get(k, "")) <= 200, "Invalid journey setting")


def write(db, name, data, home):
    if name == "journey-import":
        return import_package(db, data, home)
    raise ValueError("Unknown operation")
