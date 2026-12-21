from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from vox import regional, service
from vox.store import connect, dump, initialize, studies


class CountryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        initialize(self.home)
        self.db = connect(self.home)
        self.addCleanup(self.db.close)

    def write(self, op, **data):
        with self.db:
            return service.write(self.db, op, data, self.home)

    def test_nested_terms_and_saves(self):
        for term in ('東','東京','東京都'):
            self.db.execute('INSERT OR REPLACE INTO pulse_gloss VALUES(?,?,?)',
                            ('ja',term,dump(dict(senses=['fixture'],resource='test'))))
        self.db.commit()
        hits = self.write('word-lookup',lang='ja',text='🌐東京都',at=1,start=1,end=3)
        self.assertEqual([x['term'] for x in hits],['東京都','東京','東'])
        self.assertEqual(hits[0]['end'],4)
        for _ in range(2):
            self.write('word-save',lang='ja',term='東京')
        entries = service.read(self.db,'regional-saved',{},self.home)
        self.assertEqual(len(entries),1)
        self.assertEqual(entries[0]['literal'],'fixture')

    def test_unknown_word_and_bounds(self):
        hit = self.write('word-lookup',lang='th',text='โรงงานไทย',at=1,start=0,end=6)
        self.assertEqual(hit[0]['term'],'โรงงาน')
        self.assertFalse(hit[0]['senses'])
        for text in ('','a'*129):
            with self.assertRaises(ValueError):
                self.write('word-lookup',lang='en',text=text,at=0,start=0,end=1)

    def test_country_selection(self):
        self.write('study',name='Example',template='Country economy')
        study = studies(self.db)[-1]
        w = next(x for x in study['widgets'] if x['type']=='industry')
        w['country']='XYZ'
        self.write('study',**study)
        self.assertEqual(studies(self.db)[-1]['widgets'],study['widgets'])
        with self.assertRaises(ValueError):
            regional.validate(dict(widgets=[dict(type='industry',country=['bad'])]))
