-- Institutions and power. Additive: no earlier table is rewritten.
-- An institution is a Biography record. This row adds what makes it an institution: its span, its internal parts, powers,
-- changes and the figures and texts that belong to it, by reference. Years are historical (-44 is 44 BCE).
CREATE TABLE institution(
 id TEXT PRIMARY KEY, entity TEXT NOT NULL UNIQUE REFERENCES entity, title TEXT NOT NULL, family TEXT NOT NULL,
 t0 INTEGER, t1 INTEGER, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
-- A trait is one word of the shared vocabulary, true for some years. An institution may carry several under one lens.
CREATE TABLE institution_trait(
 institution TEXT NOT NULL REFERENCES institution ON DELETE CASCADE, lens TEXT NOT NULL, value TEXT NOT NULL,
 t0 INTEGER, t1 INTEGER, basis TEXT NOT NULL
);
CREATE INDEX institution_trait_is ON institution_trait(lens,value);
CREATE INDEX institution_trait_of ON institution_trait(institution);
-- A tie is a typed, directed relation. Each end is a Biography record, or one part of an institution (part_a, part_b).
CREATE TABLE institution_tie(
 id TEXT PRIMARY KEY, institution TEXT NOT NULL REFERENCES institution ON DELETE CASCADE,
 a TEXT NOT NULL REFERENCES entity, part_a TEXT NOT NULL DEFAULT '', kind TEXT NOT NULL, b TEXT NOT NULL REFERENCES entity, part_b TEXT NOT NULL DEFAULT '',
 t0 INTEGER, t1 INTEGER, basis TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document))
);
CREATE INDEX institution_tie_a ON institution_tie(a);
CREATE INDEX institution_tie_b ON institution_tie(b);
CREATE INDEX institution_tie_of ON institution_tie(institution);
-- A tenure is one person in one role for some years. The person is the Biography record.
CREATE TABLE institution_tenure(
 id TEXT PRIMARY KEY, institution TEXT NOT NULL REFERENCES institution ON DELETE CASCADE, part TEXT NOT NULL DEFAULT '',
 person TEXT NOT NULL REFERENCES entity, role TEXT NOT NULL, t0 INTEGER, t1 INTEGER, basis TEXT NOT NULL,
 document TEXT NOT NULL CHECK(json_valid(document))
);
CREATE INDEX institution_tenure_person ON institution_tenure(person,t0);
CREATE INDEX institution_tenure_of ON institution_tenure(institution,part,t0);
-- An area says what an institution does in a place: is there, rules, trades, is attested, or only claims to rule.
-- 'within' lists every canonical place that contains it.
CREATE TABLE institution_area(
 id TEXT PRIMARY KEY, institution TEXT NOT NULL REFERENCES institution ON DELETE CASCADE, part TEXT NOT NULL DEFAULT '',
 mode TEXT NOT NULL, name TEXT NOT NULL, place TEXT NOT NULL DEFAULT '', within TEXT NOT NULL DEFAULT '', precise INTEGER NOT NULL,
 lon REAL, lat REAL, t0 INTEGER, t1 INTEGER, basis TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)),
 CHECK((lon IS NULL)=(lat IS NULL))
);
CREATE INDEX institution_area_of ON institution_area(institution);
