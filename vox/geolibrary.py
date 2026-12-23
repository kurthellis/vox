"""Reader for the shared geographic library (esl.geo-catalog/1). Python standard library only.

Any application may copy this one file. It opens files read-only, starts no service, needs no other
application and never writes to the library. When the library is absent, `Library().available` is False
and every call returns an empty result, so an application keeps working without it.

  lib = Library()
  lib.find(category="hydrology", bbox=(-85, 38, -80, 42), capability="map")
  lib.path("us-areas", "us-areas.pmtiles")
  lib.search("Lusaka"); lib.place("iso:ZMB"); lib.values("wdi:SP.POP.TOTL", "2024")
  lib.query({"dataset": "franklin-land", "where": [["acres", ">=", 5]], "bbox": [...], "limit": 200})
"""
import json
import math
import os
import re
import sqlite3
import threading
import unicodedata
from pathlib import Path

SCHEMA = "esl.geo-catalog/1"
QUERY = "geo.query/1"
DEFAULT = r"C:\ESL\Library\Geography"
OPS = {"=": "=", "!=": "<>", ">": ">", ">=": ">=", "<": "<", "<=": "<="}
KINDS = ("country", "disputed", "adm1", "adm2", "city")


def fold(s):
    s = unicodedata.normalize("NFKD", str(s or "")).casefold()
    return "".join(c for c in s if c.isalnum())


def inside(x, y, rings):
    """Even-odd rule over every ring, so holes and separate parts both work."""
    hit = False
    for ring in rings:
        j = len(ring) - 1
        for i in range(len(ring)):
            (xi, yi), (xj, yj) = ring[i][:2], ring[j][:2]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                hit = not hit
            j = i
    return hit


def kilometres(a, b):
    x, y, u, v = map(math.radians, (*a, *b))
    h = math.sin((v - y) / 2) ** 2 + math.cos(y) * math.cos(v) * math.sin((u - x) / 2) ** 2
    return 12742.0176 * math.asin(min(1, math.sqrt(h)))


