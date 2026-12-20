"""Offline tests. No credentials, provider calls or changes to the real journal."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bench
from review import anonymize, decode, score, MASKS
from summarize import aggregate, audit_class, disagreement, matrix, usage

HERE=Path(__file__).parent
CORPUS=json.loads((HERE/"corpus.json").read_bytes())


class Experiment(unittest.TestCase):
    def test_sources(self):
        self.assertEqual(len(CORPUS),24)
        self.assertEqual({c["id"] for c in CORPUS},set(MASKS))
        self.assertEqual(sum(len(c["text"]) for c in CORPUS),3694)
        for lang in bench.LANGS:
            rows=[r for r in CORPUS if r["lang"]==lang]
            self.assertEqual({r["level"] for r in rows},{"news","challenge"})
            for r in rows:
                for k in ("by","script","variant","url","date","context","license","anchor"):
                    self.assertTrue(r[k])
                if lang=="yue":
                    self.assertIn("唔",r["text"])
                    self.assertEqual(r["script"],"Hant")

    def test_arms(self):
        row=CORPUS[1]
        for route in bench.ROUTES:
            _,_,body,prompt,_=bench.prepare(route,row,"A")
            self.assertIn(row["text"],prompt)
            self.assertNotIn(row["context"],prompt)
            self.assertNotIn(row["anchor"],prompt)
            if route!="nmt":
                self.assertIn(row["context"],bench.prepare(route,row,"context")[3])
                self.assertNotIn(row["text"],bench.prepare(route,row,"B-nmt","english")[3])
        self.assertEqual(bench.prepare("haiku",row,"B-own","test",2)[2]["max_tokens"],1200)
        self.assertEqual(bench.prepare("nmt",CORPUS[3],"A")[2]["source"],"yue")
        with self.assertRaises(ValueError):
            bench.prepare("nmt",row,"B-direct")

    def test_atomic_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            j=bench.Journal(Path(tmp),.105)
            with ThreadPoolExecutor(8) as pool:
                states=list(pool.map(lambda n:j.reserve(dict(key=str(n),reserve=.01)),range(40)))
            self.assertEqual(states.count("started"),10)
            self.assertAlmostEqual(j.held(),.1)
            self.assertEqual(j.reserve(j.records()[0]),"cached")
            j.db.close()

    def test_no_retry_or_refund_on_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            j=bench.Journal(Path(tmp),.1)
            job=("luna",CORPUS[0],"A","",1)
            with patch.object(bench,"request",return_value=("TimeoutError",{})) as fake:
                self.assertEqual(j.run(job),"failed")
                self.assertEqual(j.run(job),"cached")
                fake.assert_called_once()
            self.assertEqual(j.held(),j.records()[0]["reserve"])
            self.assertNotIn("Authorization",bench.encode(j.records()))
            j.db.close()

    def test_paid_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            j=bench.Journal(Path(tmp),.1)
            raw=dict(content=[dict(type="text",text="half")],usage=dict(input_tokens=90,output_tokens=20),
                     stop_reason="max_tokens")
            with patch.object(bench,"request",return_value=("200",raw)):
                self.assertEqual(j.run(("haiku",CORPUS[0],"A","",1)),"partial")
            self.assertEqual(j.records()[0]["text"],"half")
            self.assertAlmostEqual(j.held(),.000019)
            j.db.close()

    def test_mask_score_lock(self):
        rows=[dict(id="zh1",route=k,task="A",status="ok",text="identical",key=k) for k in ("luna","sol")]
        d,key=anonymize(CORPUS,rows,"A","seed")
        self.assertEqual((d,key),anonymize(CORPUS,rows,"A","seed"))
        self.assertNotIn("route",d[0])
        self.assertEqual(len(key),2)
        for invalid in [{"A":"."},{"A":".","B":"m"},{"A":"!","B":"."}]:
            with self.assertRaises(ValueError):
                score(d,{"zh1":invalid},"A")
        valid=score(d,{"zh1":{"A":"m","B":"m"}},"A")
        self.assertNotIn("c",valid["zh1/B"]["scores"])
        self.assertEqual(valid["zh1/B"]["scores"]["m"],1)
        self.assertEqual(decode("!C:Wrong date","am2","A")["scores"]["c"],0)
        with self.assertRaises(ValueError):
            decode("u","zh1","A")

    def test_accounting_and_detection(self):
        self.assertEqual(usage(dict(usage=dict(prompt_tokens=8,completion_tokens=9)))["tin"],8)
        self.assertTrue(disagreement("they did this","they did not do this",0))
        self.assertTrue(disagreement("it is 4","it is 5",0))
        self.assertFalse(disagreement("A case!","a case"))
        self.assertEqual(audit_class(" **LOW** unclear"),"LOW")
        self.assertEqual(audit_class("maybe high"),"UNPARSED")
        self.assertEqual(matrix([(True,False),(False,True)]),dict(tp=0,fp=1,fn=1,tn=0))
        m=aggregate([dict(status="ok",usd=12,tin=0,tout=0,reasoning=0,cached=0,chars=600000,seconds=1)])
        self.assertEqual(m["allowance"],2)

    def test_published_evidence(self):
        from collections import Counter
        report=json.loads((HERE/"results/summary.json").read_bytes())
        rows=[json.loads(x) for x in (HERE/"results/scores.jsonl").read_bytes().splitlines()]
        provenance=json.loads((HERE/"provenance.json").read_bytes())
        self.assertEqual(set(provenance["sources"]),{i["url"] for i in CORPUS})
        self.assertEqual(bench.digest(CORPUS),report["corpus"])
        self.assertTrue(all(x["returned"]==x["model"] and not x["held"] for x in rows))
        self.assertTrue(all(not {"text","prompt","request","response_id"}.intersection(x) for x in rows))
        self.assertEqual(aggregate(rows),report["total"])
        self.assertEqual(Counter(x["status"] for x in rows),dict(ok=319,partial=34))
        self.assertEqual(len({(x["task"],x["id"],x["route"]) for x in rows if x["status"]=="ok"}),319)
        a=[x for x in rows if x["task"]=="A"]
        self.assertEqual(len(a),168)
        for k,model in report["models"].items():
            self.assertEqual(aggregate([x for x in a if x["route"]==k]),
                             {name:value for name,value in model.items() if name!="monthly"})
        for k,r in report["languages"].items():
            self.assertEqual(aggregate([x for x in a if x["lang"]==k]),r)
        for k,r in report["phases"].items():
            self.assertEqual(aggregate([x for x in rows if x["task"]==k]),r)
        for phase,lock in report["locks"].items():
            ratings={x["label"]:{k:x[k] for k in ("scores","material","uncertain","note")}
                     for x in rows if "label" in x and x["task"].startswith("B")== (phase=="B")}
            self.assertEqual(bench.digest(ratings),lock["ratings"])
        pair=[(x["escalate"],x["material"] or next(y["material"] for y in a
               if y["id"]==x["id"] and y["route"]=="haiku")) for x in a if x["route"]=="luna"]
        self.assertEqual(matrix(pair),report["disagreement"]["0.55"])
        self.assertEqual(matrix([(x["audit"]=="LOW",x["material"]) for x in a if "audit" in x]),report["joint"])


if __name__=="__main__":
    unittest.main()
