import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vox import feeds, newsroom as desk, service, store
from vox.store import one


class NewsroomTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        store.initialize(self.home)
        self.db = store.connect(self.home)
        self.addCleanup(self.db.close)
        self.link = dict(title="A long field report on AI and software development",
                         url="https://Example.org:443/a?utm_content=tracker&z=2&b=1#top",
                         byline="Example editor", published="2026-01-01")
        self.source = dict(name="Public test feed", category="Journal", rights="Permitted test",
                           method="RSS / Atom", endpoint="https://example.org/rss", permitted=True)
        self.pack = dict(source=dict(title=self.link["title"], rights="Fixture"),
                         passages=[dict(id="p", speaker="Fictional", text="This is a developer survey.")])

    def write(self, operation, **data):
        with self.db:
            return service.write(self.db, operation, data, self.home)

    def change(self, key, operation, **data):
        return self.write(operation,id=key,version=desk.item(self.db,key)["version"],**data)

    def test_canonical_copy_and_history(self):
        lead = self.write("discover",**self.link)
        k=lead["id"]
        self.assertEqual(desk.item(self.db,k)["canonical"],"https://example.org/a?b=1&z=2")
        self.assertEqual(self.write("discover",**self.link)["result"],"unchanged")
        other=dict(self.link,url="https://example.net/story")
        self.assertEqual(self.write("discover",**other)["result"],"copy")
        self.assertEqual(len(desk.material(self.db,k)["copies"]),1)
        self.assertEqual(self.write("discover",**dict(other,url="https://example.net/two",
                                  published="2026-02-01"))["result"],"added")
        self.assertEqual(self.write("discover",**dict(self.link,title="New title"))["result"],"updated")
        self.change(k,"triage",action="corrected",title="Editor title",byline="Editorial desk")
        self.change(k,"triage",action="annotated",note="Check date")
        self.write("discover",**self.link)
        self.assertEqual(desk.item(self.db,k)["title"],"Editor title")
        self.assertEqual(desk.material(self.db,k)["history"][-1]["detail"]["title"],self.link["title"])

    def test_acquire_extract_and_review(self):
        k=self.write("discover",**self.link)["id"]
        self.change(k,"triage",action="inspect")
        with self.assertRaises(ValueError):
            self.change(k,"acquire",package=self.pack)
        result=self.change(k,"acquire",permitted=True,package=self.pack)
        self.assertEqual(desk.item(self.db,k)["stage"],"text")
        self.assertFalse(desk.material(self.db,k)["placements"])
        self.pack["statements"]=[dict(passage="p",quote="developer survey",headline="Who answered?",
                                        minor=True,tags=["Software development"])]
        result2=self.change(k,"acquire",permitted=True,package=self.pack)
        self.assertEqual(result["id"],result2["id"])
        self.assertTrue(result2["existing_text"])
        self.assertTrue(self.change(k,"acquire",permitted=True,package=self.pack)["duplicate"])
        self.assertEqual(desk.choose(self.db,dict(scope="overlooked"))["items"][0]["claim"]["headline"],"Who answered?")
        self.assertEqual(len(desk.material(self.db,k)["claims"]),2)
        self.change(k,"triage",action="accept",studies=["tech"])
        self.assertEqual(desk.material(self.db,k)["placements"],["tech"])
        self.assertFalse(desk.choose(self.db,dict(scope="queue"))["total"])
        with self.assertRaises(ValueError):
            self.write("triage",id=k,version=1,action="reject")
        self.change(k,"triage",action="reject")
        self.assertEqual(desk.choose(self.db,dict(scope="archive"))["total"],1)
        self.change(k,"triage",action="reopen")
        self.assertEqual(desk.item(self.db,k)["stage"],"extracted")
        new=dict(self.pack,passages=[dict(id="p",text="An updated developer survey.")])
        with self.assertRaises(ValueError):
            self.change(k,"acquire",permitted=True,package=new)
        revised=self.change(k,"acquire",permitted=True,revision_confirmed=True,package=new)
        self.assertNotEqual(result["id"],revised["id"])
        self.assertTrue(one(self.db,"SELECT 1 FROM source WHERE id=?",result["id"]))
        self.assertEqual(desk.item(self.db,k)["event"],"source revision")
        for source in [result["id"],revised["id"]]:
            history=desk.provenance(self.db,[source])
            self.assertEqual([r["source"] for r in history],[source])
            self.assertTrue(history[0]["acquired"])
            self.assertNotIn("note",history[0])

    def test_recovery_and_independent_checks(self):
        src=self.write("channel",**self.source)
        second=self.write("channel",**dict(self.source,endpoint="https://example.org/two"))
        with self.db:
            job,_=desk.begin(self.db,src["id"])
        with self.assertRaises(ValueError):
            desk.refresh(self.db,src["id"])
        with self.db:
            self.db.execute("UPDATE fetch_run SET started='2000-01-01' WHERE id=?",(job,))
        self.assertEqual(self.write("desk-recover")["recovered"],1)
        self.assertEqual(one(self.db,"SELECT outcome FROM fetch_run WHERE id=?",job),"interrupted")
        with self.assertRaises(ValueError):
            desk.finish(self.db,job,src,[],0,0,None)
        error=ValueError("rate limited")
        error.retry_after="7200"
        raw=b'<rss><item><link>https://example.org/one</link><title>One</title></item></rss>'
        with patch.object(feeds,"download",side_effect=[error,(raw,{"etag":"e"}),(None,{}),(raw,{})]) as get:
            self.assertEqual(desk.refresh(self.db,src["id"])["outcome"],"failed")
            self.assertGreater(one(self.db,"SELECT julianday(retry)-julianday(checked) FROM outlet WHERE id=?",src["id"]),0.08)
            self.assertEqual(desk.refresh(self.db,second["id"])["added"],1)
            with self.assertRaises(ValueError):
                desk.refresh(self.db,second["id"])
            for _ in range(2):
                with self.db:
                    self.db.execute("UPDATE outlet SET retry=NULL WHERE id=?",(second["id"],))
                self.assertEqual(desk.refresh(self.db,second["id"])["outcome"],"unchanged")
            self.assertEqual(get.call_args_list[2].kwargs["validators"]["etag"],"e")
            self.assertEqual(get.call_count,4)
        self.assertEqual(one(self.db,"SELECT count(*) FROM dispatch"),1)
        with self.db:
            self.db.execute("UPDATE outlet SET retry=NULL,enabled=0 WHERE id=?",(second["id"],))
        with self.assertRaises(ValueError):
            desk.begin(self.db,second["id"])

    def test_local_filters_watch_and_snapshot(self):
        channel=self.write("channel",**self.source)["id"]
        key=self.write("discover",channel=channel,**self.link)["id"]
        self.write("discover",title="Software development",url="https://example.net/news")
        watch=self.write("desk-save",kind="watch",name="Trial",body=dict(
            terms=["survey","software development"],categories=["Journal"],studies=["tech"]))
        spec=dict(watch=watch["id"],scope="active",channel=channel,stage="metadata")
        result=desk.choose(self.db,spec)
        self.assertEqual(result["total"],1)
        self.assertIn("tech",result["items"][0]["suggested"])
        brief=self.write("desk-save",kind="brief",name="Today",body=spec)
        self.change(key,"triage",action="corrected",title="Later headline")
        self.assertEqual(desk.choose(self.db,spec)["total"],0)
        old=desk.read(self.db,"brief",brief)
        self.assertEqual(old["snapshot"][0]["title"],self.link["title"])
        self.assertEqual(old["body"],dict(spec,limit=5))
        self.assertEqual(len(desk.choose(self.db,dict(offset=1,limit=1))["items"]),1)
        self.assertEqual(self.write("toolbot",tool="queue",input={"limit":1})["total"],2)
        with self.assertRaises(ValueError):
            self.write("toolbot",tool="backup")

    def test_feed_formats_and_limits(self):
        raw=json.dumps(dict(version="https://jsonfeed.org/version/1.1",items=[
            dict(title="One",url="https://example.org/one",authors=[dict(name="Editor")]),
            dict(title="Two",url="https://example.org/two")])).encode()
        s=self.write("channel",**dict(self.source,method="JSON Feed",cap=1))
        with patch.object(feeds,"download",return_value=(raw,{})):
            r=desk.refresh(self.db,s["id"])
        self.assertEqual([r["seen"],r["added"]],[2,1])
        self.assertEqual(one(self.db,"SELECT byline FROM dispatch"),"Editor")
        with self.assertRaises(ValueError):
            self.write("channel",**dict(self.source,cap=30))
        with self.assertRaises(ValueError):
            self.write("channel",**dict(self.source,permitted=False))
        with self.assertRaises(ValueError):
            self.write("channel",**dict(self.source,endpoint="http://example.net/unsafe"))
        with self.assertRaises(ValueError):
            feeds.parse_feed(b'<!DOCTYPE rss><rss/>',"https://example.org")
