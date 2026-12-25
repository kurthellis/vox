-- The Historical Atlas. Additive: no earlier table is rewritten.
-- A node is one thing the atlas can start from: a civilization, a place that several journeys share, or a theme.
-- It names existing journeys, places, threads and comparisons. It does not repeat them.
CREATE TABLE atlas_node(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('civilization','site','theme','crossing')), title TEXT NOT NULL,
 t0 INTEGER, t1 INTEGER, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
-- A mapping says how a record here relates to a record in another application, and how sure that is. The other record
-- is named by its own identifier. 'refused' is a mapping too: it records why two things must not be joined.
CREATE TABLE atlas_link(
 id TEXT PRIMARY KEY, node TEXT NOT NULL, app TEXT NOT NULL CHECK(app IN ('econoland','scriptorium')), kind TEXT NOT NULL,
 target TEXT NOT NULL, relation TEXT NOT NULL, certainty TEXT NOT NULL, t0 INTEGER, t1 INTEGER,
 document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
CREATE INDEX atlas_link_node ON atlas_link(node,app);
CREATE INDEX atlas_link_target ON atlas_link(app,target);
