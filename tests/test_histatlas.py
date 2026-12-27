from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import copy
import json
import os
import unittest

from tests import partner_apps
from tests.test_geo import library
from vox import geo, histatlas, partners, server, service, store

ROOT = Path(__file__).resolve().parents[1]
ASK = json.dumps(dict(items=["income"], display="histline", params=dict(ents=["ALV", "BOR"], years=[1200, 1500])))


class Atlas(unittest.TestCase):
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
        for op, name in (("journey-import", "journey"), ("econ-import", "economy")):
            with self.db:
                service.write(self.db, op, dict(json.loads((ROOT / f"sample/{name}.json").read_text("utf8")), apply=True), self.home)
        self.pack = json.loads((ROOT / "sample/atlas.json").read_text("utf8"))

    def send(self, pack=None, apply=True):
        with self.db:
            return service.write(self.db, "atlas-import", dict(pack or self.pack, apply=apply), self.home)

    def get(self, name, **a):
        return service.read(self.db, name, a, self.home)

    def refused(self, change, message):
        p = copy.deepcopy(self.pack)
        change(p)
        r = self.send(p, False)
        self.assertTrue(any(message in x for x in r["problems"]), r["problems"])
        with self.assertRaises(ValueError):
            self.send(p)
        self.assertEqual(self.db.execute("SELECT count(*) FROM atlas_node").fetchone()[0], 0)

    def test_preview_then_import_twice(self):
        r = self.send(apply=False)
        self.assertEqual((r["problems"], r["saved"], r["nodes added"], r["links added"]), ([], False, 4, 6))
        self.assertEqual(self.db.execute("SELECT count(*) FROM atlas_node").fetchone()[0], 0)
        self.send()
        self.assertEqual(self.send()["nodes updated"], 4)
        self.assertEqual(self.db.execute("SELECT count(*) FROM atlas_link").fetchone()[0], 6)

    def test_contract_refuses(self):
        self.refused(lambda p: p["nodes"]["site-alvia"]["members"].append(["narrow-sea", "atlantis"]), "Unknown place")
        self.refused(lambda p: p["nodes"]["ledger-crossing"].update(certainty="uncertain"), "not at least probable")
        self.refused(lambda p: p["nodes"]["ledger-crossing"].update(evidence=[]), "Cite the crossing")
        self.refused(lambda p: p["nodes"]["ledger-crossing"].pop("to"), "first and the last year")
        self.refused(lambda p: p["links"]["a-early"].update(note=""), "note")
        self.refused(lambda p: p["links"]["a-income"].update(relation="contemporary"), "how they relate")
        self.refused(lambda p: p["links"]["a-income"]["recipe"].update(display="scatter"), "lines over time")
        self.refused(lambda p: p["links"]["l-canon"].update(target="Canon 1.2"), "own key")
        self.refused(lambda p: p["links"]["l-canon"].update(contact="probable"), "only when it is documented")
        self.refused(lambda p: p["links"]["l-canon"].update(node="nowhere"), "Unknown record")

    def test_world_holds_one_place_for_two_names(self):
        before = self.get("atlas-world")
        self.assertEqual((len(before["places"]), before["civilizations"]), (2, []))
        self.send()
        w = self.get("atlas-world")
        alvia = next(p for p in w["places"] if p["id"] == "site-alvia")
        self.assertEqual(alvia["names"][0], ["Portus Albus", None, 1299])
        self.assertEqual(w["events"][0]["place"], "site-alvia")
        self.assertEqual((w["crossings"][0]["t0"], w["crossings"][0]["start"]["name"], w["crossings"][0]["stop"]["name"]), (1210, "Alvia", "Borea"))
        self.assertEqual(w["civilizations"][0]["journeys"], ["narrow-sea"])

    def test_dossiers(self):
        self.send()
        civ = self.get("atlas-node", id="alvian-world")
        self.assertEqual([x["relation"] for x in civ["links"]][-1], "refused")
        self.assertTrue(civ["topics"] and civ["comparisons"] and civ["threads"])
        site = self.get("atlas-node", id="place:narrow-sea|alvia")
        self.assertEqual((site["id"], site["parts"][0]["events"][0]["title"]), ("site-alvia", "The canal opens"))
        self.assertEqual(self.get("atlas-node", id="place:narrow-sea|borea")["title"], "Borea")
        event = self.get("atlas-node", id="event:narrow-sea|0")
        self.assertEqual((event["t0"], event["place"]["name"], len(event["evidence"])), (1300, "Alvia", 1))
        leg = self.get("atlas-node", id="ledger-crossing")
        self.assertEqual((leg["kind"], leg["start"]["name"], leg["who"], len(leg["evidence"])), ("crossing", "Alvia", "A named translator", 1))
        self.assertEqual(self.get("atlas-node", id="lending")["question"], "What do the texts allow?")
        for bad in ("nothing", "event:narrow-sea|9", "place:narrow-sea|x", "person:x"):
            with self.assertRaises(ValueError):
                self.get("atlas-node", id=bad)

    def test_find_by_old_name_and_way_back(self):
        self.send()
        groups = {g["name"]: g["items"] for g in self.get("atlas-find", q="portus")["groups"]}
        self.assertEqual(groups["Places"][0]["id"], "site-alvia")
        self.assertEqual(self.get("atlas-find", q="translator")["groups"][0]["name"], "Texts on the move")
        self.assertEqual(self.get("atlas-find", q="zzzz")["groups"], [])
        back = self.get("atlas-context", app="scriptorium", ref="canonla:Canon.1.2")
        self.assertEqual((back["items"][0]["node"], back["items"][0]["exact"]), ("lending", True))
        self.assertEqual(self.get("atlas-context", app="scriptorium", ref="canonen:Canon.9.9")["items"][0]["exact"], False)
        self.assertEqual(self.get("atlas-context", app="econoland", ref="BOR")["items"][0]["node"], "alvian-world")
        self.assertEqual(self.get("atlas-context", app="econoland", ref="OLD")["total"], 0)   # A refusal is not a way back.

    def test_widgets(self):
        for w in (dict(view="world", year="-44"), dict(view="numbers", recipe=ASK), dict(view="passage", passage="canonen:Canon.1.2"), dict(view="dossier", node="lending")):
            histatlas.check_widget(w)
        for w in (dict(view="film"), dict(view="world", year="long ago"), dict(view="numbers", recipe="{}"), dict(view="passage", passage="../etc")):
            with self.assertRaises(ValueError):
                histatlas.check_widget(w)

    def test_migration_adds_only_new_tables(self):
        home = self.home / "older"
        home.mkdir()
        store.initialize(home, seed=False, target=12)
        with store.connect(home) as db:
            old = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        db.close()
        store.initialize(home, seed=False)
        with store.connect(home) as db:
            self.assertEqual({r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")} - old,
                             {"atlas_node", "atlas_link", "institution", "institution_trait", "institution_tie", "institution_tenure", "institution_area"})
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 14)
        db.close()


