from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import json
import unittest

from vox import knowledge, regional, service
from vox.store import ROOT, connect, initialize, save_study, studies


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home = Path(d.name)
        initialize(self.home)
        self.db = connect(self.home)
        self.addCleanup(self.db.close)
        self.sample = json.loads((ROOT / "sample" / "knowledge.json").read_bytes())

    def send(self, name, data):
        with self.db:
            return service.write(self.db, name, data, self.home)

    def get(self, name, **args):
        return service.read(self.db, name, args, self.home)

    def load(self):
        return self.send("toolbot", dict(tool="kb-import", input={**copy.deepcopy(self.sample), "apply": True}))

    def test_migration_keeps_earlier_work(self):
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone()[0], 13)
        self.assertFalse(self.db.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual({s["id"] for s in studies(self.db)} >= {"asia", "macro", "tech"}, True)
        # Curated public speakers became canonical people. Source-local labels did not.
        yellen = self.get("kb-entities", q="Yellen")["items"]
        self.assertEqual([x["name"] for x in yellen], ["Janet L. Yellen"])
        d = self.get("kb-entity", id=yellen[0]["id"])
        self.assertTrue(d["statements"] and any(k["scheme"] == "speaker" and k["status"] == "confirmed" for k in d["keys"]))
        self.assertTrue(all(c["evidence"] for c in d["claims"]))
        self.assertFalse(self.get("kb-entities", q="Signal Assistant")["total"] and
                         self.db.execute("SELECT 1 FROM entity_key k JOIN speaker s ON s.id=k.key WHERE s.identity_key LIKE 'src_%'").fetchone())
        self.assertEqual(self.get("kb-entity", id="speaker:" + d["keys"][0]["key"], part="card")["id"], d["id"])

    def test_preview_then_idempotent_import(self):
        before = self.db.execute("SELECT count(*) FROM entity").fetchone()[0]
        preview = self.send("kb-import", copy.deepcopy(self.sample))
        self.assertEqual((preview["saved"], preview["entities"], preview["claims"]), (False, 6, 11))
        self.assertEqual(self.db.execute("SELECT count(*) FROM entity").fetchone()[0], before)
        first = self.load()
        counts = lambda: [self.db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("entity", "claim", "evidence", "claim_evidence", "place_ref", "appraisal")]
        snapshot = counts()
        second = self.load()
        self.assertEqual((first["entities"], second["entities"], second["updated"]), (6, 0, 6))
        self.assertEqual(counts(), snapshot)
        self.assertFalse(self.db.execute("PRAGMA foreign_key_check").fetchall())

    def test_one_identity_and_cross_country_tag(self):
        self.load()
        uni = self.get("kb-entities", q="Harbour University")["items"][0]
        people = self.get("kb-entities", related=uni["id"], kind="person")
        self.assertEqual({(x["name"], x["country"]) for x in people["items"]},
                         {("Ada Example", "Northland"), ("Bo Sample", "Southland"), ("Cy Placeholder", "Northland")})
        self.assertEqual(self.get("kb-entities", related=uni["id"], predicate="studied_at")["total"], 2)
        tag = self.get("kb-tag", id="Universities")
        self.assertIn("Harbour University", [x["name"] for x in tag["items"]])
        professions = self.get("kb-tag", id="Professions and careers")
        self.assertEqual({x["country"] for x in professions["items"]} >= {"Northland", "Southland"}, True)
        self.assertTrue(any(c["evidence"] for c in self.get("kb-tag", id="Study abroad")["claims"]))
        # A regional profile and a package record for the same person resolve to one canonical record.
        with self.db:
            regional.install(self.db, dict(schema=regional.KEY, records={}, people=dict(
                ada=dict(name="Ada Example", role="Governor", bio="Directory text", links=[["Bank", "https://example.org/x"]]))))
            knowledge.sync(self.db)
        dup = self.get("kb-entities", q="Ada Example")
        self.assertEqual(dup["total"], 2)  # a name match alone never merges
        merged = copy.deepcopy(self.sample)
        merged["entities"] = {"person.ada-directory": {**merged["entities"]["person.ada-example"], "same_as": "regional:ada"}}
        merged["claims"], merged["appraisals"], merged["apply"] = [], [], True
        self.send("kb-import", merged)
        self.assertEqual(self.get("kb-entity", id="regional:ada", part="card")["id"],
                         self.get("kb-entity", id="knowledge:person.ada-directory", part="card")["id"])

    def test_evidence_rules(self):
        self.load()
        ada = self.get("kb-entities", q="Ada Example")["items"][0]["id"]
        with self.assertRaisesRegex(ValueError, "needs evidence"):
            self.send("kb-claim", dict(subject=ada, predicate="position", value="Unsupported", certainty="documented"))
        with self.assertRaisesRegex(ValueError, "never on a name"):
            self.send("kb-claim", dict(subject=ada, predicate="ethnicity", value="Guessed", certainty="interpretation", note="surname"))
        with self.assertRaisesRegex(ValueError, "never on a name"):
            self.send("kb-claim", dict(subject=ada, predicate="religion", value="Guessed", certainty="reported",
                                       evidence=[dict(url="https://example.org/a", title="A")]))
        with self.assertRaisesRegex(ValueError, "needs the related record"):
            self.send("kb-claim", dict(subject=ada, predicate="studied_at", value="Somewhere", certainty="reported",
                                       evidence=[dict(url="https://example.org/a", title="A")]))
        # An ideology or language tag stays only on a sourced claim of that kind. Elsewhere it is withheld.
        self.send("kb-claim", dict(subject=ada, predicate="position", value="Wants public ownership", certainty="documented", tags=["Marxism", "Economists"],
                                   evidence=[dict(url="https://example.org/p", title="P", quote="Public ownership.")]))
        self.send("kb-entity-save", dict(id=ada, kind="person", name="Ada Example", tags=["Nationalism", "Economists"]))
        labels = lambda: {t[1] for t in self.get("kb-entity", id=ada, part="card")["tags"]}
        self.assertTrue("Economists" in labels() and not labels() & {"Marxism", "Nationalism"})
        self.send("kb-claim", dict(subject=ada, predicate="tradition", value="Describes herself as a structuralist", certainty="documented", tags=["Structuralism"],
                                   evidence=[dict(url="https://example.org/s", title="S", quote="I am a structuralist.")]))
        self.assertIn("Structuralism", labels())
        # An open question may name the other side in words; it asserts nothing.
        self.send("kb-claim", dict(subject=ada, predicate="employed_by", value="Any employment abroad", certainty="unknown"))
        with self.assertRaisesRegex(ValueError, "reasoning"):
            self.send("kb-claim", dict(subject=ada, predicate="authority", value="Charisma", certainty="interpretation"))
        made = self.send("kb-claim", dict(subject=ada, predicate="language", value="Northlandic", certainty="documented",
                                          evidence=[dict(url="https://example.org/speech", title="Speech", quote="I speak Northlandic at home.")]))
        d = self.get("kb-entity", id=ada)
        claim = next(c for c in d["claims"] if c["id"] == made["id"])
        self.assertEqual(d["evidence"][claim["evidence"][0][0]]["url"], "https://example.org/speech")
        self.send("kb-claim-remove", dict(id=made["id"]))
        imported = next(c for c in d["claims"] if c["predicate"] == "studied_at")
        with self.assertRaises(ValueError):
            self.send("kb-claim-remove", dict(id=imported["id"]))
        with self.assertRaisesRegex(ValueError, "Name the subject"):
            self.send("kb-appraisal", dict(entity=ada, dimension="reliability", judgment="Unreliable", assessor="Me", dated="2026", basis="None"))
        self.assertNotIn("score", self.db.execute("SELECT sql FROM sqlite_master WHERE name='appraisal'").fetchone()[0])

    def test_network_places_quant_and_notes(self):
        self.load()
        ada = self.get("kb-entities", q="Ada Example")["items"][0]["id"]
        net = self.get("kb-network", id=ada, depth="2")
        self.assertEqual({d["name"] for d in net["direct"]}, {"Harbour University", "Bank of Northland", "Bo Sample"})
        shared = {x["name"]: x["overlap"] for x in net["indirect"]}
        self.assertEqual(shared, {"Bo Sample": "different periods", "Cy Placeholder": "dates not recorded"})
        self.assertIn("not evidence", net["caution"])
        where = self.get("kb-places", country="Northland")["items"]
        self.assertEqual({p["role"] for p in where}, {"birthplace", "jurisdiction", "professional"})
        self.assertEqual([p for p in where if p["role"] == "jurisdiction"][0]["lat"], None)
        self.assertEqual(self.get("kb-entities", place="Fictional region>Northland", kind="person")["total"], 2)
        self.assertEqual(self.get("kb-entities", place="Southland", kind="person")["total"], 1)
        q = self.get("kb-quant", by="institution", via="studied_at", kind="person", country="Northland")
        self.assertEqual((q["population"], q["covered"], q["missing"], q["rows"][0]["label"]), (2, 1, 1, "Harbour University"))
        q = self.get("kb-quant", by="tag", family="Professions and careers", kind="person", q="Example OR Sample")
        note = self.send("kb-note", dict(entity=ada, body="Check the 2021 appointment decree."))
        self.assertEqual(self.get("kb-entity", id=ada)["notes"][0]["body"], "Check the 2021 appointment decree.")
        self.send("kb-note", dict(entity=ada, id=note["id"], body=""))
        self.assertFalse(self.get("kb-entity", id=ada)["notes"])
        compared = self.get("kb-compare", ids=ada + "," + self.get("kb-entities", q="Bo Sample")["items"][0]["id"])
        self.assertEqual(len(compared["items"]), 2)

    def test_widget_configuration_survives_revisions(self):
        self.load()
        ada = self.get("kb-entities", q="Ada Example")["items"][0]["id"]
        study = next(s for s in studies(self.db) if s["id"] == "macro")
        widgets = study["widgets"] + [dict(type="biography", size=1, subject=ada, subjectLabel="Ada Example", display="expanded", linked="yes"),
                                      dict(type="biography", size=2, scope="person", country="Northland", topic="Economists", linked="no"),
                                      dict(type="quant", size=1, measure="country", scope="person")]
        places = [dict(path="Fictional region>Northland>Port City", field="Birthplace", level="Municipal", status="Confirmed",
                       lat="10.5", lon="20.25", entity=ada, note="Ada Example · Birthplace")]
        with self.db:
            saved = save_study(self.db, {**study, "widgets": widgets, "places": places})
        again = next(s for s in studies(self.db) if s["id"] == "macro")
        self.assertEqual([w for w in again["widgets"] if w["type"] in ("biography", "quant")], saved["widgets"][-3:])
        self.assertEqual(again["widgets"][:len(study["widgets"])], study["widgets"])
        self.assertEqual(again["places"][0]["entity"], ada)
        self.assertIn("kb-import", service.read(self.db, "toolbot", {}, self.home)["write"])


if __name__ == "__main__":
    unittest.main()
