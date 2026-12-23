-- Language and culture. Additive: no earlier table is rewritten and the saved Pulse snapshots stay as they are.
-- A lexeme explains one expression in one language. The document keeps the wording, senses, history and doubts.
CREATE TABLE lexeme(
 id TEXT PRIMARY KEY, lang TEXT NOT NULL, term TEXT NOT NULL, norm TEXT NOT NULL, theme TEXT NOT NULL DEFAULT '',
 document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL, UNIQUE(lang,norm)
);
CREATE INDEX lexeme_lang ON lexeme(lang,theme);
-- A measure is a dated series with its definition, unit and source. 'economic' is a published statistic,
-- 'linguistic' a count over a stated set of texts.
CREATE TABLE measure(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('economic','linguistic')), title TEXT NOT NULL, unit TEXT NOT NULL,
 document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
-- Authored readings. The author is always named, and a finding states what could overturn it.
CREATE TABLE essay(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('essay','briefing','finding')), title TEXT NOT NULL,
 document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
-- A concept groups terms of several languages under one disclosed definition, so a comparison can be inspected.
CREATE TABLE concept(
 id TEXT PRIMARY KEY, label TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL, updated TEXT NOT NULL
);
-- Where a record is about. The place itself and every place that contains it, from the shared geographic library.
CREATE TABLE culture_place(
 scope TEXT NOT NULL, target TEXT NOT NULL, place TEXT NOT NULL, name TEXT NOT NULL, basis TEXT NOT NULL,
 PRIMARY KEY(scope,target,place,basis), CHECK(basis IN ('subject','within'))
) WITHOUT ROWID;
CREATE INDEX culture_place_at ON culture_place(place,scope);
CREATE TABLE culture_evidence(
 scope TEXT NOT NULL, target TEXT NOT NULL, ref TEXT NOT NULL, evidence TEXT NOT NULL REFERENCES evidence,
 quote TEXT NOT NULL DEFAULT '', PRIMARY KEY(scope,target,ref)
) WITHOUT ROWID;
CREATE INDEX culture_evidence_use ON culture_evidence(evidence);
-- Links written in an essay, a finding or an entry: to a person, a term, a series, a text or a snapshot.
CREATE TABLE culture_link(scope TEXT NOT NULL, target TEXT NOT NULL, kind TEXT NOT NULL, ref TEXT NOT NULL, PRIMARY KEY(scope,target,kind,ref)) WITHOUT ROWID;
CREATE INDEX culture_link_to ON culture_link(kind,ref);
-- Deterministic results over immutable snapshots. Safe to delete at any time.
CREATE TABLE culture_cache(key TEXT PRIMARY KEY, result TEXT NOT NULL, created TEXT NOT NULL);
-- Word numbers per passage, built once for each immutable snapshot. Safe to delete at any time.
CREATE TABLE culture_index(corpus TEXT PRIMARY KEY, engine TEXT NOT NULL, body BLOB NOT NULL);
