-- Additive, local-only research tables. No rewritten Studies or contributor identities.
CREATE TABLE pulse_case(id TEXT PRIMARY KEY, digest TEXT NOT NULL, spec TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE pulse_piece(
 corpus TEXT NOT NULL REFERENCES pulse_case, id TEXT NOT NULL, community TEXT NOT NULL,
 period TEXT NOT NULL, lang TEXT NOT NULL, thread TEXT NOT NULL, published TEXT NOT NULL,
 score INTEGER, body TEXT NOT NULL, meta TEXT NOT NULL, tokens TEXT NOT NULL,
 PRIMARY KEY(corpus,id)
);
CREATE INDEX pulse_slice ON pulse_piece(corpus,community,period,published);
CREATE TABLE pulse_cache(key TEXT PRIMARY KEY, task TEXT NOT NULL, provider TEXT NOT NULL, result TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE pulse_save(id TEXT PRIMARY KEY, item TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE pulse_role(id TEXT PRIMARY KEY, speaker TEXT NOT NULL REFERENCES speaker, role TEXT NOT NULL, document TEXT NOT NULL);
CREATE INDEX pulse_profile ON pulse_role(speaker,role);
CREATE TABLE pulse_link(corpus TEXT, piece TEXT, statement TEXT REFERENCES statement,
 PRIMARY KEY(corpus,piece,statement), FOREIGN KEY(corpus,piece) REFERENCES pulse_piece);
CREATE TABLE pulse_gloss(lang TEXT, term TEXT, entry TEXT NOT NULL, PRIMARY KEY(lang,term));
