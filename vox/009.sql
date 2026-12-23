-- Canonical geography. Additive: place_ref keeps the recorded wording, and these tables say which
-- place in the shared geographic library that wording was matched to, how, and what contains it.
CREATE TABLE place_link(
 path TEXT PRIMARY KEY, place TEXT NOT NULL DEFAULT '', name TEXT NOT NULL DEFAULT '', kind TEXT NOT NULL DEFAULT '',
 country TEXT NOT NULL DEFAULT '', lon REAL, lat REAL, status TEXT NOT NULL, method TEXT NOT NULL DEFAULT '',
 library TEXT NOT NULL DEFAULT '', updated TEXT NOT NULL,
 CHECK(status IN ('matched','partial','candidate','owner','unmatched')), CHECK((lat IS NULL)=(lon IS NULL))
);
CREATE INDEX place_link_place ON place_link(place);
-- Every place that contains a linked path, including itself. '@China' links the country field of a record.
CREATE TABLE place_within(place TEXT NOT NULL, path TEXT NOT NULL REFERENCES place_link ON DELETE CASCADE, PRIMARY KEY(place,path)) WITHOUT ROWID;
CREATE INDEX place_within_path ON place_within(path);
CREATE TABLE saved_map(
 id TEXT PRIMARY KEY, name TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)),
 revision INTEGER NOT NULL DEFAULT 1, created TEXT NOT NULL, updated TEXT NOT NULL
);
CREATE TABLE saved_map_history(
 map TEXT NOT NULL, revision INTEGER NOT NULL, name TEXT NOT NULL, document TEXT NOT NULL, saved TEXT NOT NULL, PRIMARY KEY(map,revision)
);
