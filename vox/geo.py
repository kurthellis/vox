"""Cartography: canonical places, typed associations, regional dossiers and saved maps.

Vox keeps people, institutions, claims and Studies. Boundaries, statistics and physical geography stay in
the shared geographic library (vox/geolibrary.py), which Vox reads and never writes. Without the library
the recorded places, their stored links and every other instrument keep working.
"""
import json
import re
from collections import OrderedDict

from .geolibrary import Library, inside
from .store import check, dump, now, one, rows, uid

LIB = Library()
MAP = "geo.map/1"

# What an association documents. The first seven are recorded on the claim itself. The rest place a person at
# the recorded seat of an institution and always say so: they are not evidence of presence or residence.
ROLES = OrderedDict([
    ("birthplace", "Birthplace"), ("residence", "Residence"), ("professional", "Professional location"),
    ("jurisdiction", "Jurisdiction or constituency"), ("seat", "Institutional headquarters"),
    ("event", "Historical activity or event"), ("subject", "Territory discussed"),
    ("education", "Education · at the institution’s seat"), ("employment", "Employment · at the institution’s seat"),
    ("office", "Office held · at the institution’s seat"), ("affiliation", "Affiliation · at the institution’s seat")])
VIA = dict(studied_at="education", employed_by="employment", led="office", held_office_in="office", founded="affiliation", affiliated="affiliation")
READS = {
    "geo-catalog": "Geographic datasets, their layers, sources, licences, dates and limitations",
    "geo-search": "Find a country, division, county or city by name",
    "geo-associations": "Typed, placed associations for a vox.query/1 selection",
    "geo-links": "Documented connections between records of different countries",
    "geo-place": "Dossier for one canonical place",
    "geo-compare": "Aligned dossiers for up to four places",
    "geo-values": "One indicator for every place and one period",
    "geo-feature": "One mapped feature with every field and related records",
    "geo-near": "Closest measured wells to a point",
    "geo-maps": "Saved map configurations",
    "geo-map": "One saved map",
    "geo-unmatched": "Recorded places without a confirmed canonical match",
}
WRITES = {"geo-map-save": "Save a map configuration", "geo-map-remove": "Remove a saved map", "geo-link": "Confirm or correct a place match"}
CAUTION = "A place never identifies a person’s ethnicity, religion or politics. It shows only what the linked claim documents."


# ---------------------------------------------------------------- canonical links

def _store(db, path, hit, status=None):
    p = hit and hit["place"]
    db.execute("DELETE FROM place_within WHERE path=?", (path,))
    db.execute("INSERT OR REPLACE INTO place_link VALUES(?,?,?,?,?,?,?,?,?,?,?)", (
        path, p["id"] if p else "", p["name"] if p else "", p["kind"] if p else "", p["country"] or "" if p else "",
        p["lon"] if p else None, p["lat"] if p else None, status or (hit["status"] if hit else "unmatched"),
        hit["method"] if hit else "No gazetteer match. Kept as recorded.", LIB.version, now()))
    if p:
        db.executemany("INSERT OR IGNORE INTO place_within VALUES(?,?)", [(c["id"], path) for c in LIB.chain(p["id"])])


def link(db):
    """Match recorded paths that have no link yet. Owner decisions are kept; other links follow the library version."""
    if not LIB.available or not LIB.path("gazetteer", "gazetteer.sqlite"):
        return 0
    want = {r[0] for r in db.execute("SELECT DISTINCT path FROM place_ref")}
    want |= {"@" + r[0] for r in db.execute("SELECT DISTINCT country FROM entity WHERE country<>''")}
    for r in db.execute("SELECT r.document FROM study s JOIN revision r ON s.current=r.id"):
        want |= {" > ".join(x.strip() for x in p["path"].split(">")) for p in json.loads(r[0]).get("places") or [] if p.get("path")}
    held = {r[0] for r in db.execute("SELECT path FROM place_link WHERE status='owner' OR library=?", (LIB.version,))}
    todo = sorted(want - held)
    for path in todo:
        parts = [path[1:]] if path.startswith("@") else [x.strip() for x in path.split(">")]
        _store(db, path, LIB.resolve(parts))
    return len(todo)


def _pending(db):
    """New places from an import, and links made against an older library, are matched the first time they are needed."""
    if LIB.available and one(db, """SELECT EXISTS(SELECT 1 FROM place_ref r LEFT JOIN place_link l ON l.path=r.path WHERE l.path IS NULL)
        OR EXISTS(SELECT 1 FROM entity e LEFT JOIN place_link l ON l.path='@'||e.country WHERE e.country<>'' AND l.path IS NULL)
        OR EXISTS(SELECT 1 FROM place_link WHERE status<>'owner' AND library<>?)""", LIB.version):
        link(db)


