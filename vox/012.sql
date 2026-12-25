-- Historical economics. Additive: no earlier table is rewritten.
-- A fact is one economic observation in its original quantity and unit, with its date, place, status and source.
CREATE TABLE econ_fact(
 id TEXT PRIMARY KEY, society TEXT NOT NULL, journey TEXT NOT NULL DEFAULT '', topic TEXT NOT NULL, item TEXT NOT NULL,
 title TEXT NOT NULL, t0 INTEGER NOT NULL, t1 INTEGER NOT NULL, place TEXT NOT NULL DEFAULT '', status TEXT NOT NULL,
 value REAL NOT NULL, unit TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
CREATE INDEX econ_fact_at ON econ_fact(society,topic,t0);
CREATE INDEX econ_fact_journey ON econ_fact(journey,place);
-- A factor is one documented conversion: a measure, a density, a coin's metal, a working year. It is evidence, not a constant.
CREATE TABLE econ_factor(
 id TEXT PRIMARY KEY, unit TEXT NOT NULL, item TEXT NOT NULL DEFAULT '', society TEXT NOT NULL DEFAULT '',
 document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
CREATE INDEX econ_factor_unit ON econ_factor(unit);
-- A comparison stores its recipe, never its result. The result is worked out from facts and factors each time it is read.
CREATE TABLE econ_comparison(
 id TEXT PRIMARY KEY, title TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
-- A thread follows one subject, such as silver, through several journeys. Its stops name existing records.
CREATE TABLE thread(
 id TEXT PRIMARY KEY, title TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
