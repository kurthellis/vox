from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import json
import unittest

from tests.test_geo import library
from vox import economy, geo, journey, service, store

ROOT = Path(__file__).resolve().parents[1]


class Economy(unittest.TestCase):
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
        with self.db:
            service.write(self.db, "journey-import", dict(json.loads((ROOT / "sample/journey.json").read_text(encoding="utf8")), apply=True), self.home)
        self.pack = json.loads((ROOT / "sample/economy.json").read_text(encoding="utf8"))

    def send(self, pack=None, apply=True):
        with self.db:
            return service.write(self.db, "econ-import", dict(pack or self.pack, apply=apply), self.home)

    def get(self, name, **a):
        return service.read(self.db, name, a, self.home)

    def refused(self, change, message):
        p = copy.deepcopy(self.pack)
        change(p)
        r = self.send(p, False)
        self.assertTrue(any(message in x for x in r["problems"]), r["problems"])
        with self.assertRaises(ValueError):
            self.send(p)
        self.assertEqual(self.db.execute("SELECT count(*) FROM econ_fact").fetchone()[0], 0)

    def test_units(self):
        u = economy.units
        self.assertEqual(u("denarius / modius castrensis"), {"denarius": 1, "modius castrensis": -1})
        self.assertEqual(u("GJ / person / year"), {"GJ": 1, "person": -1, "year": -1})
        self.assertEqual(u("ton * mile / ton"), {"mile": 1})
        self.assertEqual(economy.shown({"kg": 1, "ha": -1}), "kg / ha")
        for bad in ("", "denarius per day!", "3 kg"):
            with self.assertRaises(ValueError):
                u(bad)

    def test_preview_then_import_twice(self):
        r = self.send(apply=False)
        self.assertEqual((r["problems"], r["saved"], r["facts added"]), ([], False, 6))
        self.assertEqual(self.db.execute("SELECT count(*) FROM econ_fact").fetchone()[0], 0)
        self.send()
        self.assertEqual(self.send()["facts updated"], 6)
        self.assertEqual(self.db.execute("SELECT count(*) FROM culture_evidence WHERE scope='fact'").fetchone()[0], 6)

    def test_working_is_shown_and_ranges_carried(self):
        self.send()
        d = self.get("econ-compare", id="wheat-days")
        a, b, c = d["rows"]
        self.assertAlmostEqual(a["v"], 12 / 30 / .77 / 6 * 100, 2)
        self.assertAlmostEqual(a["lo"], 10 / 33 / .77 / 6 * 100, 2)
        self.assertAlmostEqual(a["hi"], 15 / 28 / .77 / 6 * 100, 2)
        self.assertEqual([s["kind"] for s in a["steps"]], ["fact", "factor", "factor", "fact", "assumption"])
        self.assertTrue(a["firm"] and not b["firm"])
        self.assertTrue(any("50 years apart" in w for w in b["warnings"]))
        self.assertTrue(any("disputed" in w for w in b["warnings"]))
        self.assertTrue(any("claim" in w for w in b["warnings"]))
        self.assertIn("No wage survives", c["refused"])
        self.assertTrue(d["evidence"])

    def test_money_must_cancel(self):
        self.send()
        mixed = [{"fact": "alvia-wheat"}, {"fact": "borea-wage", "pow": -1}]
        with self.assertRaisesRegex(ValueError, "groat"):
            self.get("econ-derive", terms=json.dumps(mixed), unit="day / bushel alvia")
        with self.assertRaisesRegex(ValueError, "does not apply"):
            self.get("econ-derive", terms=json.dumps([{"fact": "alvia-wheat"}, {"factor": "bushel-borea"}]), unit="penny / l")
        self.db.rollback()
        self.refused_after(lambda p: p["comparisons"]["wheat-days"]["rows"][0]["terms"].pop(1), "not day")

    def refused_after(self, change, message):
        p = copy.deepcopy(self.pack)
        change(p)
        self.assertTrue(any(message in x or "does not apply" in x for x in self.send(p, False)["problems"]))

    def test_conversions_run_both_ways_and_baskets_add(self):
        self.send()
        back = self.get("econ-derive", terms=json.dumps([{"n": 60, "unit": "l", "why": "Two bushels"}, {"factor": "bushel-alvia"}]), unit="bushel alvia")
        self.assertAlmostEqual(back["v"], 2, 4)
        basket = [{"sum": [dict(label="bread", terms=[{"fact": "alvia-wheat"}, {"n": 10, "unit": "bushel alvia", "why": "A year of bread"}]),
                           dict(label="cloth", terms=[{"fact": "alvia-cloth"}, {"n": 1, "unit": "piece", "why": "One coat"}])]}, {"fact": "alvia-wage", "pow": -1}]
        r = self.get("econ-derive", terms=json.dumps(basket), unit="day")
        self.assertAlmostEqual(r["v"], (120 + 90) / 6, 4)
        self.assertEqual(len(r["steps"][0]["parts"]), 2)
        basket[0]["sum"][1]["terms"].pop()
        with self.assertRaisesRegex(ValueError, "one unit"):
            self.get("econ-derive", terms=json.dumps(basket), unit="day")

    def test_affordability(self):
        self.send()
        r = self.get("econ-afford", wage="alvia-wage")
        by = {x["fact"]["id"]: x for x in r["items"]}
        self.assertEqual(by["alvia-wheat"]["days"], 2)
        self.assertEqual(by["alvia-wheat"]["base"]["unit"], "kg")
        self.assertAlmostEqual(by["alvia-wheat"]["base"]["days"], 2 / 30 / .77, 4)
        self.assertEqual(by["alvia-rent"]["days"], 40)
        self.assertNotIn("borea-wheat", by)
        self.assertEqual(self.get("econ-afford", wage="borea-wage", years="10")["left"], {"more than 10 years away": 1})

    def test_listing_and_coverage(self):
        self.send()
        r = self.get("econ", society="Alvia", topic="price")
        self.assertEqual([x["item"] for x in r["items"]], ["cloth", "wheat"])
        self.assertEqual(r["items"][0]["where"], "Alvia")
        self.assertEqual(r["grid"]["Borea"]["wage"]["n"], 1)
        self.assertEqual(self.get("econ", q="room")["total"], 1)
        f = self.get("econ-fact", id="alvia-wheat")
        self.assertEqual(([c["id"] for c in f["factors"]], f["comparisons"][0]["id"]), (["bushel-alvia"], "wheat-days"))
        self.assertEqual(len(self.get("econ-factors")["items"]), 4)

    def test_threads_and_journeys(self):
        self.send()
        t = self.get("thread", id="grain")
        self.assertEqual([s["where"] for s in t["stops"]], ["Borea", "Alvia"])
        self.assertEqual(t["names"]["fact:alvia-wheat"]["label"], "Wheat in the market")
        j = self.get("journey", id="narrow-sea")["economy"]
        self.assertEqual((j["threads"][0]["id"], len(j["facts"]["alvia"])), ("grain", 4))
        self.assertEqual(self.get("threads")["items"][0]["links"], 1)

    def test_refusals(self):
        self.refused(lambda p: p["facts"]["alvia-wage"].update(status="known"), "Say whether the figure is")
        self.refused(lambda p: p["facts"]["alvia-wage"].update(evidence=[]), "Cite the evidence")
        self.refused(lambda p: p["facts"]["alvia-wage"].update(limits=""), "Supply limits")
        self.refused(lambda p: p["facts"]["alvia-wheat"].update(lo=13), "range holds its figure")
        self.refused(lambda p: p["facts"]["alvia-wheat"].update(place="nowhere"), "Unknown place")
        self.refused(lambda p: p["factors"]["bushel-alvia"].update(kind="exchange", t=""), "every exchange rate")
        self.refused(lambda p: p["comparisons"]["wheat-days"].update(cannot=[]), "cannot be concluded")
        self.refused(lambda p: p["comparisons"]["wheat-days"]["rows"][0]["terms"][4].update(why=""), "each number of your own")
        self.refused(lambda p: p["threads"]["grain"]["stops"][0]["links"][0].update(evidence="obvious"), "how well that is supported")
        self.refused(lambda p: p["threads"]["grain"]["stops"][0].update(figures=["none"]), "links to missing m:none")

    def test_widget(self):
        self.send()
        with self.db:
            doc = store.save_study(self.db, dict(name="Prices", widgets=[dict(type="histecon", view="compare", item="wheat-days")]), new=True)
        self.assertEqual(self.get("econ-compare", id="wheat-days")["studies"], [dict(id=doc["id"], name="Prices")])
        with self.assertRaises(ValueError):
            with self.db:
                store.save_study(self.db, dict(name="Bad", widgets=[dict(type="histecon", view="gdp")]), new=True)


if __name__ == "__main__":
    unittest.main()