# ---------------------------------------------------------------- selection terms shared with every instrument

def region_clause(db, ids):
    _pending(db)
    marks = ",".join("?" * len(ids))
    return f"""(e.id IN (SELECT r.entity FROM place_within w JOIN place_ref r ON r.path=w.path WHERE w.place IN ({marks}))
      OR e.country IN (SELECT substr(path,2) FROM place_within WHERE place IN ({marks}) AND path GLOB '@*'))""", [*ids, *ids]


def polygon(text):
    """'lon lat,lon lat,…' → one closed ring."""
    pts = [tuple(map(float, p.split())) for p in str(text).split(",") if p.strip()]
    check(3 <= len(pts) <= 200 and all(len(p) == 2 and -180 <= p[0] <= 180 and -90 <= p[1] <= 90 for p in pts), "Draw an area with 3 to 200 points")
    return [pts]


def area_clause(db, text):
    """Only associations recorded at a town, municipality or site can fall inside a drawn area. A national or
    provincial record has no single point, so it is left out instead of being placed at a centre."""
    ring = polygon(text)
    _pending(db)
    hit = [r[0] for r in db.execute("""SELECT l.path,l.lon,l.lat FROM place_link l WHERE l.kind IN ('city','adm2') AND l.lon IS NOT NULL AND l.status<>'partial'""")
           if inside(r[1], r[2], ring)]
    hit += [r[0] for r in db.execute("SELECT DISTINCT path,lon,lat FROM place_ref WHERE lon IS NOT NULL") if inside(r[1], r[2], ring)]
    if not hit:
        return "0", []
    return "e.id IN (SELECT entity FROM place_ref WHERE path IN (" + ",".join("?" * len(hit)) + "))", hit


# ---------------------------------------------------------------- associations and connections

def associations(db, a):
    from .knowledge import _where
    _pending(db)
    where, args = _where(db, a)
    wanted = {r for r in str(a.get("roles") or "").split(",") if r in ROLES} or set(ROLES)
    base = """SELECT r.entity,e.name,e.kind,e.country home,r.role,r.path,r.level,r.status recorded,r.note,r.claim,c.predicate,c.certainty,c.started,c.ended,
        coalesce(r.lon,l.lon) lon,coalesce(r.lat,l.lat) lat,CASE WHEN r.lon IS NOT NULL THEN 'recorded coordinates' ELSE 'gazetteer position' END basis,
        l.place,l.name place_name,l.kind place_kind,l.country,coalesce(l.status,'unmatched') AS "match",l.method,(SELECT count(*) FROM claim_evidence v WHERE v.claim=r.claim) evidence"""
    items = rows(db, base + f""",CASE WHEN r.role='seat' AND e.kind='person' THEN c.object END via,CASE WHEN r.role='seat' AND e.kind='person' THEN i.name END via_name
        FROM place_ref r JOIN entity e ON e.id=r.entity JOIN claim c ON c.id=r.claim LEFT JOIN entity i ON i.id=c.object LEFT JOIN place_link l ON l.path=r.path
        WHERE r.entity IN (SELECT e.id FROM entity e{where}) ORDER BY r.path,e.sort LIMIT 2000""", *args)
    if wanted & set(VIA.values()):
        items += rows(db, """SELECT p.id entity,p.name,p.kind,p.country home,t.predicate role,r.path,r.level,r.status recorded,r.note,t.id claim,t.predicate,t.certainty,t.started,t.ended,
            coalesce(r.lon,l.lon) lon,coalesce(r.lat,l.lat) lat,CASE WHEN r.lon IS NOT NULL THEN 'recorded coordinates' ELSE 'gazetteer position' END basis,
            l.place,l.name place_name,l.kind place_kind,l.country,coalesce(l.status,'unmatched') AS "match",l.method,(SELECT count(*) FROM claim_evidence v WHERE v.claim=t.id) evidence,
            o.id via,o.name via_name FROM claim t JOIN entity p ON p.id=t.subject AND p.kind='person' JOIN entity o ON o.id=t.object JOIN place_ref r ON r.entity=o.id AND r.role='seat'
            LEFT JOIN place_link l ON l.path=r.path WHERE t.predicate IN (""" + ",".join("?" * len(VIA)) + f") AND p.id IN (SELECT e.id FROM entity e{where}) GROUP BY t.id,r.path LIMIT 2000", *VIA, *args)
    out, seen = [], set()
    for r in items:
        if r["via"] or r["role"] == "seat" and r["kind"] == "person":
            # A person has no headquarters: the place recorded with "led the Bank of Zambia" is the bank's seat.
            r["role"] = VIA.get(r["predicate"], "affiliation")
        key = (r["entity"], r["role"], r["path"], r["via"])
        if r["role"] not in wanted or key in seen:
            continue
        seen.add(key)
        # A country or province is an area. Its reference position only anchors a label, never a point.
        r["precise"] = r["basis"] == "recorded coordinates" or r["place_kind"] in ("city", "adm2") and r["match"] not in ("partial", "unmatched")
        out.append(r)
    counted = one(db, f"SELECT count(*) FROM entity e{where}", *args)
    placed = len({r["entity"] for r in out if r["lon"] is not None})
    return dict(items=out, roles=ROLES, total=counted, placed=placed, without=counted - placed, caution=CAUTION)


