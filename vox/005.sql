-- Newsroom records are independent of the evidence library until linked by the editor.
CREATE TABLE outlet(
 id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, site TEXT, endpoint TEXT,
 method TEXT NOT NULL, region TEXT, credit TEXT, topics TEXT NOT NULL, notes TEXT, rights TEXT,
 person TEXT REFERENCES speaker, enabled INTEGER NOT NULL, minutes INTEGER NOT NULL, cap INTEGER NOT NULL,
 checked TEXT, success TEXT, retry TEXT, problem TEXT, failures INTEGER DEFAULT 0,
 etag TEXT, modified TEXT, digest TEXT, revision INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX outlet_endpoint ON outlet(endpoint);
CREATE TABLE dispatch(
 id TEXT PRIMARY KEY, channel TEXT REFERENCES outlet, url TEXT, canonical TEXT UNIQUE,
 title TEXT NOT NULL, byline TEXT, published TEXT, summary TEXT, discovered TEXT NOT NULL,
 changed TEXT NOT NULL, version INTEGER NOT NULL, signature TEXT NOT NULL, source TEXT REFERENCES source,
 stage TEXT NOT NULL, inspection TEXT NOT NULL, limitation TEXT, story TEXT, note TEXT,
 event TEXT NOT NULL, related TEXT NOT NULL DEFAULT '{}',
 signals INTEGER NOT NULL DEFAULT 0, priority INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX queue_state ON dispatch(stage,changed DESC);
CREATE INDEX desk_priority ON dispatch(priority DESC,changed DESC);
CREATE INDEX queue_clock ON dispatch(changed DESC);
CREATE INDEX queue_source ON dispatch(source);
CREATE INDEX queue_channel ON dispatch(channel,discovered DESC);
CREATE INDEX queue_copy ON dispatch(signature);
CREATE TABLE appearance(
 canonical TEXT PRIMARY KEY, item TEXT NOT NULL REFERENCES dispatch, channel TEXT REFERENCES outlet,
 original TEXT, found TEXT NOT NULL, signature TEXT
);
CREATE INDEX copies ON appearance(item);
CREATE TABLE dispatch_log(
 id INTEGER PRIMARY KEY, item TEXT NOT NULL REFERENCES dispatch, at TEXT NOT NULL, event TEXT NOT NULL,
 version INTEGER NOT NULL, detail TEXT NOT NULL
);
CREATE INDEX item_history ON dispatch_log(item,id DESC);
CREATE TABLE fetch_run(
 id TEXT PRIMARY KEY, channel TEXT NOT NULL REFERENCES outlet, endpoint TEXT, started TEXT NOT NULL, ended TEXT,
 outcome TEXT NOT NULL, elapsed INTEGER, bytes INTEGER, seen INTEGER, added INTEGER, updated INTEGER,
 skipped INTEGER, reason TEXT, digest TEXT
);
CREATE INDEX recent_runs ON fetch_run(channel,started DESC);
CREATE UNIQUE INDEX one_inflight ON fetch_run(channel) WHERE ended IS NULL;
CREATE TABLE desk_object(
 id TEXT PRIMARY KEY, kind TEXT, name TEXT NOT NULL, enabled INTEGER NOT NULL, revision INTEGER NOT NULL,
 updated TEXT NOT NULL, body TEXT NOT NULL, snapshot TEXT
);
CREATE INDEX by_object ON desk_object(kind,updated DESC);
CREATE TABLE source_key(canonical TEXT PRIMARY KEY, source TEXT REFERENCES source);
CREATE INDEX source_url_lookup ON source(url);
