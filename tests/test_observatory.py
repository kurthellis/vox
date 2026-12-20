"""Protocol checks using deliberately small fixtures. No owner data or laboratory needed."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vox import laboratory, service, store
from vox.query import export, query


class ResearchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        store.initialize(self.home, seed=False)
        self.db = store.connect(self.home)
        self.addCleanup(self.db.close)
        self.study = self.post("study", dict(name="Hours", widgets=[]))["id"]
        self.statements = []
        for phrase in ("I give that a 30% chance.", "Check the time first."):
            src = self.post("import", dict(source=dict(title="Personal note", published="2025-04-01"),
                studies=[self.study], passages=[dict(id="p", speaker="Speaker", text=phrase)],
                statements=[dict(passage="p", headline="A short prediction")]))
            self.statements.append(query(self.db,dict(source=src["id"]))["items"][0]["id"])
        self.map = self.post("map",dict(title="Time savings", studies=[self.study],
            threads=[dict(id="cost",title="Time spent checking")],
            citations=[dict(thread="cost",statement=self.statements[0],kind="prediction",stance="supports",why="Forecast")]))
        self.test = dict(method="association", title="Test hours", display="heatmap",items=["hours","load"])
        self.question = dict(title="Is review costing more?", statements=self.statements[:1],
            threads=[dict(map=self.map["id"],thread="cost")], tests=[self.test], notes="personal note")

    def post(self, op, data):
        with self.db:
            return service.write(self.db,"toolbot",dict(tool=op,input=data),self.home) if op.startswith(
                ("research","result","lab-")) else service.write(self.db,op,data,self.home)

    def get(self, op, **args):
        return service.read(self.db,op,args,self.home)

    def test_read_and_append(self):
        q = self.post("research-save",self.question)
        key = q["id"]
        plan = self.get("research-plan",id=key)
        self.assertNotIn("notes",plan["question"])
        self.assertNotIn("quote",plan["evidence"][0])
        self.assertIn("30%",self.get("research-plan",id=key,quotes="1")["evidence"][0]["quote"])
        self.assertEqual(plan["plan_hash"],laboratory.sha(plan["question"]))
        with self.assertRaises(ValueError):
            self.post("research-save",dict(q,statements=["invalid"],reason="New evidence"))
        self.post("research-save",dict(q,statements=self.statements,reason="New evidence"))
        with self.assertRaises(ValueError):
            self.post("research-save",dict(q,reason="Concurrent change"))
        self.assertEqual(plan,self.get("research-plan",id=key,revision=1))
        self.assertEqual(len(self.get("research",id=key)["evidence"]),2)
        self.assertEqual(self.get("research-links",statement=self.statements[1])[0]["id"],key)

    def test_round_trip(self):
        q = self.post("research-save",self.question)
        key = q["id"]
        plan = self.get("research-plan",id=key)
        raw = dict(names=["Hours","Load"],sample=dict(n=4.0),matrix=[[1,-0.4],[-0.4,1]],metric="pearson")
        summary = laboratory.summarize(self.test,raw)
        self.assertEqual(summary["metrics"][0]["value"],-0.4)
        payload = dict(schema="vox-result/1",research=key,revision=1,plan_hash=plan["plan_hash"],
            investigation="hours-study",study="std_example",run="pilot",completed=store.now(),
            run_hash=laboratory.sha(raw),operator=laboratory.VERSION,level="statistical association",
            datasets=[dict(name="Time",version="2026")],finding="Negative association",limitations="Four pairs",
            analyses=[summary])
        for change in [dict(plan_hash="x"),dict(revision=99),dict(analyses=[dict(summary,spec={})]),
                       dict(analyses=[dict(summary,metrics=[{"label":"x","value":1,"interval":[1,-1]}])]),
                       dict(datasets=[])]:
            with self.assertRaises(ValueError):
                self.post("result-import",dict(payload,**change))
        with self.assertRaises(ValueError):
            self.post("lab-run",dict(id=key,revision=1))
        with patch("vox.observatory.installed",return_value=payload) as run:
            r = self.post("lab-run",dict(id=key,revision=1,confirmed=True))
            self.assertTrue(self.post("lab-run",dict(id=key,revision=1,confirmed=True))["duplicate"])
            run.assert_called_once()
        self.assertTrue(self.post("result-import",payload)["duplicate"])
        self.assertTrue(self.post("result-import",dict(payload,analyses=[dict(summary,n=4)]))["duplicate"])
        self.assertEqual(self.get("result",id=r["id"],file="1"),payload)
        with self.assertRaises(ValueError):
            self.post("result-import",dict(payload,finding="Rewritten"))
        for i,stance in enumerate(["qualifies","challenges"]):
            self.post("result-review",dict(id=r["id"],revision=i,verdict=stance,note="Consider mix"))
        self.assertEqual(self.get("result",id=r["id"])["package"],payload)
        self.assertEqual(len(self.get("result",id=r["id"])["reviews"]),2)
        self.post("research-save",dict(q,threads=[],reason="Explore another mechanism"))
        self.assertTrue(self.post("lab-run",dict(id=key,revision=2,confirmed=True))["duplicate"])
        self.assertEqual(self.get("research-links",map=self.map["id"])[0]["runs"],1)
        self.assertEqual(json.loads(export(self.db,{"study":self.study},"map"))["research"][0]["finding"],r["id"])
        self.assertFalse(json.loads(export(self.db,{"id":self.statements[1]},"map"))["research"])

    def test_forecast(self):
        forecast=dict(kind="forecast",title="Has a deadline",statements=self.statements[:1],timing="prospective",
                      event="Review takes longer",criteria="Compare time",expiry="2099-02-01",confirmed=True)
        for change in [dict(probability=.2),dict(expiry="2024-09-01"),dict(status="resolved")]:
            with self.assertRaises(ValueError):
                self.post("research-save",dict(forecast,**change))
        a=self.post("research-save",dict(forecast,probability=.3))
        with self.assertRaises(ValueError):
            self.post("research-save",dict(a,reason="Change threshold",criteria="New deadline",confirmed=True))
        self.post("research-save",dict(a,reason="Document outcome",status="resolved",resolution="Met",
                                       reference="Review log",confirmed=True))
        self.assertEqual(self.get("research",id=a["id"],revision=1)["document"]["status"],"unresolved")
        self.assertIsNone(self.post("research-save",dict(forecast,timing="retrospective",status="ambiguous"))["probability"])

    def test_partial_workspace_and_instruments(self):
        with self.db:
            self.db.execute("BEGIN")
            desk=self.get("opening")
            self.assertTrue(desk["partial"])
            self.assertNotIn("sources",desk)
        self.assertEqual(laboratory.spec_for(self.test)["schema"],"econoland.widget/3")
        with self.assertRaises(ValueError):
            laboratory.spec_for(dict(self.test,method="shell"))
        raw=dict(names=["a","b"],profile=[dict(lag=1,n=6,r=.45)])
        self.assertEqual(laboratory.summarize(dict(self.test,method="offsets"),raw)["metrics"][0]["value"],.45)
        raw=dict(names=["a","b"],model=dict(coefficients=[dict(estimate=3,ci=[1,5])],r2=.4))
        self.assertEqual(laboratory.summarize(dict(self.test,method="ols"),raw)["metrics"][0]["interval"],[1,5])
