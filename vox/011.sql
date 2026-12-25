-- Historical journeys. Additive: no earlier table is rewritten.
-- A journey is one argued route through places and periods: dated places, routes, events and the evidence for each.
-- Its people, figures, expressions and essays stay in their own tables and are joined by identifier.
CREATE TABLE journey(
 id TEXT PRIMARY KEY, title TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
-- A plate is one credited image: what it shows, when it was made and under which licence it is held.
-- The picture is a file in the media folder, named by this identifier. 'nature' separates a work of the time
-- from a later representation, a modern photograph and a reconstruction.
CREATE TABLE plate(
 id TEXT PRIMARY KEY, title TEXT NOT NULL, nature TEXT NOT NULL, digest TEXT NOT NULL,
 document TEXT NOT NULL CHECK(json_valid(document)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL
);
