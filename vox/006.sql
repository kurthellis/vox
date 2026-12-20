-- Immutable research plans, predictions, imported findings and editorial reviews.
CREATE TABLE research(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL, revision INTEGER NOT NULL, title TEXT NOT NULL,
 status TEXT NOT NULL, updated TEXT NOT NULL
);
CREATE INDEX research_recent ON research(kind,updated DESC);
CREATE TABLE research_version(
 research TEXT REFERENCES research, revision INTEGER, at TEXT NOT NULL,
 document TEXT NOT NULL CHECK(json_valid(document)), digest TEXT NOT NULL,
 PRIMARY KEY(research,revision)
);
CREATE TABLE research_evidence(
 research TEXT, revision INTEGER, statement TEXT REFERENCES statement,
 FOREIGN KEY(research,revision) REFERENCES research_version,
 PRIMARY KEY(research,revision,statement)
);
CREATE INDEX evidence_origin ON research_evidence(statement);
CREATE TABLE research_thread(
 research TEXT, revision INTEGER, inquiry TEXT, map_version INTEGER, thread TEXT,
 FOREIGN KEY(research,revision) REFERENCES research_version,
 FOREIGN KEY(inquiry,map_version) REFERENCES inquiry_history,
 PRIMARY KEY(research,revision,inquiry,thread)
);
CREATE INDEX question_map ON research_thread(inquiry,thread);
CREATE TABLE empirical(
 id TEXT PRIMARY KEY, research TEXT, revision INTEGER, investigation TEXT NOT NULL,
 run TEXT NOT NULL, received TEXT NOT NULL, digest TEXT UNIQUE, result TEXT NOT NULL CHECK(json_valid(result)),
 FOREIGN KEY(research,revision) REFERENCES research_version, UNIQUE(investigation,run)
);
CREATE INDEX empirical_history ON empirical(research,received DESC);
CREATE TABLE assessment(
 result TEXT REFERENCES empirical, revision INTEGER, at TEXT NOT NULL, verdict TEXT NOT NULL, note TEXT NOT NULL,
 PRIMARY KEY(result,revision)
);
