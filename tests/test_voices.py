from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from vox import regional, service
from vox.store import connect, initialize, studies, backup, restore


class VoiceTests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = Path(d.name)
        initialize(self.path)
        self.db = connect(self.path)
        self.addCleanup(self.db.close)

    def submit(self, value):
        with self.db:
            return service.write(self.db, 'toolbot', dict(tool='journal-compose', input=value), self.path)

    def test_template_and_recovery(self):
        name = 'Regional Intelligence Journal v1'
        x = self.submit(dict(schema='vox.journal/1', apply=True,
                             study=dict(template=name, name='Example', vault=True)))['study']
        self.assertEqual(len(x['widgets']), 27)
        self.assertFalse(any(set(w) & {'source','picks','body','refs','roster','issue','country'} for w in x['widgets']))
        opening = service.read(self.db, 'opening', {}, self.path)
        self.assertTrue(next(v for v in opening['studies'] if v['id']==x['id'])['vault'])
        target = self.path/'copy'
        initialize(target)
        restore(target,backup(self.db,self.path/'backups'))
        copy = connect(target)
        self.addCleanup(copy.close)
        self.assertIn(x, studies(copy))
        self.assertIn(name, service.read(copy,'workspace',{},target)['templates'])

    def test_shared_directory(self):
        with self.db:
            regional.install(self.db, dict(schema=regional.KEY, records={},people={}))
        person = dict(name='Reader', bio='Work', checked='2026', role='Writer', background=True,
                      links=[['Record','https://example.org']])
        org = dict(name='Journal',purpose='Articles',scope='Local',url='https://example.org')
        edge = dict(person='reader',org='journal',relation='Byline',period='2026',url=org['url'])
        graph = dict(schema='vox.directory/1',organizations=dict(journal=org),edges=[edge])
        value = dict(schema='vox.journal/1',study=dict(name='Test'),profiles=dict(reader=person),directory=graph)
        self.submit(value)
        self.assertNotIn('directory',regional.read(self.db))
        value['apply']=True
        import copy
        self.submit(copy.deepcopy(value))
        self.submit(copy.deepcopy(value))
        self.assertEqual(graph, regional.read(self.db)['directory'])
        graph['edges'].append(dict(edge,person='unknown'))
        with self.assertRaises(ValueError):
            self.submit(value)
        self.assertEqual(len(regional.read(self.db)['directory']['edges']),1)