class Reading(unittest.TestCase):
    """The two applications are invented here. No real one is asked."""

    def setUp(self):
        self.econ, self.text = partner_apps.start("econoland", "0.3.0"), partner_apps.start("scriptorium", "9.0")
        self.point_at(self.econ.url, self.text.url)
        for s in (self.econ, self.text):
            self.addCleanup(s.server_close)
            self.addCleanup(s.shutdown)

    def point_at(self, econ, text):
        old = {k: os.environ.get(k) for k in ("VOX_ECONOLAND", "VOX_SCRIPTORIUM")}
        os.environ.update(VOX_ECONOLAND=econ, VOX_SCRIPTORIUM=text)
        self.addCleanup(lambda: [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in old.items()])
        held, partners.LIVE = partners.LIVE, partners.Partners()
        self.addCleanup(lambda: setattr(partners, "LIVE", held))

    def test_numbers_keep_their_kind_and_warnings(self):
        r = partners.read("partner-numbers", dict(recipe=ASK))
        self.assertEqual((r["figure"]["unit"], [s["label"] for s in r["figure"]["series"]]), ("dollars of 1900", ["Alvia", "Borea"]))
        self.assertEqual([p["basis"] for p in r["figure"]["series"][0]["points"]], ["reconstruction", "reconstruction", "estimate"])
        self.assertEqual((r["warnings"], r["stale"]), (["Borders of today."], None))
        n = len(self.econ.asked)
        self.assertEqual(partners.read("partner-numbers", dict(recipe=ASK))["digest"], r["digest"])
        self.assertEqual(len(self.econ.asked), n)                       # Answered from memory.
        self.assertEqual(partners.read("partner-point", dict(item="income", ent="ALV", year="1300"))["source"]["limits"], "Few parishes.")

    def test_refusal_is_passed_on(self):
        with self.assertRaisesRegex(ValueError, "Not in the library: ROM"):
            partners.read("partner-numbers", dict(recipe=ASK.replace('"ALV", "BOR"', '"ROM"')))
        for op in ("save_study", "history_answer/../x"):
            with self.assertRaisesRegex(ValueError, "only reads"):
                partners.LIVE._ask("econoland", op, {})
        with self.assertRaisesRegex(ValueError, "only reads"):
            partners.LIVE._ask("scriptorium", "delete", {})

    def test_passages(self):
        p = partners.read("partner-passage", dict(key="canonen:Canon.1.2", beside="canonla:Canon.1.2"))
        self.assertEqual((p["about"]["period"], p["beside"]["body"][:4]), ("1190", "Nemo"))
        self.assertIn("not in the library", partners.read("partner-passage", dict(key="canonen:Canon.1.2", beside="canonla:Canon.9"))["beside"]["error"])
        self.assertEqual(len(partners.read("partner-search", dict(q="nobody"))["items"]), 2)

    def test_absent_wrong_slow_and_gone(self):
        first = partners.read("partner-numbers", dict(recipe=ASK))
        self.econ.shutdown(), self.econ.server_close()
        partners.LIVE.seen.clear()
        again = partners.read("partner-numbers", dict(recipe=ASK))       # The last answer stays, and says when it was read.
        self.assertEqual(again["digest"], first["digest"])
        self.assertTrue(again["stale"])
        gone = partners.read("partner-point", dict(item="income", ent="ALV", year="1300"))
        self.assertEqual((gone["app"], gone["busy"]), ("econoland", False))
        self.point_at("", self.econ.url)
        self.assertEqual([x["running"] for x in partners.read("partners", {}).values()], [False, False])
        self.assertIn("is not running", partners.read("partner-numbers", dict(recipe=ASK))["absent"])
        self.point_at(self.text.url, self.text.url)                      # Another application on that port is not believed.
        self.assertFalse(partners.read("partners", {})["econoland"]["running"])

    def test_slow_is_not_called_stopped(self):
        self.text.slow, get = 1, partners._get
        self.addCleanup(lambda: setattr(partners, "_get", get))
        partners._get = lambda *a, **k: get(*a, **dict(k, wait=.2))
        r = partners.read("partner-passage", dict(key="canonen:Canon.1.2"))
        self.assertEqual((r["busy"], "did not answer in time" in r["absent"]), (True, True))
        self.assertTrue(partners.read("partners", {})["scriptorium"]["running"])

    def test_snapshot_gives_the_port(self):
        with TemporaryDirectory() as d:
            (Path(d) / "runtimes.json").write_text(json.dumps(dict(schema="omni.studio-section/1", data=[dict(app="econoland", state="stopped", port=1), dict(app="econoland", state="ready", port=self.econ.server_port, ready_at="2")])), "utf8")
            os.environ.pop("VOX_ECONOLAND")
            old = os.environ.get("OMNI_STUDIO_SNAPSHOT")
            os.environ["OMNI_STUDIO_SNAPSHOT"] = d
            self.addCleanup(lambda: os.environ.pop("OMNI_STUDIO_SNAPSHOT", None) if old is None else os.environ.__setitem__("OMNI_STUDIO_SNAPSHOT", old))
            self.assertEqual(partners.LIVE.ports("econoland"), [self.econ.server_port])

    def test_links_leave_through_vox(self):
        with TemporaryDirectory() as d:
            store.initialize(Path(d), seed=False)
            http = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
            http.home = Path(d)
            Thread(target=http.serve_forever, daemon=True).start()
            self.addCleanup(http.server_close)
            self.addCleanup(http.shutdown)

            def ask(path):
                c = HTTPConnection("127.0.0.1", http.server_port)
                c.request("GET", path)
                r = c.getresponse()
                out = r.status, r.getheader("Location"), r.read().decode()
                c.close()
                return out
            self.assertEqual(ask("/open/scriptorium?to=canonen:Canon.1.2")[:2], (302, self.text.url + "/#canonen:Canon.1.2"))
            self.assertEqual(ask("/open/econoland?to=history=country:ALV")[1], self.econ.url + "/composer/#history=country:ALV")
            self.assertEqual(ask("/open/elsewhere?to=x")[0], 400)
            self.point_at("", self.text.url)
            status, _, page = ask("/open/econoland?to=" + "%22%3E%3Cscript%3E")
            self.assertEqual((status, "<script>" in page, "is not running" in page), (503, False, True))


if __name__ == "__main__":
    unittest.main()
