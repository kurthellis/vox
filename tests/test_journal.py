from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from vox import service
from vox.store import initialize, connect, studies


class JournalTests(unittest.TestCase):
    def test_review_apply_and_stale_edit(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        initialize(home)
        db = connect(home)
        self.addCleanup(db.close)

        def run(body):
            with db:
                return service.write(db,'toolbot',dict(tool='journal-compose',input=body),home)

        original = studies(db)
        package = dict(schema='vox.journal/1', study=dict(name='Test desk'))
        self.assertFalse(run(package)['saved'])
        self.assertEqual(original,studies(db))
        package['apply'] = True
        created = run(package)['study']
        self.assertEqual(created['widgets'][0]['section'],'Opening')
        package['study'] = dict(id=created['id'],revision=created['revision'],name='New edition')
        self.assertEqual(run(package)['study']['widgets'],created['widgets'])
        with self.assertRaises(ValueError):
            run(package)
        with self.assertRaises(ValueError):
            run(dict(schema='vox.journal/1',study=dict(name='Missing',widgets=[
                dict(type='brief',picks=['unknown'])])))
        self.assertEqual(len(studies(db)),len(original)+1)
