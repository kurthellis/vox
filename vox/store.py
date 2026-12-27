from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import sqlite3
import uuid

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.getenv("VOX_HOME") or Path(os.getenv("LOCALAPPDATA", Path.home())) / "Vox")
VERSION = 14


def now():
    return datetime.now(timezone.utc).isoformat()


def uid(prefix):
    return prefix + "_" + uuid.uuid4().hex[:16]


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def rows(db, sql, *args):
    return [dict(r) for r in db.execute(sql, args)]


def one(db, sql, *args):
    row = db.execute(sql, args).fetchone()
    return row[0] if row else None


def connect(home=HOME):
    db = sqlite3.connect(Path(home) / "vox.sqlite3", timeout=8)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def backup(db, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / (now().replace(":", "-") + ".sqlite3")
    with closing(sqlite3.connect(path)) as copy:
        db.backup(copy)
        check(one(copy, "PRAGMA integrity_check") == "ok", "Backup integrity failure")
    return str(path)


def restore(home, path):
    path = Path(path).resolve(strict=True)
    check(path != (home / "vox.sqlite3").resolve(), "Choose a separate backup")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as src:
        check(one(src, "PRAGMA integrity_check") == "ok" and not one(src, "PRAGMA foreign_key_check"),
              "Damaged backup")
        check(1 <= one(src, "PRAGMA user_version") <= VERSION and
              one(src, "SELECT value FROM settings WHERE key='format'") == 'vox', "Not a supported Vox backup")
        with closing(connect(home)) as dst:
            undo = backup(dst, home / "backups")
            src.backup(dst)
    initialize(home)
    return {"restored": str(path), "rollback": undo}


def initialize(home=HOME, seed=True, target=VERSION):
    from .catalog import populate
    from .intake import ingest
    home.mkdir(exist_ok=True, parents=True)
    with closing(connect(home)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        v = one(db, "PRAGMA user_version")
        check(v <= target, "Newer database. Start the corresponding version of Vox.")
        if v and v < target:
            backup(db, home / "backups")
        for i in range(v+1, target+1):
            sql = Path(__file__).with_name(f"{i:03}.sql").read_text(encoding="utf8")
            db.executescript(f"BEGIN IMMEDIATE;\n{sql}\nPRAGMA user_version={i};\nCOMMIT;")
        with db:
            db.execute("BEGIN IMMEDIATE")
            if not one(db, "SELECT count(*) FROM settings WHERE key='format'"):
                populate(db)
                db.execute("INSERT INTO settings VALUES('format','vox')")
            if seed and target == VERSION and not one(db, "SELECT value FROM settings WHERE key='sample'"):
                corpus = json.loads((ROOT / 'sample' / 'reader.json').read_text(encoding="utf8"))
                for study in corpus["studies"]:
                    save_study(db, study, new=True)
                for package in corpus["packages"]:
                    ingest(db, package, trusted=True)
                for sid, name, link in corpus.get("feeds", []):
                    db.execute("INSERT INTO feed VALUES(?,?,?,?,NULL,NULL)", (uid("feed"), sid, link, name))
                from .pulse import ingest as add_snapshot
                add_snapshot(db,json.loads((ROOT / "sample" / "pulse.json").read_bytes()))
                db.execute("INSERT INTO settings VALUES('sample','1')")
            if target >= 5:
                from .newsroom import bootstrap
                bootstrap(db)
            if target >= 8:
                # Canonical people and institutions. Create-only, so repeating it is cheap and safe.
                from . import knowledge
                if not one(db, "SELECT value FROM settings WHERE key='kb-vocabulary'"):
                    knowledge.ensure_vocabulary(db)
                    db.execute("INSERT INTO settings VALUES('kb-vocabulary','1')")
                if not one(db, "SELECT value FROM settings WHERE key='kb-synced'"):
                    knowledge.sync(db)
            if target >= 9:
                # Match recorded places to the shared geographic library. Quick when nothing is new.
                from . import geo
                geo.link(db)
            if target >= 10:
                # Follow the geographic library when its version changes. Quick when nothing is new.
                from . import language
                language.relink(db)


WIDGETS = ["sources", "insights", "details", "debate", "heatmap", "tags", "timeline", "evidence",
           "notes", "questions", "news", "cohorts", "pairs", "arguments", "tests", "balance", "coverage",
           "connections", "claims", "shifts", "discoveries", "pulse", "voices", "geo", "image", "divider", "glossary", "dispatch", "journal", "network", "register", "markets", "economy", "vocabulary", "chronicle", "inquiry", "correspondents", "brief", "industry", "biography", "quant", "cartography", "language", "journey", "histecon", "atlas", "institution"]


def save_study(db, obj, new=False):
    from .catalog import classify
    sid = obj.get("id") or uid("study")
    rev = uid("rev")
    check(isinstance(obj.get("name"), str) and 0 < len(obj["name"].strip()) <= 90, "Name your Study (1–90 letters)")
    check(isinstance(obj.get("widgets"), list) and len(obj["widgets"]) <= 60, "Use up to 60 widgets")
    from .atlas import validate
    validate(obj)
    seen = set()
    for w in obj["widgets"]:
        check(isinstance(w, dict) and w.get("type") in WIDGETS, "Unrecognized widget")
        w.setdefault("id", uid("w"))
        check(isinstance(w["id"], str) and w["id"] not in seen, "Repeated widget ID")
        seen.add(w["id"])
        check(w.get("size", 1) in [1, 2, 3] and all(isinstance(w.get(x, ""), str)
              for x in ["title", "body", "tag", "source", "kind", "after", "before", "issue"]), "Invalid widget settings")
        if w["type"] == "cartography" and w.get("map"):
            from .geo import check_map
            check_map(w["map"])
        if w["type"] == "language":
            from .language import check_widget
            check_widget(w)
        if w["type"] == "journey":
            from .journey import check_widget
            check_widget(w)
        if w["type"] == "histecon":
            from .economy import check_widget
            check_widget(w)
        if w["type"] == "atlas":
            from .histatlas import check_widget
            check_widget(w)
        if w["type"] == "institution":
            from .institution import check_widget
            check_widget(w)
    if new:
        db.execute("INSERT INTO study VALUES(?,?)", (sid, rev))
    else:
        check(db.execute("UPDATE study SET current=? WHERE id=? AND current=?",
                         (rev, sid, obj.get("revision"))).rowcount, "Study changed. Reload before saving.")
    doc = {**obj, "id": sid, "revision": rev}
    db.execute("INSERT INTO revision VALUES(?,?,?,?)", (rev, sid, now(), dump(doc)))
    db.execute("DELETE FROM classification WHERE scope='study' AND target=?", (sid,))
    classify(db, "study", sid, doc.get("tags", []))
    return doc


def studies(db):
    return [json.loads(r[0]) for r in db.execute(
        "SELECT document FROM study s JOIN revision r ON s.current=r.id ORDER BY s.rowid")]


def attach(db, sid, source):
    check(one(db, "SELECT id FROM study WHERE id=?", sid), "Unknown Study")
    check(one(db, "SELECT id FROM source WHERE id=?", source), "Unknown source")
    db.execute("INSERT OR IGNORE INTO collection VALUES(?,?,?)", (sid, source, now()))
