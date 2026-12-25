from pathlib import Path
from tempfile import TemporaryDirectory
import base64
import copy
import unittest

from tests.test_geo import library
from vox import geo, journey, language, service, store

# The smallest JPEG that opens: one grey pixel. Padded so that it passes the size floor.
JPEG = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkICQkKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/yQALCAABAAEBAREA/8wABgAQEAX/2gAIAQEAAD8A0s8g/9k=") + b"\0" * 2100


def package(picture):
    span = lambda a, b: {"from": a, "to": b}
    return dict(schema="vox.journey/1", origin="test",
        evidence=dict(src=dict(url="https://example.org/harbours", title="Harbours of the Narrow Sea", publisher="Example Press", kind="scholarly work", language="English", published="2020", accessed="2026-01-02")),
        plates=dict(quay=dict(title="The quay at Alvia", creator="Unknown engraver", made="1750", depicts="An invented harbour as imagined three centuries later.", nature="later representation",
                              gap="Engraved about 300 years after the scene. Kept because no earlier view exists.", licence="Public domain", credit="Example Library", page="https://example.org/quay", file=str(picture), t="1450")),
        journeys=dict(narrow=dict(title="The Narrow Sea", question="Why did Alvia outgrow Borea?", standfirst="An invented journey for testing.", author="A test", written="2026-01-02",
            view=dict(center=[10, 40], zoom=4), relief=True, layers=[dict(id="rivers", opacity=.5)], plate="quay", plates=["quay"], measures=["harbour"],
            periods=[dict(id="early", label="Early", note="Before the canal.", **span(1000, 1299)), dict(id="late", label="Late", note="After it.", **span(1300, 1500))],
            places=dict(
                alvia=dict(name="Alvia", native="Ἀλβία", lang="grc", modern="Alvia, Nowhere", lon=10, lat=40, kind="port", role="The larger harbour.", evidence=["src"], plates=["quay"], measures=["harbour"], **span(1000, 1500),
                           pop=[dict(t="1200", v=8000, lo=5000, hi=12000, basis="estimate", by="Example 2020", ref="src"), dict(t="1400", v=20000, basis="register", by="hearth tax of 1400"), dict(t="1450", v=40000, basis="claim", by="a visiting envoy")],
                           passages=[dict(lang="la", original="Alvia portus est.", english="Alvia is a harbour.", translator="A test", author="An envoy", work="Letters", date="1450", ref="src")]),
                borea=dict(name="Borea", modern="Borea, Nowhere", lon=12, lat=41, kind="city", role="The older town.", evidence=["src"], **span(1000, 1299))),
            routes=[dict(id="crossing", name="The crossing", kind="sea", stops=["alvia", "borea"], path=[[10, 40], [11, 40.2], [12, 41]], length_km=210, days=3, certainty="schematic", note="Sailed in summer.", evidence=["src"], **span(1000, 1500))],
            events=[dict(t="1300", title="The canal opens", text="Barges reach Alvia.", place="alvia", kind="building", evidence=["src"], plate="quay"),
                    dict(t="-50", title="A first mention", text="An early geographer names the sea.", kind="ideas", evidence=["src"])])))


def culture():
    return dict(schema="vox.culture/1", origin="test", apply=True,
        evidence=dict(src=dict(url="https://example.org/harbours", title="Harbours of the Narrow Sea", publisher="Example Press", kind="scholarly work", language="English", published="2020", accessed="2026-01-02")),
        measures=dict(harbour=dict(kind="economic", title="Ships entering Alvia", unit="ships a year", definition="Invented.", caveat="Invented.", says="It rose.", evidence=["src"], scale="log", marks=[dict(t="1300", label="canal")],
                                   series=[dict(label="Alvia", points=[dict(t="-50", v=10, basis="claim", by="a geographer"), dict(t="900", v=40, lo=20, hi=80, basis="estimate", by="Example 2020"), dict(t="1400", v=900, basis="register")])])),
        essays=dict(sea=dict(kind="essay", title="The Narrow Sea", standfirst="Invented.", author="A test", written="2026-01-02", evidence=["src"], uncertainties=["All of it."], body="A harbour.[^src]\n\n[[plate:quay]]\n\nSee [[plate:quay|the quay]] and [[m:harbour]].")))


