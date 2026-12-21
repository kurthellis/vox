import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from vox import regional, service, atlas
from vox.store import backup, connect, initialize, restore, studies, WIDGETS


class DeskTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name)
        initialize(self.home)

    def test_templates_save_and_restore(self):
        with closing(connect(self.home)) as db:
            old=studies(db)
            for key,widgets in regional.layouts().items():
                self.assertIn("geo",[w["type"] for w in widgets[:2]])
                self.assertEqual("correspondents",widgets[2]["type"])
                self.assertTrue(all(w["type"] in WIDGETS for w in widgets))
                with db:
                    service.write(db,"study",dict(name=key,template=key,dimension="publication",
                                  palette={"publication|Example":"#434091"}),self.home)
            current=studies(db)
            self.assertEqual(old,current[:len(old)])
            path=backup(db,self.home/"backups")
            with db:
                service.write(db,"study",dict(current[-1],widgets=[]),self.home)
        restore(self.home,path)
        with closing(connect(self.home)) as db:
            self.assertEqual(current,studies(db))

    def test_evidence_identity_and_personal_shelf(self):
        with closing(connect(self.home)) as db:
            key,source,text=db.execute("SELECT t.id,p.source,t.quote FROM statement t JOIN passage p ON p.id=t.passage LIMIT 1").fetchone()
            pack=dict(schema=regional.KEY,records={source:dict(passages={key:dict(term=text[:5])})})
            with db:
                regional.install(db,pack)
            for _ in range(2):
                with db:
                    service.write(db,'regional-save',dict(id=key),self.home)
            self.assertEqual([dict(id=key,term=text[:5])],service.read(db,'regional-saved',{},self.home))
            pack["records"][source]["passages"]["invalid"]={}
            with self.assertRaises(ValueError):
                regional.install(db,pack)
            with self.assertRaises(ValueError),db:
                service.write(db,'regional-save',dict(id="missing"),self.home)

    def test_context_and_bounds(self):
        for bad in [dict(dimension='politics'),dict(palette={'test':'red;display:none'}),
                    dict(regionalTags={'source':dict(ethnicity='unknown')}),
                    dict(widgets=[dict(type='markets',interval='4')])]:
            with self.assertRaises(ValueError):
                atlas.validate({'widgets':[],**bad})

    def test_vintage(self):
        observation=dict(series_id='fixture',period_label='2001',value_status='reported',
                         known_from='2002-03-02',availability_basis='retrieval_upper_bound',
                         report_seq=1,snapshot_id='first',value=1)
        result=regional.econoland([dict(observation,value=2,report_seq=2,snapshot_id='revised'),
                                    observation,dict(observation,value_status='missing',value=None)])
        self.assertEqual(result,[dict(series='fixture',period='2001',value=2,known='2002-03-02',
                                      basis='retrieval_upper_bound',snapshot='revised')])
