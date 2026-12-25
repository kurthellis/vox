from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import json
import sqlite3
import unittest

from vox import geo, server, service
from vox.geolibrary import Library, fold
from vox.store import connect, initialize, save_study, studies

# id, name, other names, kind, country, parent, lon, lat, w, s, e, n, population
PLACES = [
    ("iso:AAA", "Alvia", "Republic of Alvia", "country", "AAA", None, 10, 10, 5, 5, 15, 15, None),
    ("iso:BBB", "Borea", "", "country", "BBB", None, 30, 10, 25, 5, 35, 15, None),
    ("iso:AA-N", "North Province", "", "adm1", "AAA", "iso:AAA", 10, 12, 5, 10, 15, 15, None),
    ("iso:AA-S", "South Province", "", "adm1", "AAA", "iso:AAA", 10, 7, 5, 5, 15, 10, None),
    ("gn:1", "Kesta", "Kesta City", "city", "AAA", "iso:AA-N", 11, 12, 11, 12, 11, 12, 90000),
    ("gn:2", "Twin", "", "city", "AAA", "iso:AA-N", 6, 14, 6, 14, 6, 14, 1000),
    ("gn:3", "Twin", "", "city", "AAA", "iso:AA-S", 14, 6, 14, 6, 14, 6, 900),
    ("gn:4", "Norrby", "", "city", "BBB", "iso:BBB", 30, 11, 30, 11, 30, 11, 5000)]


def library(root):
    """A small invented library with the same shape as the shared one."""
    root = Path(root)
    with closing(sqlite3.connect(root / "gazetteer.sqlite")) as db, db:
        db.executescript("""CREATE TABLE place(id TEXT PRIMARY KEY,name TEXT NOT NULL,alt TEXT,kind TEXT NOT NULL,country TEXT,parent TEXT,lon REAL,lat REAL,
          w REAL,s REAL,e REAL,n REAL,population INTEGER,area_km2 REAL,source TEXT,source_id TEXT,codes TEXT) WITHOUT ROWID;
          CREATE TABLE fold(key TEXT NOT NULL,id TEXT NOT NULL,PRIMARY KEY(key,id)) WITHOUT ROWID;
          CREATE VIRTUAL TABLE place_fts USING fts5(id UNINDEXED,name,alt,tokenize="unicode61 remove_diacritics 2",prefix='2 3 4');""")
        for p in PLACES:
            db.execute("INSERT INTO place VALUES(" + ",".join("?" * 17) + ")", (*p, None, "Fixture", p[0], "{}"))
            db.execute("INSERT INTO place_fts VALUES(?,?,?)", p[:3])
            db.executemany("INSERT OR IGNORE INTO fold VALUES(?,?)", {(fold(x), p[0]) for x in [p[1], *p[2].split("; ")] if fold(x)})
    with closing(sqlite3.connect(root / "land.sqlite")) as db, db:
        db.executescript("""CREATE TABLE feature(id INTEGER PRIMARY KEY,parcel TEXT,acres REAL,group_name TEXT,flood REAL,lon REAL,lat REAL,w REAL,s REAL,e REAL,n REAL);
          CREATE VIRTUAL TABLE feature_rtree USING rtree(id,w,e,s,n);
          CREATE TABLE field(position INTEGER,name TEXT,label TEXT,unit TEXT,type TEXT,basis TEXT,note TEXT);
          CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT); INSERT INTO meta VALUES('id','parcel');""")
        db.executemany("INSERT INTO field VALUES(?,?,?,?,?,?,?)", [(i, *f, "") for i, f in enumerate([
            ("parcel", "Parcel", "", "text", "recorded"), ("acres", "Acres", "acres", "number", "computed"),
            ("group_name", "Use", "", "text", "recorded"), ("flood", "Flood zone", "%", "number", "screening")])])
        for i in range(1, 11):
            x, y = 10 + i / 1000, 12 + i / 1000
            db.execute("INSERT INTO feature VALUES(?,?,?,?,?,?,?,?,?,?,?)", (i, "P%d" % i, i / 2, "Farm" if i % 2 else "Home", None if i == 10 else i * 10, x, y, x - 2e-4, y - 2e-4, x + 2e-4, y + 2e-4))
        db.execute("INSERT INTO feature_rtree SELECT id,w,e,s,n FROM feature")
    (root / "tiles.pmtiles").write_bytes(bytes(range(256)) * 8)
    (root / "secret.txt").write_text("not catalogued")
    def entry(id, *files):
        return dict(id=id, title=id, description="", categories=["Test"], tags=[], capabilities=["map"], status="local", layers=[],
                    coverage=dict(name="Test", bbox=[5, 5, 35, 15]), size=dict(stored=1, original=1), files=[dict(name=n, path=n, role=r) for n, r in files])
    (root / "catalog.json").write_text(json.dumps(dict(schema="esl.geo-catalog/1", version="t1", datasets=[
        entry("gazetteer", ("gazetteer.sqlite", "places")), entry("test-land", ("land.sqlite", "features")), entry("test-tiles", ("tiles.pmtiles", "tiles"))])))
    return Library(root)


