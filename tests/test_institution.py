from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import json
import unittest

from tests.test_geo import library
from vox import geo, institution, service, store

ROOT = Path(__file__).resolve().parents[1]


class Institutions(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        (self.home / "lib").mkdir()
        old, geo.LIB = geo.LIB, library(self.home / "lib")
        self.addCleanup(lambda: setattr(geo, "LIB", old))
        self.addCleanup(lambda opened=geo.LIB: opened.close())
        store.initialize(self.home, seed=False)
        self.db = store.connect(self.home)
        self.addCleanup(self.db.close)
        for op, name in (("journey-import", "journey"), ("econ-import", "economy"), ("atlas-import", "atlas")):
            with self.db:
                service.write(self.db, op, dict(json.loads((ROOT / f"sample/{name}.json").read_text("utf8")), apply=True), self.home)
        self.pack = json.loads((ROOT / "sample/institution.json").read_text("utf8"))
        self.council = self.pack["institutions"]["sample-council"]

    def send(self, pack=None, apply=True):
        with self.db:
            return service.write(self.db, "inst-import", dict(pack or self.pack, apply=apply), self.home)

    def get(self, name, **a):
        return service.read(self.db, name, a, self.home)

    def count(self, table):
        return self.db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

    def refused(self, change, message):
        p = copy.deepcopy(self.pack)
        change(p["institutions"]["sample-council"])
        r = self.send(p, False)
        self.assertTrue(any(message in x for x in r["problems"]), r["problems"])
        before = [self.count(t) for t in ("institution", "entity", "evidence")]
        with self.assertRaises(ValueError):
            self.send(p)
        self.assertEqual([self.count(t) for t in ("institution", "entity", "evidence")], before)

    def test_preview_saves_nothing_and_import_repeats(self):
        people = self.count("entity")
        r = self.send(apply=False)
        self.assertEqual((r["problems"], r["saved"], r["institutions added"]), ([], False, 2))
        self.assertEqual((self.count("institution"), self.count("entity")), (0, people))
        self.assertTrue(any("not matched" in w for w in r["warnings"]))
        self.send()
        first = [self.count(t) for t in ("entity", "institution_tie", "institution_tenure", "institution_area", "institution_trait", "evidence")]
        self.assertEqual(self.send()["institutions updated"], 2)
        self.assertEqual([self.count(t) for t in ("entity", "institution_tie", "institution_tenure", "institution_area", "institution_trait", "evidence")], first)

    def test_contract_refuses(self):
        self.refused(lambda d: d["powers"][0].update(evidence=[]), "cite the evidence")
        self.refused(lambda d: d["powers"][0].update(basis="obvious"), "on what basis")
        self.refused(lambda d: d["powers"][0].update(dimension="total"), "one dimension")
        self.refused(lambda d: d["powers"][0].update(part="admiral"), "Unknown part")
        self.refused(lambda d: d["traits"][0].update(value="powerful"), "Unknown characteristic")
        self.refused(lambda d: d["ties"][0].update(kind="dominates"), "unknown relation")
        self.refused(lambda d: d["ties"][3].update(b="nobody"), "Unknown record")
        self.refused(lambda d: d["ties"].append(dict(a="sample.crown", kind="opposes", b="sample-guild", basis="law", evidence=["charter"])), "one end is this institution")
        self.refused(lambda d: d["tenures"][0].update(person="sample.crown"), "unknown person")
        self.refused(lambda d: d["tenures"][0].update({"from": 1310, "to": 1290}), "ends before it begins")
        self.refused(lambda d: d["areas"][0].update(mode="influences"), "what it does there")
        self.refused(lambda d: d["areas"][0].update(where={"journey": "narrow-sea|atlantis"}), "Unknown journey place")
        self.refused(lambda d: d["numbers"][0].update(fact="nothing"), "Unknown observation")
        self.refused(lambda d: d.update(events=["narrow-sea|9"]), "Unknown atlas event")
        self.refused(lambda d: d.update(limits=""), "Supply limits")
        self.refused(lambda d: d["powers"][2].update(text=""), "Supply text")

    def test_dossier_and_one_moment(self):
        self.send()
        d = self.get("inst-dossier", id="sample-council")
        self.assertEqual((len(d["parts"]), len(d["ties"]), [t["name"] for t in d["tenures"]]), (2, 4, ["Mira of Alvia", "Oren of Borea"]))
        self.assertEqual(d["figures"][0]["kind"], "fact")
        self.assertEqual(d["chronology"][0]["title"], "The canal opens")
        self.assertEqual({t["b_part"] for t in d["ties"] if t["kind"] == "appoints"}, {"Harbour reeve"})
        early = self.get("inst-dossier", id=d["entity"], year="1215")
        self.assertEqual((list(early["parts"]), early["tenures"]), (["twelve"], []))
        self.assertEqual([t["value"] for t in early["traits"] if t["lens"] == "leadership"], ["elected"])

    def test_finding(self):
        self.send()
        names = lambda **a: [x["id"] for x in self.get("inst", **a)["items"]]
        self.assertEqual(names(), ["sample-council", "sample-guild"])
        self.assertEqual(names(order="networked"), ["sample-guild"])
        self.assertEqual(names(year="1215"), ["sample-council"])
        self.assertEqual(names(leadership="coopted", year="1215"), [])
        self.assertEqual(names(q="reeve"), ["sample-council"])
        self.assertEqual(names(q="consilium"), ["sample-council"])
        # What is only looked for and not found is not a power.
        self.assertEqual(names(dimension="social"), [])
        with self.assertRaises(ValueError):
            names(order="powerful")

    def test_network_is_bounded_and_dated(self):
        self.send()
        n = self.get("inst-network", id="sample-council")
        self.assertEqual(({x["name"] for x in n["nodes"]}, n["hidden"]), ({"Harbour Council of Alvia", "The Crown of Alvia", "Weighers of Borea"}, 0))
        self.assertEqual(len(self.get("inst-network", id="sample-council", year="1220")["nodes"]), 2)
        self.assertEqual({e["kind"] for e in self.get("inst-network", id="sample-council", kinds="outside")["edges"]}, {"competes"})
        self.assertEqual(len(self.get("inst-network", id="sample-council", people="1", depth="2")["nodes"]), 5)
        p = self.get("inst-path", a="sample.crown", b="sample-guild")
        self.assertEqual([s["name"] for s in p["steps"]], ["The Crown of Alvia", "Harbour Council of Alvia", "Weighers of Borea"])
        self.assertTrue(p["apart"])

    def test_people_keep_one_identity(self):
        self.send()
        oren = self.db.execute("SELECT id FROM entity WHERE name='Oren of Borea'").fetchone()[0]
        self.assertEqual([x["name"] for x in self.get("inst-people")["items"]], ["Oren of Borea"])
        self.assertEqual(self.get("inst-holders", year="1300")["silent"], [])
        self.assertEqual({x["name"] for x in self.get("inst-holders", year="1300")["items"]}, {"Mira of Alvia", "Oren of Borea"})
        bio = self.get("kb-entity", id=oren)["institutions"]
        self.assertEqual((bio["kind"], len(bio["tenures"])), ("person", 2))
        crown = self.db.execute("SELECT entity FROM entity_key WHERE scheme='knowledge' AND key='sample.crown'").fetchone()[0]
        self.assertEqual(self.get("kb-entity", id=crown)["institutions"]["ties"][0]["label"], "Created or chartered")
        self.assertEqual(self.get("atlas-node", id="person:" + oren)["institutions"][0]["id"], "sample-council")

    def test_existing_record_is_reused_and_left_alone(self):
        with self.db:
            service.write(self.db, "kb-entity-save", dict(kind="institution", name="Harbour Council", role="Old record", summary="Kept."), self.home)
        held = self.db.execute("SELECT id,* FROM entity WHERE name='Harbour Council'").fetchone()
        self.council["same_as"] = held["id"]
        self.send()
        self.assertEqual(self.get("inst-dossier", id="sample-council")["entity"], held["id"])
        self.assertEqual(tuple(self.db.execute("SELECT id,* FROM entity WHERE id=?", (held["id"],)).fetchone()), tuple(held))

    def test_places(self):
        self.send()
        self.assertEqual({(p["name"], p["mode"]) for p in self.get("inst-places", year="1300")["items"]}, {("Alvia", "present"), ("Nowhere", "present")})
        self.assertEqual([p["name"] for p in self.get("inst-places", mode="claimed")["items"]], ["Borea"])
        self.assertIsNone([p for p in self.get("inst-places")["items"] if p["name"] == "Nowhere"][0]["lon"])
        self.assertEqual({x["id"] for x in self.get("atlas-node", id="site-alvia")["institutions"]}, {"sample-council"})

    def test_comparison_refuses_unlike_amounts(self):
        a, b = self.council, self.pack["institutions"]["sample-guild"]
        a["numbers"] = [dict(fact="alvia-wage", relation="own")]
        b["numbers"] = [dict(fact="borea-wage", relation="own")]
        self.send()
        c = self.get("inst-compare", ids="sample-council,sample-guild")
        fa, fb = self.get("econ-fact", id="alvia-wage"), self.get("econ-fact", id="borea-wage")
        same = (fa["unit"], fa["item"]) == (fb["unit"], fb["item"])
        self.assertEqual((len(c["numbers"]), len(c["refused"])), (1, 0) if same else (0, 1))
        self.assertEqual([x["shared"] for x in c["lenses"] if x["lens"] == "order"], [[]])
        self.assertEqual(c["direct"][0]["kind"], "competes")
        with self.assertRaises(ValueError):
            self.get("inst-compare", ids="sample-council")

    def test_other_applications_find_the_way_back(self):
        self.send()
        x = self.get("atlas-context", app="scriptorium", ref="canonen:Canon.1.2")["items"]
        self.assertIn(("inst:sample-council", True, "/#inst=sample-council"), [(i["node"], i["exact"], i["open"]) for i in x])

    def test_schema_describes_itself_and_tools_reach_it(self):
        self.send()
        s = self.get("inst-schema")
        self.assertEqual((s["holds"]["institutions"], s["holds"]["people"]), (2, 2))
        self.assertEqual(set(s["operations"]["read"]), set(institution.READS))
        self.assertIn("inst-dossier", self.get("toolbot")["read"])
        with self.db:
            r = service.write(self.db, "toolbot", dict(tool="inst", input=dict(q="weighers")), self.home)
        self.assertEqual(r["items"][0]["id"], "sample-guild")

    def test_widget_and_essay_link(self):
        self.send()
        w = dict(type="institution", inst="sample-council", view="structure", year="1300")
        with self.db:
            s = store.save_study(self.db, dict(name="Harbours", widgets=[w]), new=True)
        with self.db:
            pack = dict(schema="vox.culture/1", origin="sample", apply=True, evidence={}, essays={"harbour-note": dict(kind="essay", title="Harbour", standfirst="Invented.", body="See [[inst:sample-council]].", author="Sample", written="2026-12-26", uncertainties=["All of it."])})
            r = service.write(self.db, "lang-import", pack, self.home)
        self.assertEqual(r["problems"], [])
        d = self.get("inst-dossier", id="sample-council")
        self.assertEqual(([x["id"] for x in d["studies"]], [x["id"] for x in d["essays"]]), ([s["id"]], ["harbour-note"]))
        for bad in (dict(w, view="score"), dict(w, year="soon")):
            with self.assertRaises(ValueError), self.db:
                store.save_study(self.db, dict(name="Bad", widgets=[bad]), new=True)

    def test_earlier_library_opens(self):
        with TemporaryDirectory() as tmp:
            store.initialize(Path(tmp), seed=False, target=13)
            store.initialize(Path(tmp), seed=False)
            db = store.connect(Path(tmp))
            try:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 14)
                self.assertEqual(db.execute("SELECT count(*) FROM institution").fetchone()[0], 0)
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