def links(db, a):
    from .knowledge import _where, PREDICATES
    _pending(db)
    where, args = _where(db, a)
    found = rows(db, f"""SELECT s.country a,o.country b,c.predicate,count(*) n FROM claim c JOIN entity s ON s.id=c.subject JOIN entity o ON o.id=c.object
        WHERE s.country<>'' AND o.country<>'' AND s.country<>o.country AND c.certainty<>'unknown' AND (s.id IN (SELECT e.id FROM entity e{where}) OR o.id IN (SELECT e.id FROM entity e{where}))
        GROUP BY 1,2,3""", *args, *args)
    where_is = {r["path"][1:]: r for r in rows(db, "SELECT * FROM place_link WHERE path GLOB '@*' AND lon IS NOT NULL AND kind='country'")}
    pairs, skipped = {}, 0
    for r in found:
        if r["a"] not in where_is or r["b"] not in where_is:
            skipped += r["n"]
            continue
        k = tuple(sorted((r["a"], r["b"])))
        p = pairs.setdefault(k, dict(a=k[0], b=k[1], n=0, kinds={}))
        p["n"] += r["n"]
        label = PREDICATES[r["predicate"]][0]
        p["kinds"][label] = p["kinds"].get(label, 0) + r["n"]
    for p in pairs.values():
        for side in "ab":
            q = where_is[p[side]]
            p[side + "_place"], p[side + "_xy"] = q["place"], [q["lon"], q["lat"]]
    detail = []
    if a.get("between"):
        x, y = a["between"].split("|")[:2]
        detail = rows(db, f"""SELECT c.id,c.predicate,c.role,c.value,c.started,c.certainty,s.id subject,s.name subject_name,s.country subject_country,o.id object,o.name object_name,o.country object_country,
            (SELECT count(*) FROM claim_evidence v WHERE v.claim=c.id) evidence FROM claim c JOIN entity s ON s.id=c.subject JOIN entity o ON o.id=c.object
            WHERE ((s.country=? AND o.country=?) OR (s.country=? AND o.country=?)) AND c.certainty<>'unknown' AND (s.id IN (SELECT e.id FROM entity e{where}) OR o.id IN (SELECT e.id FROM entity e{where}))
            ORDER BY s.sort LIMIT 200""", x, y, y, x, *args, *args)
        for d in detail:
            d["label"] = PREDICATES[d["predicate"]][0]
    return dict(items=sorted(pairs.values(), key=lambda p: -p["n"]), unplaced=skipped, detail=detail,
                caution="Each line counts documented claims that join records of two countries. It is not a measure of trade, influence or movement.")


# ---------------------------------------------------------------- place dossier

def people(db, pid):
    """Everyone and everything with a recorded association inside a place, by kind of association."""
    found = associations(db, dict(region=pid))["items"]
    inside_ = {r[0] for r in db.execute("SELECT path FROM place_within WHERE place=?", (pid,))}
    groups = OrderedDict((k, []) for k in ROLES)
    for r in found:
        if r["path"] in inside_:
            groups[r["role"]].append({k: r[k] for k in ("entity", "name", "kind", "path", "claim", "certainty", "evidence", "started", "via", "via_name", "match")})
    here = rows(db, """SELECT id entity,name,kind,role FROM entity WHERE country IN (SELECT substr(path,2) FROM place_within WHERE place=? AND path GLOB '@*') ORDER BY kind DESC,sort LIMIT 200""", pid)
    return dict(groups=[dict(role=k, label=ROLES[k], items=v) for k, v in groups.items() if v], country=here)


