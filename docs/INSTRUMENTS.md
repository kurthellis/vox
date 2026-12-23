# Research instruments

A **display widget** shows fixed content inside one Study (a note, an image, a divider). A **research instrument** is one capability with three presentations of the same data:

1. a full workspace,
2. a configurable widget in any Study,
3. a contextual tool opened from a person, institution, place, tag, source or passage.

The registry is [web/instruments.js](../web/instruments.js). Each entry declares the canonical data it reads, the queries it runs, the selections it accepts and emits, its widgets and its workspace. It is a plain object, not a plugin framework: an instrument is ordinary Vox code that follows the contracts below.

| Instrument | State in this release | Widgets | Workspace |
|---|---|---|---|
| Biography | Full | biography | Biography |
| Quant | First measures over canonical records; existing Observatory and economy widgets registered | quant, heatmap, cohorts, coverage, balance, economy, markets, industry | Observatory |
| Cartography | Existing map adapted: typed associations, emits place selections, opens dossiers | geo | none yet |
| Newsfeed | Existing Newsroom and journal widgets registered | news, discoveries, brief, dispatch, journal | Newsroom |
| Chronology | Existing widgets registered; dossier timeline | timeline, chronicle, shifts, claims | none yet |
| Language and culture | Existing widgets registered | journal, vocabulary, glossary, pulse | Public Pulse |
| Networks | Inside Biography | network, connections, correspondents | Biography |

## Shared contracts

| Contract | Form | Owner |
|---|---|---|
| Canonical identity | `entity.id` plus the `entity_key` crosswalk (schemes: regional, directory, speaker, organization, alias, knowledge) | [vox/knowledge.py](../vox/knowledge.py) |
| Sources and evidence | `evidence` (URL, publisher, kind, language, dates) linked to claims with a quote; may point to a library `source` or `statement` | schema 8 |
| Tags | The existing `tag`, `alias` and `classification` tables. Scopes `entity` and `claim` were added beside `statement` and `study` | schema 3, reused |
| Typed relationships | `claim` (subject, predicate, object or value, role, started, ended, period, certainty, note) | schema 8 |
| Geographic references | `place_ref` (role, path, level, status, optional coordinates). Paths use the same `A > B > C` branches as Study maps | schema 8 |
| Time | ISO partial dates (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) in `started` and `ended`; the source's wording in `period` when no date can be encoded | shared |
| Language and translation | Original wording is stored; `evidence.language` and `entity.native` record it. Readings and glosses stay in the existing Pulse and journal tables | shared |
| Query | `vox.query/1`: q, kind, country, tag, related, predicate, place, role, study, ids, after, before, plus limit and offset | `knowledge._where` |
| Selection | `vox.selection/1`: `{type: place | country | tag | entity, value, label, from}` | `bus` in instruments.js |
| Instrument configuration | Plain properties on the widget, saved in the Study revision | Study revisions |
| Study revisions | Unchanged. Instrument widgets are ordinary widgets | schema 1 |

Every instrument reads the same tables through the same query. No instrument keeps a private copy of people, places or tags, and none calls a model at render time.

## Shared selection

One optional selection exists per open Study. A map branch, a bar in a Count widget or a record can set it. A widget follows it only when its own **Follow selections in this Study** setting is on. A selection is translated into extra `vox.query/1` terms, so every instrument applies it with the same meaning. Clearing it restores each widget's own configuration.

## Performance

* Lists are paged (200 records per request at most). A card is one indexed read. A dossier loads on request, and statements and the network load only when their tab is opened.
* The relationship graph is never sent whole. `kb-network` returns one record's direct ties and, on request, a bounded list of indirect connections.
* Server reads are cached by data revision and arguments; any write advances the revision. The browser keeps one shared read cache for all widgets on a page and clears it on a write.
* Search uses SQLite FTS5 over names, aliases, roles and summaries. Filters use indexed columns.
* Portraits are shown only from the existing bounded media cache. Biography fetches no images.

Measured figures are in the [release report](../REPORT.md).

## How the next instruments build on this

### Cartography

Today the Study map draws `study.places` rows. Biography adds typed rows to that same list and reads `place_ref` for a selection through `kb-places`. The next steps reuse the same pieces:

* **Layers** are `place_ref.role` values plus the existing map fields. A layer is a filter, not a copy.
* **Points, regions, routes** · points exist. Regions and routes need a geometry reference on `place_ref` that points to a licensed boundary file by identifier. Vox stores no boundary it was not given.
* **Choropleth** is `kb-quant` grouped by a path level, drawn only where a boundary file exists; otherwise a ranked list with the same denominator line.
* **Time** uses the claim's `started` and `ended`. **Hierarchy** is the path. **Legends** come from the role and status vocabularies.
* **Tag and relationship filters** are `vox.query/1` terms. **Click-through** opens the dossier or the cited evidence. **Comparison** is two maps with different queries.
* A map selection already filters Biography and Quant widgets in the same Study; a Newsfeed widget accepts the same selection.

A place always carries the kind of association and a status. Coordinates, boundaries and group distributions are stored only when a source supplies them.

### Quant

`kb-quant` counts canonical records by country, kind, tag family, institution or certainty. Every result states the population selected, the number counted, the number without the information and the unit, with a caution about coverage. Statement-level measures stay in the Observatory, which already records its denominators. Economic series stay in Econoland: the existing economy, markets and industry widgets read dated snapshots through the established import contract. Vox does not copy Econoland's database or re-implement its statistics. A future Quant workspace would accept an Econoland series reference and a `vox.query/1` selection side by side.

### Newsfeed

The Newsroom already holds feeds, dispatches, review stages and original-language text. A reusable Newsfeed widget is a saved `vox.query/1` (place, person, institution, tag, language) over dispatches and library sources, with the canonical entity as the join for people and institutions, the existing journal readings for translation, and the shared selection for filtering. It needs no new store. Collection remains manual and per feed; continuous monitoring and paid translation require separate authorization.

### Chronology, Language and Networks

Chronology merges dated claims with dated statements for a selection. Language and culture link a tag or passage to the Cultural Lexicon and the dictionary tables. Networks is the relationship view of Biography and can become its own widget using `kb-network`.
