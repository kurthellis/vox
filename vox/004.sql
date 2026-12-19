-- One current graph, original statements by reference and immutable notebook snapshots.
CREATE TABLE inquiry(
 id TEXT PRIMARY KEY, revision INTEGER NOT NULL CHECK(revision>0),
 title TEXT NOT NULL, updated TEXT NOT NULL, document TEXT NOT NULL CHECK(json_valid(document))
);
CREATE TABLE inquiry_history(
 inquiry TEXT REFERENCES inquiry(id), revision INTEGER, updated TEXT, document TEXT NOT NULL,
 PRIMARY KEY(inquiry, revision)
);
CREATE TABLE inquiry_study(
 inquiry TEXT REFERENCES inquiry(id), study TEXT REFERENCES study(id),
 PRIMARY KEY(inquiry, study)
);
CREATE INDEX by_study_map ON inquiry_study(study, inquiry);
CREATE TABLE dimension(
 id TEXT, version INTEGER NOT NULL, label TEXT NOT NULL, prompt TEXT NOT NULL,
 choices TEXT NOT NULL, PRIMARY KEY(id,version)
);
CREATE TABLE citation(
 id TEXT PRIMARY KEY, inquiry TEXT NOT NULL REFERENCES inquiry(id), thread TEXT NOT NULL,
 statement TEXT NOT NULL REFERENCES statement(id), stance TEXT NOT NULL,
 counterpart TEXT REFERENCES statement(id), kind TEXT NOT NULL, review TEXT NOT NULL,
 UNIQUE(inquiry,thread,statement), CHECK(statement<>counterpart)
);
CREATE INDEX mapped_statement ON citation(statement,inquiry);
CREATE INDEX other_endpoint ON citation(counterpart,inquiry);
CREATE TABLE interpretation(
 citation TEXT REFERENCES citation(id) ON DELETE CASCADE, dimension TEXT,
 version INTEGER NOT NULL, value TEXT NOT NULL, PRIMARY KEY(citation,dimension),
 FOREIGN KEY(dimension,version) REFERENCES dimension(id,version)
);
INSERT INTO dimension VALUES
 ('direction',1,'Expected direction','Direction claimed for the named variable in its stated scope. Flat requires explicit stability.','["Rising","Falling","Flat","Mixed","Unknown"]'),
 ('horizon',1,'Time horizon','When does the speaker expect the change? Keep the original reference period.','[]'),
 ('condition',1,'Condition','What must hold for this prediction to apply?','[]'),
 ('mechanism',1,'Mechanism','What process does the source propose?','[]'),
 ('assumption',1,'Explicit assumption','An assumption the speaker actually states. Place your own assumptions in the explanation notebook.','[]'),
 ('scope',1,'Scope','Population, unit, geography or boundary of the source claim.','[]'),
 ('confidence',1,'Expressed confidence','Only record confidence the speaker expresses. An extractor’s certainty is a different matter.','["Explicitly tentative","Explicitly confident","Explicitly uncertain","Unknown"]'),
 ('measure',1,'Measurement','Variable, denominator, unit and observation window for a possible test.','[]');