class Journeys(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        lib = self.home / "lib"
        lib.mkdir()
        old = geo.LIB
        geo.LIB = library(lib)
        self.addCleanup(lambda: setattr(geo, "LIB", old))
        self.addCleanup(lambda opened=geo.LIB: opened.close())
        store.initialize(self.home, seed=False)
        self.db = store.connect(self.home)
        self.addCleanup(self.db.close)
        self.picture = self.home / "quay.jpg"
        self.picture.write_bytes(JPEG)
        self.pack = package(self.picture)

    def send(self, pack, apply=False):
        with self.db:
            return service.write(self.db, "toolbot", dict(tool="journey-import", input=dict(copy.deepcopy(pack), apply=apply)), self.home)

    def get(self, name, **a):
        return service.read(self.db, name, a, self.home)

    def load(self):
        plates = dict(self.pack, journeys={})
        self.assertTrue(self.send(plates, True)["saved"])
        with self.db:
            self.assertTrue(language.write(self.db, "lang-import", culture())["saved"])
        return self.send(self.pack, True)

    def refused(self, change, words):
        pack = copy.deepcopy(self.pack)
        change(pack)
        with self.assertRaises(ValueError) as caught:
            self.send(pack, True)
        self.assertIn(words, str(caught.exception))

    def test_schema_is_additive(self):
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone()[0], 13)
        self.assertIn("journey", store.WIDGETS)

    def test_preview_saves_nothing(self):
        self.send(dict(self.pack, journeys={}), True)
        with self.db:
            language.write(self.db, "lang-import", culture())
        r = self.send(self.pack)
        self.assertFalse(r["saved"])
        self.assertEqual(r["problems"], [])
        self.assertEqual(self.get("journeys")["items"], [])

    def test_import_and_read(self):
        r = self.load()
        self.assertEqual((r["journeys added"], r["problems"]), (1, []))
        self.assertTrue((self.home / "media" / "plates" / "quay.jpg").is_file())
        j = self.get("journey", id="narrow")
        self.assertEqual(j["places"]["alvia"]["pop"][0]["basis"], "estimate")
        self.assertEqual(j["names"]["plate:quay"]["nature"], "later representation")
        self.assertEqual(j["names"]["m:harbour"]["title"], "Ships entering Alvia")
        self.assertIn("src", j["evidence"])
        self.assertEqual(self.get("journeys")["items"][0]["span"], [1000, 1500])
        self.assertEqual([p["id"] for p in self.get("plates", id="narrow")["items"]], ["quay"])
        # An essay shows a plate and names it.
        e = self.get("lang-essay", id="sea")
        self.assertEqual(e["names"]["plate:quay"]["title"], "The quay at Alvia")
        # Importing again updates in place and keeps the picture.
        again = dict(self.pack, plates=dict(quay={k: v for k, v in self.pack["plates"]["quay"].items() if k != "file"}))
        self.assertEqual(self.send(again, True)["journeys updated"], 1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM journey").fetchone()[0], 1)

    def test_other_instruments_ignore_journey_links(self):
        self.load()
        # A figure named by a journey still lists only essays, words and figures as discussing it.
        self.assertTrue(all(x["title"] for x in self.get("lang-measure", id="harbour")["usedBy"]))
        # A person named by a journey can still be looked up by the language instrument.
        self.db.execute("INSERT INTO culture_link VALUES('journey','narrow','bio','ent_nobody')")
        found, _ = language._select(self.db, dict(related="ent_nobody"))
        self.assertNotIn("journey", found)

    def test_historical_figures_keep_their_basis(self):
        self.load()
        m = self.get("lang-measure", id="harbour")
        self.assertEqual((m["scale"], m["series"][0]["points"][0]["t"], m["series"][0]["points"][1]["lo"]), ("log", "-50", 20))

    def test_refusals(self):
        self.send(dict(self.pack, journeys={}), True)
        with self.db:
            language.write(self.db, "lang-import", culture())
        j = lambda p: p["journeys"]["narrow"]
        self.refused(lambda p: p["plates"]["quay"].update(licence="All rights reserved"), "openly licensed")
        self.refused(lambda p: p["plates"]["quay"].pop("gap"), "how much later")
        self.refused(lambda p: p["plates"]["quay"].update(nature="painting"), "what kind of image")
        self.refused(lambda p: j(p)["places"]["alvia"]["pop"][0].pop("by"), "name who made the estimate")
        self.refused(lambda p: j(p)["places"]["alvia"]["pop"][0].update(basis="guess"), "census, a register")
        self.refused(lambda p: j(p)["places"]["alvia"]["pop"][0].update(lo=9000), "range holds")
        self.refused(lambda p: j(p)["places"]["borea"].pop("evidence"), "Cite the evidence for place borea")
        self.refused(lambda p: j(p)["routes"][0].update(certainty="exact"), "documented, surveyed or schematic")
        self.refused(lambda p: j(p)["routes"][0].update(stops=["alvia", "nowhere"]), "unknown place")
        self.refused(lambda p: j(p)["events"][0].update(evidence=["missing"]), "Unresolved evidence")
        self.refused(lambda p: j(p)["places"]["alvia"]["passages"][0].pop("translator"), "name the translator")
        self.refused(lambda p: j(p)["places"]["alvia"].update(people=["nobody"]), "links to missing bio:nobody")
        self.refused(lambda p: j(p)["places"]["alvia"].update(lat=140), "give its position")
        self.assertEqual(self.get("journeys")["items"], [])

    def test_picture_must_be_a_jpeg(self):
        bad = self.home / "bad.jpg"
        bad.write_bytes(b"GIF89a" + b"\0" * 3000)
        pack = dict(self.pack, journeys={})
        pack["plates"] = dict(quay=dict(self.pack["plates"]["quay"], file=str(bad)))
        with self.assertRaises(ValueError):
            self.send(pack, True)
        self.assertFalse((self.home / "media" / "plates" / "quay.jpg").exists())

    def test_study_widget(self):
        self.load()
        with self.db:
            doc = store.save_study(self.db, dict(name="Narrow Sea", widgets=[dict(type="journey", journey="narrow", view="map"), dict(type="journey", journey="narrow", view="timeline")]), new=True)
        self.assertEqual(self.get("journey", id="narrow")["studies"], [dict(id=doc["id"], name="Narrow Sea")])
        with self.assertRaises(ValueError):
            with self.db:
                store.save_study(self.db, dict(name="Bad", widgets=[dict(type="journey", journey="narrow", view="globe")]), new=True)

    def test_years(self):
        self.assertEqual([journey.year(t) for t in ("-150", "742", "1453-05-29")], [-150, 742, 1453])


if __name__ == "__main__":
    unittest.main()