def related(db, pid):
    inside_ = {r[0] for r in db.execute("SELECT path FROM place_within WHERE place=?", (pid,))}
    out = []
    for r in db.execute("SELECT r.document FROM study s JOIN revision r ON s.current=r.id"):
        d = json.loads(r[0])
        n = sum(" > ".join(x.strip() for x in p.get("path", "").split(">")) in inside_ for p in d.get("places") or [])
        maps = sum(w.get("type") == "cartography" and pid in dump(w.get("map") or {}) for w in d["widgets"])
        if n or maps:
            out.append(dict(id=d["id"], name=d["name"], places=n, maps=maps))
    return sorted(out, key=lambda x: -(x["places"] + x["maps"]))


def place(db, a):
    pid = a["id"]
    if pid.startswith("@") or " > " in pid:
        # A recorded wording: '@Zambia' is the country field of a record, 'Africa > Zambia > Lusaka' a recorded path.
        _pending(db)
        pid = one(db, "SELECT place FROM place_link WHERE path=? AND place<>''", pid)
        check(pid, "This place has no match in the geographic library")
    p = LIB.place(pid)
    if not p:
        k = rows(db, "SELECT place id,name,kind,country,lon,lat FROM place_link WHERE place=? LIMIT 1", pid)
        check(k, "Unknown place")
        p = dict(k[0], bbox=None, codes={}, alt="", source="Stored link", population=None, area_km2=None)
    _pending(db)
    chain = LIB.chain(pid)
    profile = LIB.profile(pid)
    context = None
    if not profile and p["kind"] != "country":
        up = next((c for c in chain[1:] if LIB.profile(c["id"])), None)
        context = dict(id=up["id"], name=up["name"], kind=up["kind"], profile=LIB.profile(up["id"])) if up else None
    cities = LIB.cities_of(p) if p.get("bbox") else []
    from .language import about
    from .institution import in_place
    return dict(institutions=in_place(db, pid), place=p, chain=[dict(id=c["id"], name=c["name"], kind=c["kind"]) for c in chain], profile=profile, context=context, cities=cities,
                divisions=[dict(id=c["id"], name=c["name"], kind=c["kind"]) for c in LIB.children(pid) if c["kind"] != "city"][:200],
                points=LIB.points_of(p), knowledge=people(db, pid), studies=related(db, pid), language=about(db, place=pid), caution=CAUTION)


def compare(db, a):
    ids = [x for x in a["ids"].split(",") if x][:4]
    items = []
    for i in ids:
        p = LIB.place(i)
        check(p, "Unknown place")
        k = people(db, i)
        items.append(dict(place=p, profile={r["id"]: r for r in LIB.profile(i)}, people={g["role"]: len({x["entity"] for x in g["items"]}) for g in k["groups"]}, country_records=len(k["country"])))
    names = OrderedDict()
    for it in items:
        for r in it["profile"].values():
            names.setdefault(r["id"], dict(id=r["id"], name=r["name"], unit=r["unit"], topic=r["topic"]))
    return dict(items=items, indicators=sorted(names.values(), key=lambda r: (r["topic"], r["name"])), roles=ROLES,
                caution="Values can come from different years. Counts of people describe this library, not the place.")


# ---------------------------------------------------------------- saved maps

def check_map(doc):
    """geo.map/1: everything needed to reopen a map, and nothing about how it was drawn."""
    check(isinstance(doc, dict) and doc.get("schema") == MAP, "Expected a geo.map/1 configuration")
    check(len(dump(doc)) <= 60000, "This map configuration is too large")
    v = doc.get("view") or {}
    c = v.get("center")
    check(isinstance(c, list) and len(c) == 2 and all(isinstance(n, (int, float)) for n in c) and -360 <= c[0] <= 360 and -90 <= c[1] <= 90
          and isinstance(v.get("zoom"), (int, float)) and 0 <= v["zoom"] <= 24, "Map position is missing")
    layers = doc.get("layers", [])
    check(isinstance(layers, list) and len(layers) <= 40, "Use up to 40 layers")
    for x in layers:
        check(isinstance(x, dict) and isinstance(x.get("id"), str) and len(x["id"]) < 120 and 0 <= float(x.get("opacity", 1)) <= 1, "Check the layer settings")
    return doc


def maps(db):
    return [dict(id=r["id"], name=r["name"], revision=r["revision"], updated=r["updated"], layers=[x["id"] for x in json.loads(r["document"]).get("layers", [])])
            for r in rows(db, "SELECT * FROM saved_map ORDER BY updated DESC")]


def catalog():
    c = LIB.catalog()
    held = []
    for d in c["datasets"]:
        held.append(dict(d, held=all((LIB.root / f["path"]).is_file() for f in d["files"] if f["role"] in ("tiles", "features", "table", "points"))))
    return dict(c, datasets=held, available=LIB.available, root=str(LIB.root) if LIB.available else "")