def package():
    """Invented people and one invented school, placed in the invented countries above."""
    place = lambda role, path, level="Metropolitan": [dict(role=role, path=path, level=level, status="Confirmed")]
    e = [dict(ref="a")]
    return dict(schema="vox.knowledge/1", origin="test", apply=True,
        evidence=dict(a=dict(url="https://example.org/a", title="A", kind="official biography")),
        entities=dict(ana=dict(kind="person", name="Ana Test", country="Alvia"), bo=dict(kind="person", name="Bo Test", country="Borea"),
                      cy=dict(kind="person", name="Cy Test", country="Alvia"), uni=dict(kind="institution", name="Norrby School", country="Borea")),
        claims=[dict(subject="ana", predicate="born", value="Born in Kesta.", certainty="documented", evidence=e, places=place("birthplace", "Alvia > North Province > Kesta")),
                dict(subject="ana", predicate="studied_at", object="uni", certainty="documented", evidence=e),
                dict(subject="bo", predicate="born", value="Born in Alvia.", certainty="documented", evidence=e, places=place("birthplace", "Alvia", "National")),
                dict(subject="uni", predicate="located_in", value="Norrby.", certainty="documented", evidence=e, places=place("seat", "Borea > Norrby"))])


class GeographyTests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root, self.home = Path(d.name) / "library", Path(d.name) / "home"
        self.root.mkdir()
        before, geo.LIB = geo.LIB, library(self.root)
        self.addCleanup(setattr, geo, "LIB", before)
        self.addCleanup(lambda lib=geo.LIB: lib.close())
        initialize(self.home)
        self.db = connect(self.home)
        self.addCleanup(self.db.close)

    def get(self, name, **args):
        return service.read(self.db, name, args, self.home)

    def send(self, name, data):
        with self.db:
            return service.write(self.db, name, data, self.home)

    def load(self):
        self.send("kb-import", package())

    def names(self, **q):
        return {x["name"] for x in self.get("kb-entities", **q)["items"]}

    def test_a_region_and_an_area_filter_every_instrument(self):
        self.load()
        self.assertEqual(self.names(region="iso:AA-N"), {"Ana Test"})
        self.assertEqual(self.names(region="iso:AAA", kind="person"), {"Ana Test", "Bo Test", "Cy Test"})
        self.assertEqual(self.get("kb-quant", region="iso:AA-N", by="country")["population"], 1)
        # Bo is recorded for the whole country only. That is not a position, so a drawn area never contains Bo.
        self.assertEqual(self.names(area="5 5,15 5,15 15,5 15"), {"Ana Test"})
        self.assertEqual(self.names(area="25 5,35 5,35 15,25 15"), {"Norrby School"})
        self.assertEqual(self.names(area="1 1,2 1,2 2"), set())
        with self.assertRaises(ValueError):
            self.get("kb-entities", area="1 1,2 2")

    def test_associations_keep_their_kind_and_their_precision(self):
        self.load()
        r = self.get("geo-associations", kind="person")
        got = {(x["name"], x["role"]): x for x in r["items"]}
        self.assertTrue(got["Ana Test", "birthplace"]["precise"])
        self.assertFalse(got["Bo Test", "birthplace"]["precise"])
        studied = got["Ana Test", "education"]
        self.assertEqual((studied["via_name"], studied["place"]), ("Norrby School", "gn:4"))
        self.assertNotIn(("Ana Test", "residence"), got)
        self.assertTrue(r["without"] >= 1 and r["placed"] + r["without"] == r["total"])      # Cy has no place and is counted as such.
        self.assertNotIn("Cy Test", {x["name"] for x in r["items"]})
        self.assertEqual({x["role"] for x in self.get("geo-associations", roles="seat")["items"]}, {"seat"})
        pair = [p for p in self.get("geo-links", between="Alvia|Borea")["items"] if {p["a"], p["b"]} == {"Alvia", "Borea"}][0]
        self.assertEqual((pair["n"], pair["kinds"]), (1, {"Studied at": 1}))

    def test_an_ambiguous_name_is_a_candidate_and_the_owner_decides(self):
        lib = geo.LIB
        self.assertEqual(lib.resolve(["Alvia", "Twin"])["status"], "candidate")
        self.assertEqual(lib.resolve(["Alvia", "South Province", "Twin"])["place"]["id"], "gn:3")
        self.assertEqual(lib.resolve(["Alvia", "Nowhere"])["status"], "partial")
        self.assertIsNone(lib.resolve(["Atlantis"]))
        self.load()
        path = "Alvia > North Province > Kesta"
        self.send("geo-link", dict(path=path, place="gn:2"))
        geo.link(self.db)
        self.assertEqual(self.db.execute("SELECT place,status FROM place_link WHERE path=?", (path,)).fetchone()[:], ("gn:2", "owner"))
        self.assertEqual(self.names(region="gn:1"), set())

    def test_dossier_search_and_compare(self):
        self.load()
        self.assertEqual([p["id"] for p in self.get("geo-search", q="kest")["items"]], ["gn:1"])
        r = self.get("geo-place", id="gn:1")
        self.assertEqual([c["id"] for c in r["chain"]], ["gn:1", "iso:AA-N", "iso:AAA"])
        self.assertEqual([(g["role"], g["items"][0]["name"]) for g in r["knowledge"]["groups"]], [("birthplace", "Ana Test")])
        c = self.get("geo-compare", ids="iso:AAA,iso:BBB")
        self.assertEqual([x["country_records"] for x in c["items"]], [3 - 1, 2])

    def test_feature_queries_are_exact_and_missing_never_matches(self):
        q = lambda **k: self.send("geo-query", dict(dataset="test-land", **k))
        self.assertEqual(q(where=[["acres", ">=", 2.5]], sum=["acres"])["total"], 6)
        self.assertEqual(q(where=[["flood", "<=", 1000]])["total"], 9)
        self.assertEqual(q(where=[["group_name", "=", "Farm"]], group="group_name")["groups"], [dict(value="Farm", n=5)])
        self.assertEqual(q(polygon=[[[10, 12], [10.0035, 12], [10.0035, 12.01], [10, 12.01]]])["total"], 3)
        for bad in (dict(where=[["acres;drop", "=", 1]]), dict(where=[["acres", "like", 1]]), dict(order="nope"), dict(fields=["x"])):
            with self.assertRaises(ValueError):
                q(**bad)
        self.assertEqual(self.get("geo-feature", dataset="test-land", id="P3")["item"]["acres"], 1.5)

    def test_saved_maps_are_versioned_and_widgets_checked(self):
        doc = dict(schema="geo.map/1", view=dict(center=[10, 10], zoom=4), layers=[dict(id="x", opacity=.5)])
        m = self.send("geo-map-save", dict(name="One", document=doc))
        self.assertEqual(self.get("geo-map", id=m["id"])["document"], doc)
        self.assertEqual(self.send("geo-map-save", dict(name="Two", document=doc, id=m["id"], revision=1))["revision"], 2)
        with self.assertRaises(ValueError):
            self.send("geo-map-save", dict(name="Old", document=doc, id=m["id"], revision=1))
        for bad in ({}, dict(doc, view={}), dict(doc, layers=[dict(id="x", opacity=3)])):
            with self.assertRaises(ValueError):
                self.send("geo-map-save", dict(name="Bad", document=bad))
        study = self.send("study", dict(name="Maps", widgets=[dict(type="cartography", map=doc)]))
        self.assertEqual(next(s for s in studies(self.db) if s["id"] == study["id"])["widgets"][0]["map"], doc)
        with self.assertRaises(ValueError):
            self.send("study", dict(name="Maps", widgets=[dict(type="cartography", map=dict(schema="other"))]))
        self.send("geo-map-remove", dict(id=m["id"]))
        self.assertEqual(self.db.execute("SELECT count(*) FROM saved_map_history").fetchone()[0], 2)

    def test_everything_else_works_without_the_library(self):
        self.load()
        self.assertEqual(self.names(region="iso:AA-N"), {"Ana Test"})
        geo.LIB = Library(self.root / "absent")
        self.assertFalse(self.get("geo-catalog")["available"])
        self.assertEqual(self.get("geo-search", q="Kesta")["items"], [])
        self.assertIn("Ana Test", {x["name"] for x in self.get("geo-associations", kind="person")["items"]})
        self.assertEqual(self.names(region="iso:AA-N", kind="person"), {"Ana Test"})      # Stored links keep working.

    def test_upgrade_from_8_links_recorded_places_and_changes_nothing_else(self):
        home = self.home / "earlier"
        initialize(home, seed=False, target=8)
        with closing(connect(home)) as old, old:
            service.write(old, "study", dict(name="A", widgets=[dict(type="notes", body="private")], places=[dict(path="Alvia>North Province>Kesta", field="Subject", level="Metropolitan", status="Reported")]), home)
            count = lambda db: [db.execute("SELECT count(*) FROM " + t).fetchone()[0] for t in ("entity", "claim", "place_ref", "study", "revision")]
            before, docs = count(old), studies(old)
        initialize(home, seed=False)
        with closing(connect(home)) as new:
            self.assertEqual(new.execute("SELECT place FROM place_link").fetchall()[0][0], "gn:1")
            self.assertEqual((count(new), studies(new)), (before, docs))
            self.assertEqual(new.execute("PRAGMA user_version").fetchone()[0], 11)
        self.assertTrue(list((home / "backups").glob("*.sqlite3")))

    def test_byte_ranges(self):
        httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        httpd.home = self.home
        Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        def ask(path, method="GET", **h):
            with closing(HTTPConnection(*httpd.server_address)) as c:
                c.request(method, path, headers={k.replace("_", "-"): v for k, v in h.items()})
                r = c.getresponse()
                return r.status, dict(r.getheaders()), r.read()
        url, whole = "/geo/test-tiles/tiles.pmtiles", bytes(range(256)) * 8
        s, h, b = ask(url, Range="bytes=10-19")
        self.assertEqual((s, h["Content-Range"], b), (206, "bytes 10-19/2048", whole[10:20]))
        self.assertEqual(ask(url, Range="bytes=-6")[2], whole[-6:])
        self.assertEqual(ask(url, Range="bytes=2040-9999")[2], whole[2040:])
        self.assertEqual(ask(url, Range="bytes=5000-")[0], 416)
        self.assertEqual(ask(url, Range="bytes=0-9", If_Range='"old"')[::2], (200, whole))
        self.assertEqual(ask(url, If_None_Match=h["ETag"])[0], 304)
        self.assertEqual(ask(url, "HEAD")[2], b"")
        for bad in ("/geo/test-tiles/secret.txt", "/geo/test-tiles/..%2fsecret.txt", "/geo/none/tiles.pmtiles"):
            self.assertEqual(ask(bad)[0], 404)


if __name__ == "__main__":
    unittest.main()
