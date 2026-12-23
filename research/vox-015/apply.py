"""Upgrades one Vox home and adds the VOX-015 demonstration: institution seats, two Studies, 13 saved maps.
    python research/vox-015/apply.py --home <home> --seats <package.json> [--apply]
The seats package names the owner's research subjects, so it stays in the owner's workspace and not in Git.
Without --apply it only previews the seats. Running it again changes nothing that already matches."""
import argparse, json, subprocess, sys, time
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from vox import knowledge
from vox.store import connect, initialize

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--home", required=True)
p.add_argument("--seats", required=True)
p.add_argument("--apply", action="store_true")
a = p.parse_args()
TABLES = "SELECT name FROM sqlite_master WHERE type='table' AND sql NOT LIKE 'CREATE VIRTUAL%' AND name NOT LIKE '%\\_fts\\_%' ESCAPE '\\' ORDER BY 1"
count = lambda db: {t: db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for (t,) in db.execute(TABLES).fetchall()}
t = time.time()
initialize(Path(a.home))
with closing(connect(Path(a.home))) as db:
    print("schema", db.execute("PRAGMA user_version").fetchone()[0], "in", round(time.time() - t, 2), "s")
    before = count(db)
    pack = json.loads(Path(a.seats).read_text("utf-8"))
    pack["apply"] = a.apply
    with db:
        r = knowledge.import_package(db, pack)
    print({k: v for k, v in r.items() if not isinstance(v, (list, dict))}, {k: len(v) for k, v in r.items() if isinstance(v, (list, dict))})
    print("rows changed", {t: (before.get(t), n) for t, n in count(db).items() if n != before.get(t)})
if a.apply:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(HERE / "studies.py"), "--home", a.home, "--apply"]).returncode)