class Library:
    def __init__(self, root=None):
        self.root = Path(root or os.environ.get("ESL_GEOGRAPHY") or DEFAULT)
        self._catalog = self._stamp = None
        self._local = threading.local()

    # -- catalogue -----------------------------------------------------------------------------
    @property
    def available(self):
        return (self.root / "catalog.json").is_file()

    def catalog(self):
        """The whole catalogue, a small local file. It is read again only when it changes."""
        p = self.root / "catalog.json"
        done = self.root / "published.json"
        try:
            stamp = p.stat().st_mtime_ns, done.stat().st_mtime_ns if done.is_file() else 0
        except OSError:
            return dict(schema=SCHEMA, version="", datasets=[], available=False)
        if stamp != self._stamp:
            doc = json.loads(p.read_text("utf-8"))
            if doc.get("schema") != SCHEMA:
                raise ValueError("Unsupported geographic catalogue")
            # The catalogue is written before a publication, so what was really uploaded comes from the publication record.
            held = json.loads(done.read_text("utf-8")) if stamp[1] else {}
            for d in doc["datasets"]:
                remote = [f for f in d["files"] if f.get("remote")]
                for f in remote:
                    f["remote"]["status"] = "published" if held.get(f["remote"]["key"]) == f["sha256"] else "staged"
                if remote:
                    d["status"] = "published" if all(f["remote"]["status"] == "published" for f in remote) else "staged"
            self._catalog, self._stamp = doc, stamp
        return self._catalog

    @property
    def version(self):
        return self.catalog().get("version", "")

    def dataset(self, key):
        return next((d for d in self.catalog()["datasets"] if d["id"] == key), None)

    def find(self, category=None, q=None, bbox=None, capability=None, status=None):
        """Datasets by category, words, area covered, capability or where their files are."""
        words = [fold(w) for w in str(q or "").split()]
        out = []
        for d in self.catalog()["datasets"]:
            b = d["coverage"]["bbox"]
            if category and category not in d["categories"] or capability and capability not in d["capabilities"] or status and d["status"] != status:
                continue
            if bbox and (b[0] > bbox[2] or b[2] < bbox[0] or b[1] > bbox[3] or b[3] < bbox[1]):
                continue
            text = fold(" ".join([d["id"], d["title"], d["description"], *d["categories"], *d["tags"]]))
            if all(w in text for w in words):
                out.append(d)
        return out

    def path(self, dataset, name):
        """Local path of one catalogued file, or None when it is not held on this computer."""
        d = self.dataset(dataset)
        f = next((f for f in (d or {}).get("files", []) if f["name"] == name), None)
        if not f:
            return None
        p = (self.root / f["path"]).resolve()
        if self.root.resolve() not in p.parents or not p.is_file():
            return None
        return p

    def open(self, dataset, name):
        """Read-only SQLite connection to one table file of a dataset, or None. For whole-table analysis."""
        return self._db(dataset, name)

    def _db(self, dataset, name):
        p = self.path(dataset, name)
        if not p:
            return None
        held = self._local.__dict__.setdefault("dbs", {})
        key, stamp = str(p), p.stat().st_mtime_ns
        if key not in held or held[key][0] != stamp:
            db = sqlite3.connect("file:" + p.as_posix().replace("?", "%3f").replace("#", "%23") + "?mode=ro&immutable=1", uri=True, check_same_thread=False)
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA mmap_size=268435456")
            held[key] = (stamp, db)
        return held[key][1]

    def close(self):
        for _, db in self._local.__dict__.pop("dbs", {}).values():
            db.close()

    # -- places --------------------------------------------------------------------------------
    @property
    def _places(self):
        return self._db("gazetteer", "gazetteer.sqlite")

    @staticmethod
    def _place(r, full=False):
        if r is None:
            return None
        d = dict(r)
        d["bbox"] = [d.pop(k) for k in "wsen"]
        d["codes"] = json.loads(d["codes"] or "{}")
        if not full:
            for k in ("alt", "source_id"):
                d.pop(k, None)
        return d

    def place(self, pid):
        db = self._places
        return self._place(db.execute("SELECT * FROM place WHERE id=?", (pid,)).fetchone(), True) if db else None

    def positions(self, ids):
        """{id: [lon, lat, name]} for the places held in the gazetteer."""
        db, ids, out = self._places, list(ids), {}
        for i in range(0, len(ids) if db else 0, 900):
            part = ids[i:i + 900]
            out.update({r[0]: [r[1], r[2], r[3]] for r in db.execute(f"SELECT id,lon,lat,name FROM place WHERE id IN ({','.join('?' * len(part))})", part)})
        return out

    def chain(self, pid):
        """The place and everything that contains it, smallest first."""
        out, seen = [], set()
        while pid and pid not in seen and len(out) < 6:
            seen.add(pid)
            p = self.place(pid)
            if not p:
                break
            out.append(p)
            pid = p["parent"] or (("iso:" + p["country"]) if p["kind"] != "country" and p["country"] else None)
        return out

    def children(self, pid, kind=None, limit=400):
        db = self._places
        if not db:
            return []
        q = "SELECT * FROM place WHERE parent=?" + (" AND kind=?" if kind else "") + " ORDER BY population IS NULL,population DESC,name LIMIT ?"
        return [self._place(r) for r in db.execute(q, (pid, kind, limit) if kind else (pid, limit))]

    def cities(self, bbox, limit=12):
        db = self._places
        return [self._place(r) for r in db.execute("SELECT * FROM place WHERE kind='city' AND lon BETWEEN ? AND ? AND lat BETWEEN ? AND ? ORDER BY population DESC LIMIT ?",
                                                   (bbox[0], bbox[2], bbox[1], bbox[3], limit))] if db else []

    def cities_of(self, p, limit=12):
        """Largest populated places inside a place, by its recorded parents rather than by distance."""
        db = self._places
        if not db or p["kind"] == "city":
            return []
        scope = ("country=?", [p["country"]]) if p["kind"] in ("country", "disputed") else ("(parent=? OR parent IN (SELECT id FROM place WHERE parent=?))", [p["id"], p["id"]])
        return [self._place(r) for r in db.execute(f"SELECT * FROM place WHERE kind='city' AND {scope[0]} ORDER BY population DESC LIMIT ?", (*scope[1], limit))]

    def points_of(self, p, limit=8):
        """Mapped infrastructure, minerals and language reference points inside a place: counts and the largest."""
        db = self._db("world-points", "world-points.sqlite")
        col = {"country": "country", "disputed": "country", "adm1": "adm1", "adm2": "adm2"}.get(p["kind"])
        if not db or not col:
            return []
        key = "iso:" + p["country"] if col == "country" else p["id"]
        out = []
        for layer, n in db.execute(f"SELECT layer,count(*) FROM point WHERE {col}=? GROUP BY 1 ORDER BY 1", (key,)).fetchall():
            top = [dict(name=r[0], lon=r[1], lat=r[2], **json.loads(r[3])) for r in db.execute(f"SELECT name,lon,lat,props FROM point WHERE {col}=? AND layer=? ORDER BY rank DESC,name LIMIT ?", (key, layer, limit))]
            out.append(dict(layer=layer, n=n, top=top))
        return out

    def search(self, q, limit=12, kind=None, country=None):
        """Countries first, then the best mix of name match and population. Alternative names are searched too, but
        a village whose old name happens to match does not come before a city that is called that."""
        db, words = self._places, re.findall(r"[^\W_]+", str(q or ""))
        if not db or not words:
            return []
        match = " AND ".join('"' + w + '"*' for w in words[:8])
        sql = """SELECT p.*,EXISTS(SELECT 1 FROM fold f WHERE f.key=? AND f.id=p.id) exact,p.name LIKE ? starts FROM place_fts s JOIN place p ON p.id=s.id WHERE place_fts MATCH ?"""
        args = [fold(q), str(q).strip().replace("%", "") + "%", match]
        if kind:
            sql, args = sql + " AND p.kind=?", args + [kind]
        if country:
            sql, args = sql + " AND p.country=?", args + [country]
        sql = f"""SELECT * FROM ({sql}) ORDER BY (kind IN ('country','disputed') AND (exact OR starts)) DESC,
          (CASE kind WHEN 'city' THEN coalesce(population,0)+200 WHEN 'adm1' THEN 1500000 WHEN 'adm2' THEN 20000 ELSE 3000000 END)*(1+9*starts+9*exact+80*(starts AND exact)) DESC LIMIT ?"""
        out = []
        if re.fullmatch(r"[A-Za-z]{2,3}", str(q).strip()) and kind in (None, "country"):
            code = str(q).strip().upper()
            r = db.execute("SELECT * FROM place WHERE kind='country' AND (id=? OR json_extract(codes,'$.iso_a2')=?)", ("iso:" + code, code)).fetchone()
            if r:
                out.append(dict(self._place(r), within=""))
        for r in db.execute(sql, args + [limit]):
            p = self._place(r)
            p.pop("exact"), p.pop("starts")
            if out and out[0]["id"] == p["id"]:
                continue
            up = [x["name"] for x in self.chain(p["id"])[1:]]
            p["within"] = ", ".join(up[-2:] if len(up) > 2 else up)
            out.append(p)
        return out[:limit]

    def resolve(self, path):
        """Match an ordered path of names, widest first, to one place. Nothing is guessed: several equally good
        matches return status 'candidate' with the alternatives, and no match returns None."""
        db = self._places
        parts = [x for x in path if x]
        if not db or not parts:
            return None
        country, rest = None, []
        for n, name in enumerate(parts):
            r = db.execute("SELECT p.* FROM fold f JOIN place p ON p.id=f.id WHERE f.key=? AND p.kind IN ('country','disputed') ORDER BY p.kind LIMIT 1", (fold(name),)).fetchone()
            if r:
                country, rest = self._place(r), parts[n + 1:]
                break
        if not country:
            return None
        if not rest:
            return dict(place=country, status="matched", method="country name")
        scope, method = None, []
        strip = lambda s: fold(re.sub(r"\b(province|state|region|county|municipality|autonomous|prefecture|district|governorate)\b", "", s, flags=re.I)) or fold(s)
        found = country
        for n, name in enumerate(rest):
            last = n == len(rest) - 1
            keys = tuple(dict.fromkeys((fold(name), strip(name))))
            hits = [self._place(r) for r in db.execute(f"SELECT DISTINCT p.* FROM fold f JOIN place p ON p.id=f.id WHERE f.key IN ({','.join('?' * len(keys))}) AND p.country=?", (*keys, country["country"]))]
            if not hits and n < len(rest) - 1:
                # A division whose spelling differs: compare the shortened names inside the country.
                hits = [self._place(r) for r in db.execute("SELECT * FROM place WHERE country=? AND kind='adm1'", (country["country"],)) if strip(r["name"]) == keys[-1]]
            if scope:
                within = [h for h in hits if any(c["id"] == scope["id"] for c in self.chain(h["id"]))]
                if within:
                    hits = within
                elif hits:
                    method.append("not confirmed inside " + scope["name"])
            if not last:
                level = [h for h in hits if h["kind"] == "adm1"] or [h for h in hits if h["kind"] == "adm2"]
                if level:
                    scope = found = level[0]
                    continue
                method.append("division not found: " + name)
                continue
            if not hits:
                return dict(place=found, status="partial", method="; ".join(method + ["not in the gazetteer: " + name]))
            # A city outranks a division of the same name when the division is only the area around it.
            cities = sorted((h for h in hits if h["kind"] == "city"), key=lambda h: -(h["population"] or 0))
            areas = [h for h in hits if h["kind"] in ("adm1", "adm2")]
            best = cities[0] if cities else sorted(areas, key=lambda h: h["kind"])[0]
            rivals = [h for h in cities[1:] if (h["population"] or 0) * 5 > (best["population"] or 0) and kilometres((h["lon"], h["lat"]), (best["lon"], best["lat"])) > 25]
            method.insert(0, "gazetteer name inside the country" if not scope else "gazetteer name inside " + scope["name"])
            uncertain = rivals or any("not confirmed" in m for m in method)
            return dict(place=best, status="candidate" if uncertain else "matched", method="; ".join(method),
                        alternatives=[dict(id=h["id"], name=h["name"], lon=h["lon"], lat=h["lat"]) for h in rivals[:4]])
        return dict(place=found, status="matched", method="administrative name")

    # -- statistics ----------------------------------------------------------------------------
    @property
    def _stats(self):
        return self._db("statistics", "statistics.sqlite")

    def indicators(self, level=None):
        db = self._stats
        return [dict(r) for r in db.execute("SELECT * FROM indicator" + (" WHERE level=?" if level else "") + " ORDER BY topic,name", (level,) if level else ())] if db else []

    def periods(self, indicator):
        db = self._stats
        return [dict(period=r[0], n=r[1]) for r in db.execute("SELECT period,count(*) FROM value WHERE indicator=? GROUP BY 1 ORDER BY 1", (indicator,))] if db else []

    def values(self, indicator, period=None):
        """One period for every place. Without a period: the latest one that covers most places."""
        db = self._stats
        if not db:
            return None
        meta = db.execute("SELECT * FROM indicator WHERE id=?", (indicator,)).fetchone()
        if not meta:
            return None
        ps = self.periods(indicator)
        if not period:
            top = max(p["n"] for p in ps)
            period = [p["period"] for p in ps if p["n"] >= .8 * top][-1]
        rows = db.execute("SELECT place,value,moe FROM value WHERE indicator=? AND period=?", (indicator, period)).fetchall()
        return dict(indicator=dict(meta), period=period, periods=ps, values={r[0]: r[1] for r in rows}, moe={r[0]: r[2] for r in rows if r[2] is not None})

    def series(self, place, indicators):
        db = self._stats
        return {i: [list(r) for r in db.execute("SELECT period,value FROM value WHERE place=? AND indicator=? ORDER BY period", (place, i))] for i in indicators} if db else {}

    def profile(self, place):
        """The latest value of every indicator held for a place, each with its own period."""
        db = self._stats
        return [dict(r) for r in db.execute("""SELECT i.id,i.name,i.unit,i.topic,i.form,i.source,v.period,v.value,v.moe FROM indicator i JOIN value v ON v.indicator=i.id
            WHERE v.place=? AND v.period=(SELECT max(period) FROM value WHERE indicator=i.id AND place=v.place) ORDER BY i.topic,i.name""", (place,))] if db else []

    # -- geo.query/1 over indexed feature tables ------------------------------------------------
    def table(self, dataset):
        d = self.dataset(dataset) or {}
        f = next((f for f in d.get("files", []) if f["role"] == "features"), None)
        return self._db(dataset, f["name"]) if f else None

    def fields(self, dataset):
        db = self.table(dataset)
        return [dict(r) for r in db.execute("SELECT name,label,unit,type,basis,note FROM field ORDER BY position")] if db else []

    def query(self, q):
        """{dataset, where:[[field,op,value]], bbox, polygon, order, limit, offset, fields, group, sum:[fields]}"""
        db = self.table(q["dataset"])
        if not db:
            raise ValueError("This dataset has no feature table on this computer")
        known = {f["name"]: f for f in self.fields(q["dataset"])}
        def name(f):
            if f not in known and f != "id":
                raise ValueError("Unknown field: " + str(f)[:60])
            return "f." + f
        where, args = [], []
        for term in q.get("where") or []:
            f, op, value = term
            if op == "in":
                if not isinstance(value, list) or not 0 < len(value) <= 50:
                    raise ValueError("Choose 1 to 50 values")
                where.append(name(f) + " IN (" + ",".join("?" * len(value)) + ")")
                args += value
            elif op == "between":
                where.append(name(f) + " BETWEEN ? AND ?")
                args += [value[0], value[1]]
            elif op in ("missing", "present"):
                where.append(name(f) + (" IS NULL" if op == "missing" else " IS NOT NULL"))
            elif op == "contains":
                where.append("instr(upper(" + name(f) + "),upper(?))>0")
                args.append(str(value))
            elif op in OPS:
                if isinstance(value, bool):
                    value = int(value)
                if not isinstance(value, (int, float, str)):
                    raise ValueError("Give a number or text")
                where.append(name(f) + OPS[op] + "?")
                args.append(value)
            else:
                raise ValueError("Unknown comparison: " + str(op)[:20])
        rings, box = None, q.get("bbox")
        if q.get("polygon"):
            rings = q["polygon"]
            if not 0 < sum(map(len, rings)) <= 2000:
                raise ValueError("Draw an area with at most 2,000 points")
            xs, ys = [p[0] for r in rings for p in r], [p[1] for r in rings for p in r]
            box = [min(xs), min(ys), max(xs), max(ys)]
        source = "feature f"
        if box:
            w, s, e, n = map(float, box)
            if rings:
                db.create_function("in_area", 2, lambda x, y: int(x is not None and inside(x, y, rings)), deterministic=True)
                where += ["f.lon BETWEEN ? AND ?", "f.lat BETWEEN ? AND ?", "in_area(f.lon,f.lat)"]
                args += [w, e, s, n]
            else:
                where += ["f.lon BETWEEN ? AND ?", "f.lat BETWEEN ? AND ?"]
                args += [w, e, s, n]
            # The spatial index pays off for small areas; a county-wide box is faster as a scan.
            whole = db.execute("SELECT min(w),min(s),max(e),max(n) FROM feature_rtree").fetchone() if (e - w) * (n - s) < .02 else None
            if whole:
                source = "feature_rtree t CROSS JOIN feature f ON f.id=t.id"
                where += ["t.w<=?", "t.e>=?", "t.s<=?", "t.n>=?"]
                args += [e, w, n, s]
        cond = " WHERE " + (" AND ".join(where) or "1")
        sums = [f for f in q.get("sum") or [] if name(f)]
        head = db.execute("SELECT count(*)" + "".join(f",sum(f.{f}),count(f.{f})" for f in sums) + " FROM " + source + cond, args).fetchone()
        out = dict(schema=QUERY, total=head[0], sums={f: dict(sum=head[1 + 2 * i], n=head[2 + 2 * i]) for i, f in enumerate(sums)})
        if q.get("group"):
            g = name(q["group"])
            out["groups"] = [dict(value=r[0], n=r[1]) for r in db.execute(f"SELECT {g},count(*) FROM {source}{cond} GROUP BY 1 ORDER BY 2 DESC LIMIT 60", args)]
        limit = min(max(int(q.get("limit", 50)), 0), 5000)
        if limit:
            cols = ",".join(["f.id", "f.lon", "f.lat", *[name(f) for f in q.get("fields") or [] if f not in ("id",)]])
            order = q.get("order") or "id"
            desc = order.startswith("-")
            key = name(order.lstrip("-"))
            out["items"] = [dict(r) for r in db.execute(f"SELECT {cols} FROM {source}{cond} ORDER BY {key} IS NULL,{key}{' DESC' if desc else ''},f.id LIMIT ? OFFSET ?", [*args, limit, max(int(q.get("offset", 0)), 0)])]
        return out

    def feature(self, dataset, key):
        """One feature with every field, its definitions and its related records."""
        db = self.table(dataset)
        if not db:
            return None
        meta = dict(db.execute("SELECT key,value FROM meta").fetchall())
        r = db.execute(f"SELECT * FROM feature WHERE id=?" if isinstance(key, int) else f"SELECT * FROM feature WHERE {meta['id']}=? ORDER BY acres DESC", (key,)).fetchone()
        if not r:
            return None
        out = dict(item=dict(r), fields=self.fields(dataset), related={})
        tables = {t[0] for t in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "sale" in tables:
            out["related"]["sales"] = [dict(x) for x in db.execute("SELECT * FROM sale WHERE parcel=? ORDER BY date DESC LIMIT 20", (r["parcel"],))]
        if "parcel_soil" in tables:
            out["related"]["soils"] = [dict(x) for x in db.execute("SELECT s.share,u.* FROM parcel_soil s JOIN soil_unit u ON u.mukey=s.mukey WHERE s.id=? ORDER BY s.share DESC", (r["id"],))]
        return out

    def near(self, dataset, lon, lat, layer="well", limit=5, km=8):
        """Closest point records (measured wells) with their distance. Nothing is interpolated."""
        d = self.dataset(dataset) or {}
        f = next((f for f in d.get("files", []) if f["role"] == "points"), None)
        db = self._db(dataset, f["name"]) if f else None
        if not db:
            return []
        dy = km / 110.57
        dx = km / (111.32 * max(.1, math.cos(math.radians(lat))))
        rows = [dict(r) for r in db.execute("SELECT * FROM point WHERE layer=? AND id IN (SELECT id FROM point_rtree WHERE x0>=? AND x1<=? AND y0>=? AND y1<=?)",
                                            (layer, lon - dx, lon + dx, lat - dy, lat + dy))]
        for r in rows:
            r.update(json.loads(r.pop("props")))
            r["km"] = round(kilometres((lon, lat), (r["lon"], r["lat"])), 2)
        return sorted((r for r in rows if r["km"] <= km), key=lambda r: r["km"])[:limit]
