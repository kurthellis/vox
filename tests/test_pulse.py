import json
import math
from pathlib import Path
import tempfile
import unittest
from contextlib import closing

from vox import lexical, pulse, reading, service, store


class PublicPulse(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home=Path(self.tmp.name)
        store.initialize(self.home,seed=False)
        self.db=store.connect(self.home)
        self.addCleanup(self.db.close)
        self.sample=json.loads((store.ROOT/"sample/pulse.json").read_bytes())
        with self.db:
            pulse.ingest(self.db,self.sample)

    def cloud(self,**settings):
        return pulse.cloud(self.db,dict(case="workshop",**settings))

    def test_dictionary_pack(self):
        from vox import dictionaries
        # Test entry is invented solely to exercise the offline format reader.
        (self.home/"cedict.txt").write_text("末班車 末班车 [test] /fixture only/\n",encoding="utf8")
        self.assertEqual(dictionaries.install(self.home,self.home),1)
        self.assertEqual(dictionaries.install(self.home,self.home),0)
        x=pulse.lookup(self.db,dict(case="workshop",term=lexical.ident("zh","末班车")))
        self.assertEqual(x["entry"]["senses"],["fixture only"])
        self.assertNotIn("voice",x["entry"])

    def test_exact_offsets(self):
        for lang,body,expected in [
            ("ja","🚋新型コロナウイルス感染症。人工知能",["感染症","人工知能"]),
            ("zh","🙌躺平和内卷，摆烂。996工作制",["躺平","内卷","摆烂","996"]),
            ("yue","咁唔係公平",["唔係"]),
            ("en","I can’t. We’re off! #Transit — last train",["we're","#transit","last train"])]:
            spans=lexical.tokenize(body,lang,["last train"])
            self.assertTrue(set(expected)<={t for t,a,b,k in spans})
            for t,a,b,k in spans:
                self.assertEqual(lexical.normal(body[a:b]),t)
        x=pulse.lookup(self.db,dict(case="workshop",term=lexical.ident("zh","末班车")))
        self.assertEqual(x["matches"][0]["spans"],[[7,10]])

    def test_french_elision(self):
        body="L’État, c'est l'assistanat qu'on paie aujourd'hui"
        spans=lexical.tokenize(body,"fr")
        kept={t for t,a,b,k in spans}
        self.assertTrue({"état","assistanat"}<=kept)
        self.assertFalse(kept&{"l'état","l'assistanat","aujourd'hui","hui"})
        for t,a,b,k in spans:
            self.assertEqual(lexical.normal(body[a:b]),t)

    def test_sample_order_and_count(self):
        for order,ids in [("time",["e1","e5"]),("top",["e6","e2"]),("threads",["e1","e5"])]:
            self.assertEqual(self.cloud(order=order,limit=2,manifest=True)["selected"],ids)
        self.assertEqual(self.cloud()["sample"]["n"],7)
        self.assertEqual(self.cloud(dedupe="0")["sample"]["n"],8)
        self.assertEqual(self.cloud(threads="route-1")["sample"]["n"],2)
        a=self.cloud(group="east",display="original")
        b=self.cloud(group="east",display="english")
        self.assertEqual(a["terms"],b["terms"])
        t=next(t for t in a["terms"] if t["label"].lower()=="train")
        self.assertEqual((t["count"],t["df"],t["attention"]),(3,2,7))
        self.assertEqual(self.cloud(mode="concepts")["terms"][0]["weight"],2)
        self.assertEqual(self.cloud(min=8)["total"],0)

    def test_contrasts(self):
        z,d,se=lexical.log_odds(2,4,0,3)
        p=2.5/8
        self.assertAlmostEqual(d,math.log((2+12*p)/(2+12*(1-p)))-math.log(12*p/(3+12*(1-p))))
        self.assertAlmostEqual(z,d/se)
        self.assertAlmostEqual(-z,lexical.log_odds(0,3,2,4)[0])
        self.assertEqual(lexical.log_odds(0,40,0,40)[0],0)
        t=next(t for t in self.cloud(group="east",mode="distinct",against="west")["terms"] if t["label"]=="train")
        self.assertAlmostEqual(z,t["z"])
        t=next(t for t in self.cloud(group="east",mode="momentum",against="east",period="after",prior="before")["terms"] if t["label"]=="train")
        self.assertEqual(t["weight"],-100)
        for args in [dict(mode="distinct"),dict(mode="momentum",period="before",prior="after"),dict(order="made-up")]:
            with self.assertRaises(ValueError):
                self.cloud(**args)

    def test_import_boundaries(self):
        self.assertTrue(pulse.ingest(self.db,self.sample)["duplicate"])
        self.sample["title"]="Changed"
        with self.assertRaises(ValueError):
            pulse.ingest(self.db,self.sample)
        for i,change in enumerate([{"url":"https://example.org/"},{"source":"private"},{"source":"travel"}]):
            self.sample.update(id="no"+str(i),fixture=False)
            self.sample["items"][0]["meta"].update(change)
            with self.assertRaises(ValueError),self.db:
                pulse.ingest(self.db,self.sample)
        self.assertEqual(store.one(self.db,"select count(*) from pulse_case"),1)
        with self.assertRaises(ValueError):
            pulse.promote(self.db,{"case":"workshop"})
        self.sample.update(fixture=True,id="time",top=False)
        self.sample["items"][0]["meta"]["source"]="fixture"
        pulse.ingest(self.db,self.sample)
        with self.assertRaises(ValueError):
            pulse.cloud(self.db,dict(case="time",order="top"))

    def test_saved_utf8_and_widget(self):
        item=pulse.save_item(self.db,dict(case="workshop",term=lexical.ident("zh","末班车")))
        a,b=item["origin"]["utf8"]
        self.assertEqual(self.sample["items"][2]["body"].encode()[a:b].decode(),"末班车")
        self.assertEqual(pulse.read(self.db,"pulse-export",{"kind":"lexicon"})["items"][0],item)
        doc=store.save_study(self.db,dict(name="Test",widgets=[]),True)
        self.db.commit()
        args=dict(study=doc["id"],revision=doc["revision"],settings={"case":"workshop"})
        with self.db:
            result=service.write(self.db,"toolbot",dict(tool="pulse-widget",input=args),self.home)
        self.assertEqual(result["widgets"][0]["type"],"pulse")
        with self.assertRaises(ValueError):
            pulse.write(self.db,"pulse-widget",args)
        export=pulse.read(self.db,"pulse-export",{"case":"workshop"})
        self.assertEqual(len(export["results"]["selected"]),7)
        self.assertNotIn("last train reaches",json.dumps(export))

    def test_provider_and_flags(self):
        seen=[]
        def provider(req):
            seen.append(True)
            return dict(text="It was 2024",evidence=[[0,7,"不是2023年"]])
        req=dict(task="translation",original="不是2023年",language="zh",source="example",model="test",prompt="one",entities=[["Tokyo"]])
        result=reading.run(self.db,req,provider)
        self.assertFalse(result["hit"])
        self.assertEqual(len(result["flags"]),4)
        self.assertTrue(reading.run(self.db,req,provider)["hit"])
        self.assertFalse(reading.run(self.db,dict(req,prompt="two"),provider)["hit"])
        self.assertEqual(len(seen),2)
        with self.assertRaises(ValueError):
            reading.run(self.db,dict(req,original="Different source"),provider)
        self.assertIn("Source echo",reading.warnings("唔係","唔係","yue"))
        self.assertTrue(reading.warnings("ṣé","is","yo"))

    def test_selective_routing(self):
        request=dict(original="🚋 test",source="doc",language="en",prompt="r1")
        def response(req):
            self.assertEqual(req["original"],"🚋 test")
            return dict(text="test",evidence=[[2,6,"test"]])
        pairs=dict(discovery=("low",response),extract=("direct",response),verify=("strong",response))
        self.assertEqual(list(reading.investigate(self.db,request,**pairs)),["translation"])
        self.assertEqual(list(reading.investigate(self.db,dict(request,important=True),**pairs)),["translation","extraction","verification"])
        self.assertEqual(self.cloud(translated="catch")["sample"]["n"],1)
        self.assertEqual(self.cloud(match="catch")["sample"]["n"],0)

    def test_role_and_copied_sequences(self):
        self.db.execute("INSERT INTO speaker VALUES('speaker','Professional','key')")
        data=dict(speaker="speaker",role="Founder",detail="Example",source="https://example.org/",attribution="Fixture",asof="2026-01-01",uncertainty="Illustrative")
        pulse.role(self.db,data)
        pulse.role(self.db,dict(data,role="Former CEO",end="2025-01-01"))
        with self.assertRaises(ValueError):
            pulse.role(self.db,dict(data,role="Current CEO",end="2025-01-01"))
        self.assertEqual(len(pulse.read(self.db,"pulse-profile",dict(id="speaker"))),2)
        records=[dict(id=str(i),body="the same nine words appear in two different posts "+str(i),lang="en",tokens=[],meta={}) for i in range(2)]
        self.assertEqual(lexical.count(records)["repeated"],1)

    def test_upgrade_and_restore(self):
        home=self.home/"prior"
        store.initialize(home,False,6)
        with closing(store.connect(home)) as db,db:
            doc=store.save_study(db,dict(name="Old",widgets=[dict(type="notes",body="Keep")]),True)
        store.initialize(home,False)
        backup=next((home/"backups").glob("*.sqlite3"))
        with closing(store.connect(home)) as db:
            self.assertEqual(store.studies(db),[doc])
        store.restore(home,backup)
        with closing(store.connect(home)) as db:
            self.assertEqual(store.studies(db)[0],doc)
            self.assertEqual(store.one(db,"PRAGMA integrity_check"),"ok")