def read(db, name, a):
    if name == "geo-catalog":
        return catalog()
    if name == "geo-search":
        found = LIB.search(a.get("q"), min(int(a.get("limit") or 10), 40), a.get("kind"), a.get("country"))
        return dict(items=found, available=LIB.available)
    if name == "geo-associations":
        return associations(db, a)
    if name == "geo-links":
        return links(db, a)
    if name == "geo-place":
        return place(db, a)
    if name == "geo-compare":
        return compare(db, a)
    if name == "geo-values":
        if not a.get("indicator"):
            return dict(indicators=LIB.indicators(a.get("level")))
        v = LIB.values(a["indicator"], a.get("period"))
        check(v, "This indicator is not held in the geographic library")
        # Reference positions and names, for proportional symbols and ranked lists.
        return dict(v, at=LIB.positions(v["values"]))
    if name == "geo-feature":
        k = a["id"]
        f = LIB.feature(a["dataset"], int(k) if re.fullmatch(r"\d+", k) else k)
        check(f, "Unknown feature")
        f["wells"] = LIB.near("ohio-wells", f["item"]["lon"], f["item"]["lat"], "usgs", 4, 15)
        f["logs"] = LIB.near("ohio-wells", f["item"]["lon"], f["item"]["lat"], "log", 6, 1.6)
        return f
    if name == "geo-near":
        return dict(items=LIB.near(a["dataset"], float(a["lon"]), float(a["lat"]), a.get("layer", "usgs"), min(int(a.get("limit") or 5), 50), min(float(a.get("km") or 8), 50)))
    if name == "geo-maps":
        return dict(items=maps(db))
    if name == "geo-map":
        r = rows(db, "SELECT * FROM saved_map WHERE id=?", a["id"])
        check(r, "Unknown map")
        return dict(r[0], document=json.loads(r[0]["document"]))
    if name == "geo-unmatched":
        _pending(db)
        return dict(items=rows(db, """SELECT l.*,(SELECT count(*) FROM place_ref r WHERE r.path=l.path) uses FROM place_link l WHERE status IN ('candidate','partial','unmatched') ORDER BY path"""))
    raise ValueError("Unknown operation")


def query(a):
    """geo.query/1 against an indexed feature table of the library. It reads only."""
    check(isinstance(a, dict) and isinstance(a.get("dataset"), str), "Choose a dataset")
    return LIB.query(a)


def write(db, name, d):
    if name == "geo-map-save":
        text = str(d.get("name") or "").strip()
        check(0 < len(text) <= 90, "Name the map (1–90 letters)")
        doc = dump(check_map(d.get("document")))
        mid = d.get("id")
        if mid:
            old = rows(db, "SELECT * FROM saved_map WHERE id=?", mid)
            check(old and old[0]["revision"] == d.get("revision"), "This map changed. Reopen it before saving.")
            db.execute("INSERT INTO saved_map_history VALUES(?,?,?,?,?)", (mid, old[0]["revision"], old[0]["name"], old[0]["document"], now()))
            db.execute("UPDATE saved_map SET name=?,document=?,revision=revision+1,updated=? WHERE id=?", (text, doc, now(), mid))
        else:
            mid = uid("map")
            db.execute("INSERT INTO saved_map VALUES(?,?,?,1,?,?)", (mid, text, doc, now(), now()))
        return dict(id=mid, revision=one(db, "SELECT revision FROM saved_map WHERE id=?", mid))
    if name == "geo-map-remove":
        old = rows(db, "SELECT * FROM saved_map WHERE id=?", d["id"])
        check(old, "Unknown map")
        db.execute("INSERT OR IGNORE INTO saved_map_history VALUES(?,?,?,?,?)", (d["id"], old[0]["revision"], old[0]["name"], old[0]["document"], now()))
        db.execute("DELETE FROM saved_map WHERE id=?", (d["id"],))
        return dict(ok=True)
    if name == "geo-link":
        _pending(db)
        check(one(db, "SELECT 1 FROM place_link WHERE path=?", d["path"]), "Unknown recorded place")
        p = LIB.place(d["place"]) if d.get("place") else None
        check(p or not d.get("place"), "Unknown canonical place")
        _store(db, d["path"], dict(place=p, status="owner", method="Chosen by the owner") if p else dict(place=None, status="owner", method="The owner marked this as having no match"), "owner")
        from .knowledge import _bump
        _bump(db)
        return dict(ok=True)
    raise ValueError("Unknown operation")
