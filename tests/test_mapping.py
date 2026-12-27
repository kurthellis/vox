"""Exercise the public service with disposable sources and study histories."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from contextlib import closing

from vox import service
from vox.query import export, query
from vox.store import connect, initialize, one, studies


class MappingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        initialize(self.home, seed=False)
        self.db = connect(self.home)
        self.addCleanup(self.db.close)
        self.a = self.post("study", dict(name="A", widgets=[]))["id"]
        self.b = self.post("study", dict(name="B", widgets=[]))["id"]
        self.early = self.claim(self.a, "2024-01-20", "The change will help.")
        self.later = self.claim(self.b, "2025-07-12", "The change was too costly.")
        self.doc = dict(title="Did it help?", studies=[self.a,self.b], notes="off the record",
            threads=[dict(id="first",title="Savings",question="What changed?",test="Count hours"),
                     dict(id="rival",title="Delays")],
            citations=[
                dict(thread="first",statement=self.early,kind="prediction",stance="supports",
                     why="Prediction of benefit",review="reviewed"),
                dict(thread="first",statement=self.later,kind="documented change",stance="challenges",
                     why="Later objection",counterpart=self.early,tie="updates"),
                dict(thread="rival",statement=self.later,kind="observation",stance="supports",
                     why="Reported cost")])

    def claim(self, study, date, body, identity="researcher"):
        obj = dict(source=dict(title="Research note",published=date), studies=[study],
            passages=[dict(id="p",speaker="Author",speaker_id=identity,text=body,start_ms=300,end_ms=990)],
            statements=[dict(passage="p",tags=["Health care"],minor=True,
                observations=[dict(issue="care",version=1,status="unknown",score=None,
                                   rationale="No funding position stated.")])])
        source = self.post("import",obj)["id"]
        return query(self.db,dict(source=source))["items"][0]["id"]

    def post(self, name, doc):
        with self.db:
            return service.write(self.db,name,doc,self.home)

    def read(self, name, **args):
        return service.read(self.db,name,args,self.home)

    def test_same_statement_two_roles_and_intersection(self):
        doc = self.post("map",dict(self.doc, studies=sorted([self.a,self.b], reverse=True)))
        self.assertEqual(self.read("workspace")["mapping"]["maps"][0]["studies"],doc["studies"])
        result = self.read("search",map=doc["id"],study=self.b,tag="healthcare",after="2025-01-01")
        self.assertEqual((result["total"],len(result["maps"][0]["citations"])),(1,2))
        self.assertEqual(self.read("search",role="observation",stance="challenges")["total"],0)
        self.assertEqual(self.read("search",review="reviewed")["total"],0)
        self.assertEqual(self.read("search",assessment="reviewed",minor="1")["total"],1)
        self.assertEqual(self.read("related",id=self.early)["related"][0]["id"],self.later)
        self.assertEqual(len(self.read("related",id=self.early)["interpretations"]),2)
        self.assertEqual(len(self.read("map-evidence",id=doc["id"])),2)

    def test_excluded_endpoints_and_source_lineage(self):
        self.post("map",self.doc)
        data = json.loads(export(self.db,{"id":self.later},"map"))
        self.assertNotIn(self.early,json.dumps(data))
        self.assertNotIn("off the record",json.dumps(data))
        self.assertTrue(data["maps"][0]["citations"][0]["outside_selection"])
        self.assertEqual(len(data["maps"][0]["citations"]),2)
        self.assertEqual(data["issues"][0]["id"],"care")
        claim = data["statements"][0]
        self.assertEqual((claim["start_ms"],claim["offset"],claim["quote"]),(300,0,"The change was too costly."))
        self.assertIsNone(claim["observations"][0]["score"])
        self.assertEqual(claim["source"],data["sources"][0]["id"])
        self.assertTrue(data["sources"][0]["fingerprint"])

    def test_snapshot_persistence_and_revision_guards(self):
        first = self.post("map",self.doc)
        revised = self.post("map",dict(first,citations=[],notes="New reading"))
        self.assertEqual(revised["revision"],2)
        with self.assertRaises(ValueError):
            self.post("map",first)
        self.assertFalse(self.read("related",id=self.early)["interpretations"])
        self.assertEqual(self.read("search")["total"],2)
        with closing(connect(self.home)) as reopened:
            self.assertEqual(service.read(reopened,"map",dict(id=first["id"],revision=1),self.home),first)
            self.assertEqual(service.read(reopened,"map",dict(id=first["id"]),self.home),revised)
            self.assertIsNone(one(reopened,"pragma foreign_key_check"))

    def test_updates_require_identity_dates_and_linked_endpoints(self):
        same_name = self.claim(self.a,"2026-01-03","A different person.","other")
        no_date = self.claim(self.b,None,"An undated view.")
        for change in [dict(statement=same_name),dict(statement=no_date),dict(tie="parallels"),
                       dict(statement=self.early,counterpart=self.later,thread="rival"),
                       dict(counterpart="missing"),dict(counterpart=self.later)]:
            doc = copy.deepcopy(self.doc)
            doc["citations"][1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.post("map",doc)
        self.assertEqual(one(self.db,"SELECT count(*) FROM inquiry_history"),0)
        self.assertEqual(one(self.db,"SELECT count(*) FROM citation"),0)

    def test_dimension_versions_and_conditional_reading(self):
        d = dict(id="custom",label="Basis",prompt="How was it measured?",choices=["Estimate","Count"])
        self.post("dimension",d)
        c = self.doc["citations"][0]
        c["kind"] = "conditional prediction"
        c["values"] = [dict(dimension="custom",version=1,value="Estimate")]
        with self.assertRaises(ValueError):
            self.post("map",self.doc)
        c["values"].append(dict(dimension="condition",version=1,value="If hours fall"))
        self.post("map",self.doc)
        self.post("dimension",dict(d,version=2,choices=["Other"]))
        data = json.loads(export(self.db,{"study":self.a},"map"))
        self.assertEqual({(x["id"],x["version"]) for x in data["dimensions"]},{("custom",1),("condition",1)})
        c["values"][0]["version"] = 2
        with self.assertRaises(ValueError):
            self.post("map",self.doc)
        self.assertEqual(one(self.db,"SELECT count(*) FROM interpretation"),2)

    def test_upgrade_preserves_v3_layout_and_backup(self):
        home = self.home/"earlier"
        initialize(home,seed=False,target=3)
        with closing(connect(home)) as old, old:
            original = service.write(old,"study",dict(name="A",widgets=[dict(type="notes",body="private")]),home)
        initialize(home,seed=False)
        with closing(connect(home)) as updated:
            self.assertEqual(studies(updated),[original])
            self.assertEqual(one(updated,"pragma user_version"), 14)
        import sqlite3
        with closing(sqlite3.connect(next((home/"backups").glob("*.sqlite3")))) as saved:
            self.assertEqual(one(saved,"pragma user_version"),3)
            self.assertEqual(studies(saved),[original])
