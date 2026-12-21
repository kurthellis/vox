from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from vox.atlas import templates
from vox.scripts import romaji, suggest, translation_route
from vox.service import write
from vox.store import initialize, connect, backup, restore, studies, save_study


class AtlasTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        initialize(self.home)

    def test_layout_reuse_and_recovery(self):
        with closing(connect(self.home)) as db:
            with db:
                for template in ("Country","Regional","Topic","Local"):
                    doc = write(db,"study",dict(name=template,template=template),self.home)
                    db.commit()
                    self.assertEqual(doc["widgets"][0]["type"],
                                     dict(Regional="geo",Local="notes").get(template,"voices"))
                doc["widgets"][0].update(color="#012345",density="compact",collapsed=True,body="Private")
                doc.update(favorite=True,places=[dict(path="Asia > Japan",status="Approximate",
                           level="National",field="Subject",lat="36",lon="138")])
                save_study(db,doc)
                db.commit()
                duplicate=write(db,"study",dict(name="Copy",template=doc["id"]),self.home)
                self.assertNotIn("places",duplicate)
                self.assertNotIn("body",duplicate["widgets"][0])
                self.assertEqual(duplicate["widgets"][0]["color"],"#012345")
            snapshot=studies(db)
            path=backup(db,self.home/"backups")
            with db:
                save_study(db,dict(duplicate,name="Changed"))
        restore(self.home,path)
        with closing(connect(self.home)) as db:
            self.assertEqual(snapshot,studies(db))

    def test_validation(self):
        with closing(connect(self.home)) as db:
            for invalid in [dict(places=[dict(path="X",status="Reported",level="Locality",
                                field="Event",lat="91",lon="0")]),
                            dict(readings=[dict(lang="zh-Hant",original="香港",method="Jyutping")]),
                            dict(widgets=[dict(type="geo",color="red;background:url(x)")])]:
                with self.assertRaises(ValueError):
                    save_study(db,{"name":"X","widgets":[],**invalid},new=True)

    def test_candidates(self):
        with closing(connect(self.home)) as db:
            for lang,word,expected in [
                ("ja","東京","とうきょう"),("zh-Hant","香港","Xiānggǎng"),
                ("yue","香港","hoeng1 gong2"),("ko","한국","hanguk"),
                ("ru","мир","mir"),("he","שלום","shlwm"),("ar","كتب","ktb")]:
                self.assertEqual(suggest(db,lang,word)["candidates"],expected)
            self.assertEqual(romaji("とうきょう"),"toukyou")
            self.assertFalse(suggest(db,"ja","生")["candidates"])
            self.assertFalse(suggest(db,"und","香港")["candidates"])

    def test_policy(self):
        self.assertEqual(translation_route("yo"),"Luna")
        self.assertEqual(translation_route("yo-NG",difficult=True),"Sol")
        self.assertEqual(translation_route("yue-HK"),"Sol")
        self.assertEqual(translation_route("zh-Hant"),"Luna")
        self.assertEqual(translation_route("ja",consequential=True),"Sol")
