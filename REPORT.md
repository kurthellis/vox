# VOX-021 · The Anatomy of Power

Vox 1.21.0 · SQLite schema 14, additive · 26 December 2026 Eastern · built from 3e04738 (VOX-020). [Study guide](docs/institutions/STUDY-GUIDE.md) · [architecture](docs/institutions/INSTITUTIONS-ARCHITECTURE.md) · [catalogue](docs/institutions/INSTITUTIONAL-CATALOGUE.md) · [findings](docs/institutions/INSTITUTIONAL-FINDINGS.md) · [verification](docs/institutions/VERIFICATION.md) · [handoff](docs/institutions/HANDOFF.md).

## What changed

* **Institutions**, a program inside Vox. One year governs offices, powers, relations, people and places at once.
* **Six kinds of power, no score.** Each power is described in words with what limited it. No total exists and none can be computed.
* **A library of 58 institutions** with 430 offices and bodies, 400 dated relations, 277 people, 196 places and 352 changes. Every statement says what it rests on.
* **Eight Studies** with 32 findings, each with the case against it. One is a negative result: the centre of our own network map is where we wrote most.
* **Ways in and out.** People open in Biography, places in Cartography, series come from Econoland and passages from Scriptorium. The same institution can be reached from all of them inside Vox.
* **Eleven operations for agents**, with a trial run before anything is saved.
* **Schema 14** adds five tables. Nothing existing is altered.

## What was reused

Biography records are the identity of every institution and person. Amounts are facts of Historical Economics. The map kit, Study widgets, essays, evidence records, partner readers and import contract are the existing ones. No new service, library or launcher.

## Verification, performance and limits

125 unit tests and 11 browser suites pass. An institution opens in 0.2 to 0.4 seconds and a new Study shows its essay in about one second. Details, faults found and what was not verified are in the [verification record](docs/institutions/VERIFICATION.md).

The main limits: no specialist has reviewed the content, 260 of 491 sources are Wikipedia articles, and the choice of institutions leans to Europe, China and Japan.

## Rollback

Stop Vox, set the installed checkout to `3e04738`, and put back `before-VOX-021.sqlite3` from the library's backup folder. The code and the database go back together.

## Execution

Claude Opus 5.6 in Claude Code, with six Claude Sonnet helpers that researched the dossiers. Started 26 December 2026, about 20:25 Eastern. No paid inference, cloud computers, purchased data or uploads of data.

---

# VOX-020 · The Historical Atlas of Human Civilization

Vox 1.20.0 · SQLite schema 13, additive · 25 December 2026 Eastern · built from 00f7506 (VOX-019). [Historical Atlas guide and contract](docs/HISTORICAL_ATLAS.md) · [research record](docs/research/VOX-020.md).

## What changed

* **One map and one clock** over the twelve journeys: 299 places, 114 routes and 317 dated events in one view, entered from a civilization, place, period, event, person, economic subject, idea or a text that moved.
* **Numbers from Econoland.** Vox sends a recipe to Econoland's history engine and draws the answer with its unit, edition, kind of figure and warnings. A value opens its source and limits. Econoland's refusals are passed on.
* **Texts from Scriptorium.** Passages are read when shown, with the original beside the translation where both exist, and open at the same place in Scriptorium.
* **A thin layer of shared identity.** 10 civilizations, 31 places that several journeys name differently, 8 themes, 15 journeys of texts and 65 links to records of the other two applications. Eight of the links are refusals with a reason.
* **Four Studies**, with 14 findings that each state the case against them. Two are discrepancies between databases and one is a negative result.
* **Schema 13** adds `atlas_node` and `atlas_link`. Nothing existing is altered.

## What was reused

The map kit and geographic library of Cartography, the journeys and their chronology, the figures of Language and Culture, the comparisons and threads of Historical Economics, Biography records, Study widgets and revisions, evidence records, Econoland's history engine and Scriptorium's passages and search. No new library, service, executable or launcher.

## Verification

* 112 unit tests (14 new) and ten browser suites (one new, `tests/histatlas.cjs`). The new tests use two invented partner applications and never touch the real ones.
* Six existing tests failed first because they pin the schema number. The number was raised, as in every release, and they pass.
* Rehearsed on a fresh copy of the live library with the real Econoland and Scriptorium. Every link in the package was answered by them.
* Installed and demonstrated through Omni with both real applications: atlas, civilization, map, chronology, series, source of a value, Econoland Study, Greek passage, the same passage in Scriptorium, return, saved Studies and a refusal. Saving a new reference and a missing Econoland were shown on the rehearsal copy, so that the library received no test records.

Faults found and repaired on the way: a busy application was reported as not running; passage links used an address Scriptorium does not have; an atlas address followed into an open window did nothing; a map opened during a change of theme kept the old colours; polytonic Greek was drawn with loose accents.

## Performance

Headless Chrome on a copy of the real library, on a laptop at 90 to 100 per cent processor load from other work.

| Measure | Result |
|---|---|
| Atlas panel after a click | 0.4 s |
| Map drawn after that | 1.6 s |
| Civilization dossier | 1.9 s |
| Series from Econoland, first time | 0.3 s |
| Passage from Scriptorium, first time with its catalogue · again | 1.8 s · 9 ms |
| Moving the year, each frame | 35 ms median, 49 ms at the 95th percentile |
| A new Study until its essay is shown | 0.6–1.4 s |
| Page memory with the atlas open | 43 MB |

With three software-rendered browsers at once on the same loaded machine, the panel took up to 24 s.

**Storage avoided.** The new tables and Studies add about 0.2 MB. Vox holds no copy of Econoland's series or Scriptorium's texts. Answers are kept in memory only, at most 240 of them.

## Complexity review

* **Three timelines, one clock.** The atlas reads the journeys' own events. It does not store a second chronology.
* **Stored addresses with a port.** Earlier evidence records name Scriptorium by `127.0.0.1:9171`. They are now rewritten to `/open/scriptorium` when shown, so they survive a change of port. The stored records are untouched.
* **Fragile point: the page addresses of the other applications.** They are not a published contract. They are in one place in `web/histatlas.js`, and the reverse links proposed to both applications would settle them.
* **Not built:** a shared database, a message bus, a synchronising job and a common identifier scheme. The existing identifiers were enough.

## Limitations

* No specialist has reviewed the findings, the translations or the genealogies behind the fifteen text journeys.
* The atlas shows what twelve journeys record. Africa south of the Sahara, the Americas before 1500 and much of Asia are thin or missing. A gap is a gap in these journeys.
* The running Scriptorium is release 7. Journeys of ideas need 8. Genealogies need 9, which is merged there and not installed.
* Your own comparison opens Econoland at the country page, not at the same settings, until Econoland accepts `history=view:` links.
* Neither application links back to Vox yet. `atlas-context` is ready for them, and the [handoff](docs/handoff/VOX-020-PARTNERS.md) describes both changes.
* Country records follow borders their sources chose, mostly modern ones.

## Rollback

Stop Vox, set the installed checkout to `00f7506`, and put back `before-VOX-020.sqlite3` from the library's backup folder. Version 1.19.0 does not open a schema 13 database, so the code and the database go back together. The backup is on the same disk as the library, so it does not protect against the loss of that disk.

## Execution

Claude Opus 5.6 in Claude Code, no helper agents. Started 25 December 2026, 11:53 Eastern. No paid inference, cloud computers, purchased data or uploads of data. Token use is not visible to the author.
