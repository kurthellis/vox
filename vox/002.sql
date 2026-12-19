CREATE TABLE context(
 source TEXT REFERENCES source, speaker TEXT REFERENCES speaker, role TEXT, organization TEXT, evidence TEXT,
 portrait TEXT, PRIMARY KEY(source,speaker)
);
CREATE TABLE review_log(id TEXT PRIMARY KEY, kind TEXT,target TEXT, at TEXT, detail TEXT);
CREATE INDEX evidence_speaker ON passage(speaker,source);
CREATE INDEX reverse_links ON link(b);
CREATE INDEX linked_studies ON collection(source);
