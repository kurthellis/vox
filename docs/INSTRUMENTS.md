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
| Institutions | Full. A profile over a Biography record: offices, powers in six dimensions, dated relations, tenures, places in five senses and changes, all at one selected year. [Architecture](institutions/INSTITUTIONS-ARCHITECTURE.md) | institution | Institutions |
| Cartography | Full. One map engine for the widget, the workspace and contextual openings, over the [shared geographic library](CARTOGRAPHY.md) | cartography, geo | Cartography |
| Historical journeys | Full. A map that changes with the period, a chronology, plates, places compared and passages, joined to Biography and to Language and Culture: see [Historical journeys](JOURNEYS.md) | journey | none: a journey is a Study |
| Historical economics | Full. Observations in their own units, documented conversions, comparisons that show their working, and subjects followed across journeys: see [Historical economics](ECONOMICS.md) | histecon | Historical Economics |
| Newsfeed | Existing Newsroom and journal widgets registered | news, discoveries, brief, dispatch, journal | Newsroom |
| Chronology | Existing widgets registered; dossier timeline | timeline, chronicle, shifts, claims | none yet |
| Language and culture | Full. Essays, expressions, figures and [text comparisons](LANGUAGE.md); existing word clouds and lexicon registered | language, journal, vocabulary, glossary, pulse | Language |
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
| Language and translation | Original wording is stored; `evidence.language` and `entity.native` record it. Readings and glosses stay in the existing Pulse and journal tables. An explained expression is a `lexeme`, matched to the dictionary by its written form | shared, schema 10 |
| Place of a cultural record | `culture_place` stores the place a source covers and every area containing it. It never describes a writer | schema 10 |
| Quantity and conversion | A quantity keeps the unit of its source (`econ_fact`). A conversion is a separate, dated and cited record (`econ_factor`). A converted figure is worked out when read and never stored | schema 12 |
| Records of other applications | `atlas_link` names a record of Econoland or Scriptorium by that application's own identifier, with a relation, a certainty and a note. Their contents are read when shown and never stored | schema 13 |
| One place in several journeys | `atlas_node` of kind `site` lists the journey places that are the same place and says on what basis | schema 13 |
| Institutions | `institution` profile keyed to an `entity`, with `institution_tie` (directed, 26 kinds), `institution_tenure`, `institution_area` and `institution_trait`. Every statement has a basis. No score of power exists | schema 14 |
| Canonical places | `place_link` matches a recorded path to a place identifier (`iso:ZMB`, `us:39049`, `gn:…`) with its status and method; `place_within` lists every area that contains it | schema 9 |
| Query | `vox.query/1`: q, kind, country, tag, related, predicate, place, region, area, role, study, ids, after, before, plus limit and offset | `knowledge._where` |
| Selection | `vox.selection/1`: `{type: place | country | region | area | tag | entity, value, label, from}` | `bus` in instruments.js |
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

Built in VOX-015. See [Cartography](CARTOGRAPHY.md) for the guide and the `geo.map/1` contract. Later instruments can use the same pieces: emit `region` or `area` selections, store a `geo.map/1` document to reopen a map, and read figures or boundaries through [vox/geolibrary.py](../vox/geolibrary.py) instead of keeping a copy.

### Quant

`kb-quant` counts canonical records by country, kind, tag family, institution or certainty. Every result states the population selected, the number counted, the number without the information and the unit, with a caution about coverage. Statement-level measures stay in the Observatory, which already records its denominators. Economic series stay in Econoland: the existing economy, markets and industry widgets read dated snapshots through the established import contract. Vox does not copy Econoland's database or re-implement its statistics. A future Quant workspace would accept an Econoland series reference and a `vox.query/1` selection side by side.

### Newsfeed

The Newsroom already holds feeds, dispatches, review stages and original-language text. A reusable Newsfeed widget is a saved `vox.query/1` (place, person, institution, tag, language) over dispatches and library sources, with the canonical entity as the join for people and institutions, the existing journal readings for translation, and the shared selection for filtering. It needs no new store. Collection remains manual and per feed; continuous monitoring and paid translation require separate authorization.

### Language and Culture

Built in VOX-016. See [Language and Culture](LANGUAGE.md) for the guide and the `vox.culture/1` package. Later instruments can cite a figure (`lang-measure`) or open an essay, an expression or a comparison by its identifier.

### Chronology and Networks

Chronology merges dated claims with dated statements for a selection. Networks is the relationship view of Biography and can become its own widget using `kb-network`.
