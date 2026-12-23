-- Canonical knowledge shared by every instrument. One identity per person or institution,
-- typed dated claims, inspectable evidence. Additive: no earlier table is rewritten.
CREATE TABLE entity(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL, name TEXT NOT NULL, native TEXT NOT NULL DEFAULT '',
 sort TEXT NOT NULL, country TEXT NOT NULL DEFAULT '', role TEXT NOT NULL DEFAULT '',
 summary TEXT NOT NULL DEFAULT '', significance TEXT NOT NULL DEFAULT '', image TEXT NOT NULL DEFAULT '',
 extra TEXT NOT NULL DEFAULT '{}' CHECK(json_valid(extra)), origin TEXT NOT NULL,
 revision INTEGER NOT NULL DEFAULT 1, updated TEXT NOT NULL,
 CHECK(kind IN ('person','institution','movement','work','community'))
);
CREATE INDEX entity_browse ON entity(kind,country,sort);
CREATE INDEX entity_order ON entity(sort,id);
-- Crosswalk from every earlier identifier to the one canonical record.
CREATE TABLE entity_key(
 scheme TEXT NOT NULL, key TEXT NOT NULL, entity TEXT NOT NULL REFERENCES entity,
 status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('confirmed','candidate')),
 PRIMARY KEY(scheme,key)
);
CREATE INDEX entity_keys ON entity_key(entity,scheme);
CREATE TABLE evidence(
 id TEXT PRIMARY KEY, digest TEXT UNIQUE NOT NULL, url TEXT NOT NULL DEFAULT '', title TEXT NOT NULL,
 publisher TEXT NOT NULL DEFAULT '', kind TEXT NOT NULL, language TEXT NOT NULL DEFAULT '',
 published TEXT NOT NULL DEFAULT '', accessed TEXT NOT NULL DEFAULT '',
 source TEXT REFERENCES source, statement TEXT REFERENCES statement
);
CREATE INDEX evidence_source ON evidence(source);
-- A claim is one attributable assertion about its subject. With an object it is a directed relationship.
CREATE TABLE claim(
 id TEXT PRIMARY KEY, subject TEXT NOT NULL REFERENCES entity, predicate TEXT NOT NULL,
 object TEXT REFERENCES entity, value TEXT NOT NULL DEFAULT '', role TEXT NOT NULL DEFAULT '',
 started TEXT NOT NULL DEFAULT '', ended TEXT NOT NULL DEFAULT '', period TEXT NOT NULL DEFAULT '',
 certainty TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', origin TEXT NOT NULL, updated TEXT NOT NULL,
 CHECK(certainty IN ('documented','reported','interpretation','disputed','unknown')),
 CHECK(subject<>object)
);
CREATE INDEX claim_subject ON claim(subject,predicate,started);
CREATE INDEX claim_object ON claim(object,predicate) WHERE object IS NOT NULL;
CREATE INDEX claim_kind ON claim(predicate,value);
CREATE TABLE claim_evidence(
 claim TEXT NOT NULL REFERENCES claim ON DELETE CASCADE, evidence TEXT NOT NULL REFERENCES evidence,
 quote TEXT NOT NULL DEFAULT '', PRIMARY KEY(claim,evidence)
);
CREATE INDEX evidence_use ON claim_evidence(evidence);
-- Every geographic association says what kind of association it is and inherits its claim's evidence.
CREATE TABLE place_ref(
 id TEXT PRIMARY KEY, entity TEXT NOT NULL REFERENCES entity, claim TEXT NOT NULL REFERENCES claim ON DELETE CASCADE,
 role TEXT NOT NULL, path TEXT NOT NULL, level TEXT NOT NULL, status TEXT NOT NULL,
 lat REAL, lon REAL, note TEXT NOT NULL DEFAULT '',
 CHECK(role IN ('birthplace','residence','jurisdiction','professional','event','subject','seat')),
 CHECK((lat IS NULL)=(lon IS NULL)),
 CHECK(lat IS NULL OR (lat BETWEEN -90 AND 90 AND lon BETWEEN -180 AND 180))
);
CREATE INDEX place_entity ON place_ref(entity);
CREATE INDEX place_path ON place_ref(path,role);
-- Dated, attributable judgments in words. Deliberately no numeric score.
CREATE TABLE appraisal(
 id TEXT PRIMARY KEY, entity TEXT NOT NULL REFERENCES entity, dimension TEXT NOT NULL,
 domain TEXT NOT NULL DEFAULT '', community TEXT NOT NULL DEFAULT '', judgment TEXT NOT NULL,
 assessor TEXT NOT NULL, dated TEXT NOT NULL, basis TEXT NOT NULL, evidence TEXT REFERENCES evidence,
 origin TEXT NOT NULL, created TEXT NOT NULL,
 CHECK(dimension IN ('competence','education','institutional','visibility','expertise','reliability','reputation'))
);
CREATE INDEX appraisal_entity ON appraisal(entity,dimension,dated);
CREATE TABLE entity_note(
 id TEXT PRIMARY KEY, entity TEXT NOT NULL REFERENCES entity, body TEXT NOT NULL, created TEXT NOT NULL, updated TEXT NOT NULL
);
CREATE INDEX note_entity ON entity_note(entity,updated DESC);
CREATE VIRTUAL TABLE entity_search USING fts5(id UNINDEXED, text, tokenize='unicode61 remove_diacritics 2');
-- Entity tags reuse the shared tag vocabulary through classification(scope='entity' or 'claim').
