import copy
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vox import service, feeds
from vox.store import initialize, connect, one, rows, studies, backup, restore, ROOT
from vox.query import query, export, analyze, inspect


def package(text="We must increase public funding for health care.", speaker="Fictional Ada",
            score=2, status="expressed", **extras):
    obs = dict(issue="care",version=1,status=status,score=score,rationale="Funding explicitly addressed",**extras)
    return {"source":{"title":"Fictional forum","published":"2024-01-02"},
            "passages":[dict(id="a",text="A train arrived in Kyoto.",speaker=speaker,speaker_id="ada"),
                        dict(id="b",text=text,speaker=speaker,speaker_id="ada",start_ms=4100,end_ms=9000)],
            "statements":[dict(passage="a",tags=["Japan"],kind="firsthand_account"),
                          dict(passage="b",minor=True,tags=["healthcare","Public funding"],observations=[obs])]}


class Case(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.home=Path(self.temp.name)
        initialize(self.home,False)
        self.db=connect(self.home)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def post(self,op,data):
        with self.db:
            return service.write(self.db,op,data,self.home)

    def test_unexpected_not_inferred(self):
        p=package()
        self.assertEqual(self.post("preview",p)["observations"],1)
        self.assertEqual(one(self.db,"select count(*) from source"),0)
        self.post("import",p)
        result=query(self.db,{"tag":"Japan"})
        self.assertFalse(result["items"][0]["observations"])
        care=query(self.db,{"tag":"Science","q":"healthcare"})["items"]
        self.assertEqual(len(care),1)
        self.assertEqual(analyze(care)["coverage"]["counts"],{"2":1})
        row=inspect(self.db,care[0]["id"])
        self.assertEqual(row["quote"],p["passages"][1]["text"])
        self.assertEqual(row["start_ms"],4100)
        self.assertEqual(row["name"],"Fictional Ada")
        self.assertEqual(query(self.db,{"issue":"care"})["total"],1)
        self.assertEqual(query(self.db,{"issue":"tight"})["total"],0)

    def test_adjudication(self):
        for text,status,score in [
            ("Great, because money grows on trees!","sarcasm",None),
            ("She says we must increase public funding for care.","quoted",None),
            ("Only if revenue rises will I back higher public health funding.","conditional",None),
            ("I am neutral on expanding public health care funding.","expressed",0),
            ("Maybe more public money for care?","ambiguous",None),
            ("No answer on public funding.","abstain",None),
            ("I oppose expanding public funding for health care.","expressed",-2),
            ("Increase public funding for care now!","expressed",2),
            ("Yes and no to higher funding.","contradiction",None),
            ("No record of their view.","unknown",None)]:
            p=package(text,score=score,status=status,qualifier="if revenue rises" if status=="conditional" else "")
            result=self.post("import",p)
            item=query(self.db,{"source":result["id"],"issue":"care"})["items"][0]
            point=item["observations"][0]
            self.assertEqual((point["status"],point["score"]),(status,score))
        self.post("import",dict(title="Generic",transcript="Health care is wonderful.\nA train arrived."))
        rr=query(self.db,{})["items"]
        stats=analyze(rr)
        self.assertEqual((stats["coverage"]["n"],stats["coverage"]["speakers"]),(10,1))
        self.assertEqual(stats["coverage"]["counts"]["0"],1)
        by_speaker=[c for c in stats["cells"] if c["axis"]=="speaker"][0]
        self.assertEqual(set(by_speaker["ids"]),set(stats["timeline"]))
        self.assertEqual(len(stats["pairs"][0]["ids"]),10)

    def test_repeated_and_multiple(self):
        p=package()
        p["passages"].append({"id":"c","text":p["passages"][-1]["text"],"speaker":"Fictional Bo"})
        p["statements"].append({**p["statements"][-1],"passage":"c"})
        self.post("import",p)
        p["source"]["title"]="Syndicated"
        self.assertTrue(self.post("import",p)["duplicate"])
        agg=analyze(query(self.db,{})["items"])["coverage"]
        self.assertEqual((agg["n"],agg["sources"],agg["speakers"]),(2,1,2))

    def test_invalid_is_atomic(self):
        for obj in [{"quote":"invented"},{"passage":"missing"},{"speaker":"Other"},
                    {"observations":[{"issue":"fake","version":1}]},
                    {"observations":[{"issue":"care","version":99}]},
                    {"observations":[{"issue":"care","version":1,"status":"quoted","score":0,"rationale":"x"}]},
                    {"links":[{"to":"missing","relation":"supports"}]}]:
            p=package()
            p["statements"][-1].update(obj)
            with self.assertRaises(ValueError):self.post("import",p)
            self.assertFalse(one(self.db,"select count(*) from source"))
        for data in [{"title":"no body"},{"title":"bad","url":"javascript:alert(0)"},
                     {"title":"test","text":"x","published":"2026-01-01T09:30:00"}]:
            with self.assertRaises(ValueError):self.post("import",data)

    def test_rubric_change_correction_export(self):
        self.post("import",package())
        point=query(self.db,{"issue":"care"})["items"][0]["observations"][0]
        self.post("issue",dict(id="care",proposition="Increase public health care financing",domain="Public policy",scope="Test revision"))
        result=self.post("correct",{**point,"supersedes":point["id"],"version":2,"score":1,"rationale":"Test qualified support"})
        self.assertEqual(query(self.db,{"version":1})["total"],0)
        self.assertEqual(query(self.db,{"version":2,"review":"reviewed"})["total"],1)
        self.assertEqual(len(inspect(self.db,point["statement"])["history"]),2)
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute("UPDATE observation SET score=0")
        self.db.rollback()
        for fmt in ["json","csv","summary"]:
            self.assertIn(result["id"].encode(),export(self.db,{},fmt))
        data=json.loads(export(self.db,{},"json"))
        self.assertEqual(data["observations"][0]["supersedes"],point["id"])
        self.assertEqual(data["observations"][0]["score"],1)

    def test_utf8_and_captions(self):
        for fmt,body in [("srt","1\r\n00:00:02,310 --> 00:00:04,100\r\nKai: 東京 中国\n\n2\n00:00:04,400 --> 00:00:06,700\nA second cue"),
                         ("vtt","WEBVTT\n\n00:02.310 --> 00:04.100\n<v Kai>東京 中国</v>")]:
            result=self.post("import",dict(title=fmt,format=fmt,transcript=body))
            row=query(self.db,{"q":"東京","source":result["id"]})["items"][0]
            self.assertEqual((row["name"],row["start_ms"],row["end_ms"],row["uncertain"]),("Kai",2310,4100,1))
            self.post("profile",dict(passage=row["passage"],name="Kai"))
        with self.assertRaises(ValueError):self.post("import",dict(title="bad",format="srt",text="No valid cues"))
        result=self.post("import",dict(title="Résumé",transcript="naïve café <script>alert(1)</script>"))
        self.assertEqual(query(self.db,{"q":"cafe","source":result["id"]})["total"],1)

    def test_proposals_redirects(self):
        p=package()
        p["statements"][0]["tags"]=["  Honshū rail ","HONSHŪ RAIL"]
        self.post("import",p)
        self.assertEqual(one(self.db,"SELECT count(*) FROM candidate"),1)
        self.post("tag",dict(id="honshū rail",approve=True,label="Honshū rail",definition="Railway",parent="japan"))
        self.post("tag",dict(id="honshū-rail",target="japan"))
        self.assertEqual(query(self.db,{"tag":"honshū-rail"})["total"],1)
        self.assertEqual(query(self.db,{"tag":"japan"})["total"],1)

    def test_study_history_link_and_backup(self):
        doc=self.post("study",dict(name="One",widgets=[dict(type="notes",body="Keep")]))
        second=self.post("study",dict(name="Two",widgets=[]))
        data=self.post("import",{**package(),"studies":[doc["id"]]})
        self.post("link",dict(source=data["id"],study=second["id"]))
        a,b=[query(self.db,{"study":s["id"]})["items"][0]["id"] for s in (doc,second)]
        self.assertEqual(a,b)
        saved=backup(self.db,self.home/"safe")
        updated=self.post("study",{**doc,"name":"Updated"})
        with self.assertRaises(ValueError):self.post("study",doc)
        self.post("restore-study",{**updated,"from":doc["revision"]})
        self.assertEqual(studies(self.db)[0]["name"],"One")
        self.post("theme",{"value":"dark"})
        self.db.close()
        report=restore(self.home,saved)
        self.db=connect(self.home)
        self.assertTrue(Path(report["rollback"]).exists())
        self.assertFalse(one(self.db,"select value from settings where key='theme'"))
        self.assertEqual(studies(self.db)[0]["widgets"][0]["body"],"Keep")
        self.assertEqual(query(self.db,{"q":"Kyoto"})["total"],1)

    def test_migration(self):
        home=self.home/"v1"
        initialize(home,False,target=1)
        old=connect(home)
        with old:old.execute("INSERT INTO settings VALUES('theme','dark')")
        old.close()
        initialize(home,False)
        new=connect(home)
        self.assertEqual((one(new,"pragma user_version"),one(new,"select value from settings where key='theme'")),(11,"dark"))
        self.assertTrue(list((home/"backups").glob("*.sqlite3")))
        new.close()

    def test_feeds_and_source_errors(self):
        s=self.post("study",dict(name="Feed",widgets=[]))
        key=self.post("feed",dict(title="Press",url="https://example.org/rss",study=s["id"],permitted=True))["id"]
        for doc in [b'<rss><channel><item><title>One</title><link>https://example.org/1</link></item></channel></rss>',
                    b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><link href="/a"/><title>Two</title></entry></feed>']:
            with patch.object(feeds,"download",return_value=(doc,{})):
                self.assertEqual(self.post("refresh",{"id":key})["count"],1)
            with self.db:
                self.db.execute("UPDATE outlet SET retry=NULL WHERE id=?",(key,))
        with patch.object(feeds,"download",return_value=(b'<!DOCTYPE foo><html/>',{})):
            self.assertIn("problem",self.post("refresh",{"id":key}))
        self.assertEqual(one(self.db,"SELECT title FROM headline"),"Two")
        with self.assertRaises(ValueError):feeds.download("https://127.0.0.1/feed")

    def test_starter_and_media_fallback(self):
        initialize(self.home)
        data=service.read(self.db,"workspace",{},self.home)
        self.assertTrue(all(not m["retrieved"] for m in data["media"].values()))
        self.assertEqual(len(data["studies"]),3)
        for s in data["studies"]:
            r=query(self.db,{"study":s["id"]})
            self.assertGreaterEqual(len(r["facets"]["source"]),4)
            self.assertTrue(any(x["minor"] for x in r["items"]))
            self.assertTrue(analyze(r["items"])["coverage"]["n"])
        self.assertFalse(data["pending"])
        self.assertGreater(len(data["tags"]),200)
        raw=(ROOT/"sample"/"turn.json").read_text(encoding="utf8")
        self.assertEqual(self.post("import","~~~json\n"+raw+"\n~~~")["observations"],1)


if __name__=="__main__":
    unittest.main()
