CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE study(id TEXT PRIMARY KEY, current TEXT NOT NULL);
CREATE TABLE revision(id TEXT PRIMARY KEY, study TEXT REFERENCES study, edited TEXT, document TEXT NOT NULL);
CREATE INDEX history ON revision(study,edited DESC);
CREATE TABLE source(
 id TEXT PRIMARY KEY, fingerprint TEXT UNIQUE NOT NULL, title TEXT NOT NULL,
 url TEXT, author TEXT, category TEXT, published TEXT, retrieved TEXT, ingested TEXT,
 language TEXT, origin TEXT, rights TEXT, availability TEXT, synopsis TEXT, visual TEXT
);
CREATE INDEX publication ON source(published);
CREATE TABLE collection(study TEXT REFERENCES study,source TEXT REFERENCES source,added TEXT,PRIMARY KEY(study,source));
CREATE TABLE transcript(source TEXT PRIMARY KEY REFERENCES source,body TEXT NOT NULL, format TEXT);
CREATE TABLE intake(id TEXT PRIMARY KEY,source TEXT REFERENCES source,payload TEXT NOT NULL,at TEXT);
CREATE TABLE speaker(id TEXT PRIMARY KEY,name TEXT NOT NULL,identity_key TEXT UNIQUE NOT NULL);
CREATE TABLE passage(
 id TEXT PRIMARY KEY,source TEXT REFERENCES source,seq INTEGER, speaker TEXT REFERENCES speaker,
 body TEXT NOT NULL, start_ms INTEGER, end_ms INTEGER, uncertain INTEGER, UNIQUE(source,seq)
);
CREATE TABLE statement(
 id TEXT PRIMARY KEY,passage TEXT REFERENCES passage, headline TEXT, explanation TEXT, kind TEXT,
 caveat TEXT, minor INTEGER, quote TEXT, offset INTEGER, method TEXT, extracted TEXT
);
CREATE INDEX by_passage ON statement(passage);
CREATE TABLE link(a TEXT REFERENCES statement,relation TEXT,b TEXT REFERENCES statement,PRIMARY KEY(a,relation,b));
CREATE TABLE issue(
 id TEXT, version INTEGER, proposition TEXT, domain TEXT, scope TEXT, rubric TEXT, aliases TEXT,
 valid_from TEXT, valid_to TEXT, PRIMARY KEY(id,version)
);
CREATE TABLE observation(
 id TEXT PRIMARY KEY, statement TEXT NOT NULL REFERENCES statement, issue TEXT, version INTEGER,
 proposition TEXT NOT NULL,status TEXT NOT NULL, score INTEGER, qualifier TEXT,
 rationale TEXT NOT NULL, method TEXT, extracted TEXT, review TEXT, supersedes TEXT UNIQUE REFERENCES observation,
 FOREIGN KEY(issue,version) REFERENCES issue(id,version),
 CHECK((status='expressed' AND score IS NOT NULL AND score IN(-2,-1,0,1,2)) OR (status IN
 ('ambiguous','conditional','quoted','unknown','abstain','sarcasm','contradiction') AND score IS NULL))
);
CREATE INDEX observations ON observation(statement,issue,version);
CREATE INDEX by_issue ON observation(issue,version);
CREATE TRIGGER immutable BEFORE UPDATE ON observation BEGIN SELECT RAISE(ABORT,'Append a correction'); END;
CREATE TRIGGER preserve BEFORE DELETE ON observation BEGIN SELECT RAISE(ABORT,'Append a correction'); END;
CREATE TABLE tag(id TEXT PRIMARY KEY,label TEXT,kind TEXT,definition TEXT,parent TEXT REFERENCES tag,redirect TEXT REFERENCES tag);
CREATE TABLE alias(term TEXT PRIMARY KEY,tag TEXT REFERENCES tag);
CREATE TABLE relation(a TEXT REFERENCES tag,kind TEXT,b TEXT REFERENCES tag,PRIMARY KEY(a,b,kind));
CREATE TABLE classification(scope TEXT,target TEXT,raw TEXT,tag TEXT REFERENCES tag,PRIMARY KEY(scope,target,raw));
CREATE INDEX by_tag ON classification(tag,scope,target);
CREATE TABLE candidate(term TEXT PRIMARY KEY,raw TEXT,proposed TEXT);
CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, text,tokenize='unicode61 remove_diacritics 2');
CREATE TABLE feed(id TEXT PRIMARY KEY,study TEXT REFERENCES study,url TEXT,title TEXT,refreshed TEXT,error TEXT,UNIQUE(study,url));
CREATE TABLE headline(feed TEXT REFERENCES feed,url TEXT,title TEXT,published TEXT,PRIMARY KEY(feed,url));
